"""Sends several text tasks to the Anthropic API in parallel, on your own API credit.

    python delegate/batch.py tasks.json

Each task {"name", "prompt", "files": [...], "model"?, "max_tokens"?} writes <name>.md next to tasks.json.
The model only sees the text sent: the prompt and the content of the listed files.
"""
import concurrent.futures as cf
import json
import os
import pathlib
import sys
import urllib.request

from common import api_key, model

URL = os.environ.get("DELEGATE_API_URL") or "https://api.anthropic.com/v1/messages"


def call(task, base, key):
    body = task["prompt"]
    for name in task.get("files", []):
        p = pathlib.Path(name) if pathlib.Path(name).is_absolute() else base / name
        body += f"\n\n===== {p.name} =====\n" + p.read_text(encoding="utf-8", errors="replace")
    data = {"model": model(task.get("model")), "max_tokens": task.get("max_tokens", 16000),
            "messages": [{"role": "user", "content": body}]}
    req = urllib.request.Request(URL, data=json.dumps(data).encode(), headers={
        "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as response:
        r = json.loads(response.read())
    text = "".join(b.get("text", "") for b in r["content"])
    (base / (task["name"] + ".md")).write_text(text, encoding="utf-8")
    usage = r.get("usage", {})
    return task["name"], usage.get("input_tokens"), usage.get("output_tokens")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    source = pathlib.Path(sys.argv[1]).resolve()
    tasks = json.loads(source.read_text(encoding="utf-8-sig"))
    key = api_key()
    with cf.ThreadPoolExecutor(8) as pool:
        for name, i, o in pool.map(lambda t: call(t, source.parent, key), tasks):
            print(name, "input", i, "output", o)
