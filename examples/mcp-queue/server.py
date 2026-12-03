"""Minimal MCP server exposing the job queue.

Only jobs listed in jobs.json can be queued: the server never accepts a free-form command from the model.
"""
import json
import os
import pathlib
import subprocess

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

HERE = pathlib.Path(__file__).resolve().parent
QUEUE = HERE.parents[1] / "queue"
JOBS = pathlib.Path(os.environ.get("QUEUE_JOBS") or HERE / "jobs.json")

mcp = MCPServer("queue")


def _jobs():
    return json.loads(JOBS.read_text(encoding="utf-8-sig"))


def _powershell(script, *args):
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(QUEUE / script), *args],
                       stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=60)
    if r.returncode != 0:
        raise ToolError(r.stderr.strip() or f"{script} failed with code {r.returncode}")
    return r.stdout.strip()


@mcp.tool()
def list_jobs() -> list[str]:
    """Names of the jobs that may be queued."""
    return sorted(_jobs())


@mcp.tool()
def queue_job(name: str, urgent: bool = False) -> str:
    """Queue one of the predefined jobs."""
    jobs = _jobs()
    if name not in jobs:
        raise ToolError(f"unknown job '{name}', available: {', '.join(sorted(jobs))}")
    args = ["-Name", name, "-Directory", str(HERE), "-Command", jobs[name]]
    return _powershell("add.ps1", *args, *(["-Urgent"] if urgent else []))


@mcp.tool()
def queue_status() -> str:
    """Running, pending, failed and recently finished jobs."""
    return _powershell("status.ps1")


if __name__ == "__main__":
    mcp.run()
