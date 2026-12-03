"""PreToolUse (Bash|PowerShell): heavy jobs must go through the queue.

Experience behind it: a loaded laptop, renders started directly while a queue existed.
"""
import json
import re
import sys

HEAVY = re.compile(r"remotion\s+render|blender(\.exe)?[\"']?\s+.*(-b\b|--background)", re.I)
QUEUED = re.compile(r"queue[\\/]add\.ps1", re.I)

try:
    command = str(json.load(sys.stdin)["tool_input"]["command"])
    if HEAVY.search(command) and not QUEUED.search(command):
        sys.stderr.write("GUARDRAIL: heavy job. Queue it with queue\\add.ps1 instead of running it directly.\n")
        sys.exit(2)
except Exception as error:
    sys.stderr.write(f"GUARDRAIL: internal error, blocked: {error}\n")
    sys.exit(2)
