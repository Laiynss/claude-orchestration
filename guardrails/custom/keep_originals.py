"""PreToolUse (Edit|Write|NotebookEdit): files under the listed folders are read-only for Claude.

Experience behind it: "work on a copy, change nothing in the original".
Usage: keep_originals.py <folder> [<folder> ...]
Covers the file tools only, not shell commands: for those, use folder permissions.
"""
import json
import os
import sys


def norm(path):
    return os.path.normcase(os.path.realpath(path))


try:
    event = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    data = event["tool_input"]
    target = data.get("file_path") or data["notebook_path"]
    target = norm(os.path.join(event.get("cwd") or os.getcwd(), target))
    if not sys.argv[1:]:
        raise ValueError("no folder given")
    for folder in map(norm, sys.argv[1:]):
        if target == folder or target.startswith(folder.rstrip(os.sep) + os.sep):
            sys.stderr.write(f"GUARDRAIL: {folder} is an original. Work on a copy.\n")
            sys.exit(2)
except Exception as error:
    sys.stderr.write(f"GUARDRAIL: internal error, blocked: {error}\n")
    sys.exit(2)
