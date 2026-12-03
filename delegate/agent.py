"""Runs a headless Claude Code agent on your own API credit, in a given folder.

    python delegate/agent.py <folder> <task.txt> [--model ID] [--budget 3] [--tools Read,Edit,...] [--mcp config.json]

Writes <task>.result.md (final answer) and <task>.json (cost, session) next to the task file.
The environment is emptied before launch: when started from inside a Claude session, the session
variables (account, organisation, proxy) would otherwise route the agent through the app account.
"""
import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys

from common import api_key, model

KEEP = ["PATH", "HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "TEMP", "TMP", "SYSTEMROOT", "COMSPEC", "PATHEXT",
        "SYSTEMDRIVE", "PROGRAMFILES", "PROGRAMDATA", "WINDIR", "CLAUDE_CODE_GIT_BASH_PATH"]

a = argparse.ArgumentParser()
a.add_argument("folder")
a.add_argument("task")
a.add_argument("--model", default=None)
a.add_argument("--budget", default="3", help="maximum spend in USD")
a.add_argument("--tools", default="Read,Glob,Grep", help="pre-approved tools; add Edit,Write,Bash only if needed")
a.add_argument("--mcp", default=None, help="extra MCP servers (JSON config); add their tool names to --tools")
o = a.parse_args()

task = pathlib.Path(o.task).resolve()
folder = str(pathlib.Path(o.folder).resolve())
env = {k: os.environ[k] for k in KEEP if k in os.environ}
env["ANTHROPIC_API_KEY"] = api_key()
exe = os.environ.get("CLAUDE_BIN") or shutil.which("claude")
if not exe:
    sys.exit("claude executable not found: install Claude Code or set CLAUDE_BIN")
# the task goes through stdin (no command-line length limit or quoting issues on Windows)
cmd = [exe, "--bare", "-p", "--model", model(o.model), "--max-budget-usd", o.budget,
       "--allowedTools", o.tools, "--output-format", "json", "--add-dir", folder]
if o.mcp:
    cmd += ["--mcp-config", str(pathlib.Path(o.mcp).resolve()), "--strict-mcp-config"]
r = subprocess.run(cmd, cwd=folder, env=env, input=task.read_text(encoding="utf-8-sig"),
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
try:
    d = json.loads(r.stdout)
except json.JSONDecodeError:
    d = {"is_error": True, "result": (r.stdout or "") + (r.stderr or "")}
base = str(task.with_suffix(""))
pathlib.Path(base + ".result.md").write_text(d.get("result") or "", encoding="utf-8")
pathlib.Path(base + ".json").write_text(
    json.dumps({k: d.get(k) for k in ("is_error", "total_cost_usd", "num_turns", "session_id", "duration_ms")}, indent=1),
    encoding="utf-8")
print(task.name, "error" if d.get("is_error") else "ok", "cost", d.get("total_cost_usd"))
sys.exit(1 if d.get("is_error") else 0)
