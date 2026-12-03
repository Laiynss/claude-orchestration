# Claude orchestration

A study of Claude through daily use, and what came out of it: written operating rules, guardrail hooks, a job queue,
two delegation scripts and an example MCP server, for Claude Code on one Windows machine. It is not a framework.

- [The study: what went wrong and what was built in response](STUDY.md)
- [How to Claude](HOW_TO_CLAUDE.md)
- [Timeline](HISTORY.md)

## Problem
- Several sessions share one machine: heavy jobs started in parallel compete for memory.
- Work sometimes has to be handed to a separate agent with its own budget and tool list.
- Working rules get lost between sessions and after context compaction unless they are written down.

## Architecture

    CLAUDE.md                   rules read by Claude Code (original French wording, spelling corrected, with English rendering)
    guardrails/                 hooks that force CLAUDE.md to be read before any action, plus custom examples
    queue/                      PowerShell queue: one job at a time, urgent first, one log per job
    examples/mcp-queue/         MCP server over the queue (list_jobs, queue_job, queue_status), allow-listed jobs only
    delegate/agent.py           headless Claude Code agent in a folder, with a budget and a tool list
    delegate/batch.py           parallel text-only API calls

The queue and the delegation scripts come from a personal setup, translated and made configurable.
The MCP server, its demo and the guardrails were written for this public version. Dated timeline: [HISTORY.md](HISTORY.md).

## Requirements
- Windows with Windows PowerShell 5.1
- Python 3.12 (the version used for testing)
- For `delegate/`: an Anthropic API key; `agent.py` also needs Claude Code. API calls are billed.

## Installation

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt

## Demo

    .venv\Scripts\python examples\mcp-queue\demo.py

It starts the MCP server, queues one job that succeeds and one that fails, tries an unknown job, prints the queue
state and ends with `DEMO PASSED`. It uses a temporary folder. A minimized PowerShell window appears while it runs.

## Usage
Queue a command by hand:

    powershell -NoProfile -ExecutionPolicy Bypass -File queue\add.ps1 -Name hello -Directory . -Command "echo hello"
    powershell -NoProfile -ExecutionPolicy Bypass -File queue\status.ps1

Register the MCP server: copy `.mcp.json.example` to `.mcp.json` in your project and edit the paths.

Delegation: create a file containing `ANTHROPIC_API_KEY=...` (default `%USERPROFILE%\.anthropic\delegate.env`),
set the `DELEGATE_MODEL` environment variable, then:

    .venv\Scripts\python delegate\batch.py delegate\tasks.example.json
    .venv\Scripts\python delegate\agent.py <folder> <task.txt> --budget 1

Variables are listed in `config.example.env`.

## Guardrails
**Claude must not modify an imposed guardrail, even one Claude wrote itself.** Installation, limits and how to write
your own: [guardrails/README.md](guardrails/README.md).

## Limitations
- Windows only.
- `queue/add.ps1` runs any command it is given, without a sandbox. Do not let untrusted input reach it.
  The MCP example restricts the model to `jobs.json`; anyone who can edit that file controls what runs.
- `agent.py` pre-approves the tools passed with `--tools`. Adding `Bash` lets the agent run commands.
- Files listed for `batch.py` are sent to the API.
- One engine per queue folder, detected by process ID.
- Job files are named to the second: two jobs with the same name and priority added within one second overwrite
  each other.
- The engine stops after 10 idle minutes.
- There is no cancel command for a running job.

## Contact
Questions: [open an issue](https://github.com/Laiynss/claude-orchestration/issues/new) or write to laiynzz@proton.me.

## License
MIT, see `LICENSE`.
