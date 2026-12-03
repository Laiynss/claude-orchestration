"""UserPromptSubmit + PreToolUse (Edit|Write|NotebookEdit|Bash|PowerShell):
nothing is changed or run unless the latest message explicitly says to do it.

Experience behind it: questions taken as a go-ahead.
The phrases are matched literally. Adapt GO to the way you actually speak.
"""
import json
import os
import pathlib
import re
import sys

GO = re.compile(r"^\s*(fai[st][ -]le|fai[st]|do it|go ahead)\b", re.I | re.M)

try:
    event = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    base = pathlib.Path(os.environ.get("GUARD_STATE_DIR") or os.path.join(os.environ["LOCALAPPDATA"], "claude-guardrails"))
    flag = base / ("go-" + re.sub(r"[^\w-]", "_", event["session_id"]))
    if event["hook_event_name"] == "UserPromptSubmit":
        base.mkdir(parents=True, exist_ok=True)
        if GO.search(event["prompt"]):
            flag.write_text("go")
        else:
            flag.unlink(missing_ok=True)
    elif not flag.is_file():
        sys.stderr.write("GUARDRAIL: the latest message did not ask for execution. Answer and discuss; do not act.\n")
        sys.exit(2)
except Exception as error:
    sys.stderr.write(f"GUARDRAIL: internal error, blocked: {error}\n")
    sys.exit(2)
