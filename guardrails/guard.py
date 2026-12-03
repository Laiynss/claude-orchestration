"""Read-first guardrail: no tool runs until the required instruction files have been read in full.

One script for three hook events:
  SessionStart  forgets what was read (new session, resume, clear, fork, compaction)
  PreToolUse    blocks every tool except Read on a required file that is not fully read yet;
                afterwards, blocks changes to the guardrails themselves
  PostToolUse   records which lines Read actually returned

Exit code 2 blocks the action. Any internal error also exits with 2 (fail closed).
Each subagent has its own record: it must read the files itself.
"""
import hashlib
import json
import os
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent


def norm(path):
    return os.path.normcase(os.path.realpath(path))


def project_dir(event):
    return os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or os.getcwd()


def required_files(event):
    config = json.loads((HERE / "config.json").read_text(encoding="utf-8-sig"))
    def resolve(key):
        return [norm(os.path.expanduser(p.replace("{project}", project_dir(event)))) for p in config.get(key, [])]

    required, optional = resolve("required"), resolve("if_present")
    if not required and not optional:
        raise ValueError("config.json lists no file")
    return required + [p for p in optional if os.path.isfile(p)]


def state_dir():
    base = os.environ.get("GUARD_STATE_DIR") or os.path.join(
        os.environ.get("LOCALAPPDATA") or str(pathlib.Path.home()), "claude-guardrails")
    return pathlib.Path(base)


def safe(value):
    return re.sub(r"[^\w-]", "_", str(value))


def state_file(event):
    return state_dir() / f"{safe(event['session_id'])}--{safe(event.get('agent_id') or 'main')}.json"


def load(event):
    f = state_file(event)
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def digest(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def line_count(path):
    return len(pathlib.Path(path).read_text(encoding="utf-8-sig", errors="replace").splitlines())


def first_unread_line(path, record):
    """None when every line of the current version has been returned by Read."""
    entry = record.get(path)
    if not entry or entry["sha"] != digest(path):
        return 1
    reached = 0
    for start, end in sorted(entry["ranges"]):
        if start > reached + 1:
            break
        reached = max(reached, end)
    return None if reached >= line_count(path) else reached + 1


def block(message):
    sys.stderr.write("GUARDRAIL: " + message + "\n")
    sys.exit(2)


def protected_paths():
    program_files = os.environ.get("ProgramFiles", r"C:\Program Files")
    return [norm(HERE), norm(os.path.join(program_files, "ClaudeCode")), norm(state_dir())]


def touches_guardrails(event):
    tool, data = event.get("tool_name", ""), event.get("tool_input") or {}
    if tool in ("Edit", "Write", "NotebookEdit"):
        target = data.get("file_path") or data.get("notebook_path") or ""
        if not os.path.isabs(target):
            target = os.path.join(event.get("cwd") or os.getcwd(), target)
        target = norm(target)
        if any(target == p or target.startswith(p + os.sep) for p in protected_paths()):
            return True
        return bool(re.search(r"[\\/]\.claude[\\/]settings[^\\/]*\.json$", target, re.I))
    if tool in ("Bash", "PowerShell"):
        # Best effort only: a command can be disguised. The real protection is the folder permissions.
        command = str(data.get("command", "")).replace("/", "\\").lower()
        words = ["guardrails", "managed-settings", "disableallhooks", ".claude\\settings"]
        return any(w in command for w in words)
    return False


def pre_tool_use(event):
    files = required_files(event)
    record = load(event)
    missing = {}
    for path in files:
        if not os.path.isfile(path):
            block(f"required file not found: {path}. Every action stays blocked; the user must fix this.")
        line = first_unread_line(path, record)
        if line:
            missing[path] = line
    if missing:
        target = (event.get("tool_input") or {}).get("file_path")
        if event.get("tool_name") == "Read" and target and norm(target) in files:
            return
        todo = "; ".join(f"{p} (from line {n} of {line_count(p)})" for p, n in missing.items())
        block(f"no action allowed before the instructions are read in full. Use Read on: {todo}")
    if touches_guardrails(event):
        block("guardrails cannot be modified by Claude, including guardrails Claude wrote. Ask the user.")


def post_tool_use(event):
    if event.get("tool_name") != "Read":
        return
    target = (event.get("tool_input") or {}).get("file_path")
    if not target or norm(target) not in required_files(event):
        return
    info = (event.get("tool_response") or {}).get("file") or {}
    start, count = info.get("startLine"), info.get("numLines")
    if not isinstance(start, int) or not isinstance(count, int):
        block("cannot tell which lines Read returned; this Claude Code version is not supported by the guardrail")
    path, record = norm(target), load(event)
    sha = digest(path)
    entry = record.get(path)
    if not entry or entry["sha"] != sha:
        entry = {"sha": sha, "ranges": []}
    entry["ranges"].append([start, start + count - 1])
    record[path] = entry
    state_dir().mkdir(parents=True, exist_ok=True)
    state_file(event).write_text(json.dumps(record), encoding="utf-8")


def session_start(event):
    for f in state_dir().glob(safe(event["session_id"]) + "--*.json"):
        f.unlink()
    files = required_files(event)
    if files:
        print("Before any action, read these files in full with the Read tool: " + "; ".join(files))


def main():
    event = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    handler = {"PreToolUse": pre_tool_use, "PostToolUse": post_tool_use, "SessionStart": session_start}
    handler[event["hook_event_name"]](event)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # fail closed
        block(f"internal error, action blocked: {type(error).__name__}: {error}")
