"""Starts the example server over stdio, calls its tools and waits for the demo jobs to finish.

Uses a temporary queue folder and stops the engine it started.
"""
import asyncio
import os
import pathlib
import subprocess
import sys
import tempfile
import time

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = pathlib.Path(__file__).resolve().parent


async def main(home):
    params = StdioServerParameters(command=sys.executable, args=[str(HERE / "server.py")],
                                   env={**os.environ, "QUEUE_HOME": str(home)})
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("tools:", [t.name for t in (await session.list_tools()).tools])

            async def call(tool, **args):
                r = await session.call_tool(tool, args)
                text = "\n".join(c.text for c in r.content if hasattr(c, "text"))
                print(f"--- {tool} {args}\n{text}")
                return text

            await call("list_jobs")
            await call("queue_job", name="hello")
            await call("queue_job", name="fail")
            refused = await call("queue_job", name="not-in-the-list")
            deadline = time.time() + 90
            while time.time() < deadline:
                if list((home / "done").glob("*.json")) and list((home / "failed").glob("*.json")):
                    break
                await asyncio.sleep(2)
            await call("queue_status")
            log = home / "logs" / "hello.log"
            # the "echo" line is written both as the command header and as its output
            return ("unknown job" in refused
                    and bool(list((home / "done").glob("*hello.json")))
                    and bool(list((home / "failed").glob("*fail.json")))
                    and log.is_file()
                    and "hello from the queue" in
                    [line.strip() for line in log.read_text(encoding="utf-8-sig", errors="replace").splitlines()])


with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    home = pathlib.Path(tmp)
    ok = False
    try:
        ok = asyncio.run(main(home))
    finally:
        lock = home / "engine.lock"
        if lock.is_file():
            pid = "".join(c for c in lock.read_text(errors="ignore") if c in "0123456789")
            if pid:
                subprocess.run(["taskkill", "/PID", pid, "/T", "/F"], capture_output=True)
    print("DEMO PASSED" if ok else "DEMO FAILED")
sys.exit(0 if ok else 1)
