# Guardrails

> **Warning: Claude must not modify an imposed guardrail, even one Claude wrote itself.**
> Only the user changes, disables or removes it. A guardrail that gets in the way is reported to the user, not
> edited, bypassed or worked around.

`CLAUDE.md` says what to do. A guardrail is code run by Claude Code that refuses an action. This one forces
`CLAUDE.md` to be read, and blocks every tool call until that is done.

**Status:** an earlier version of this guardrail was used in a real setup. This rewrite has been tested with
simulated hook events only.

## What the read-first guardrail does (`guard.py`)
- Before the files in `config.json` are read in full, the only tool allowed is `Read` on those files.
- "In full" means `Read` returned every line, in one call or several.
- The record is cleared at session start, resume, clear, fork and compaction, and a changed file must be read again.
- Each subagent must read the files itself.
- Files under `required` must exist: if one is missing, everything is blocked.
- Files under `if_present` must be read only when they exist. By default this is the project's `CLAUDE.md`, so a
  project without one is not blocked.
- An internal error blocks.

## Install (the user does it, not Claude)

    powershell -NoProfile -ExecutionPolicy Bypass -File guardrails\install.ps1 -Preview
    powershell -NoProfile -ExecutionPolicy Bypass -File guardrails\install.ps1

The second command needs an administrator PowerShell. It copies the guardrail to
`C:\Program Files\ClaudeCode\guardrails` and writes `C:\Program Files\ClaudeCode\managed-settings.json`.
Hooks set there cannot be disabled by user or project settings. It refuses to overwrite an existing file.
`config.json` accepts `{project}` and `~`, for example `{"required": ["~/.claude/CLAUDE.md"]}`.
Requires Claude Code 2.1.295 or later (`onFailure: block`).

## What makes "Claude cannot modify it" true, and its limits
- The real barrier is the Windows permission on `Program Files`: writing there needs administrator rights.
  **Never run Claude Code as administrator**, and never approve an elevation prompt it triggers.
- The script also refuses edits to its own folder, to managed settings and to `.claude` settings files. For shell
  commands this is a text match that can be circumvented; it is not a security boundary.
- The copy in this repository is not protected until installed. Python must be somewhere a normal user cannot write.
- `CLAUDE.md` itself is not locked. A file listed under `if_present` that gets deleted is no longer asked for.
- It proves the lines were returned to the model, not that they were understood or followed.
- The record of what was read lives in a user folder; it is not tamper-proof.

## Writing your own
Start from something that actually went wrong, then pick the moment where code can see it.

| Need | Hook event | How |
|---|---|---|
| Forbid a command or a tool | `PreToolUse` | match `tool_name` / `tool_input`, exit 2 |
| Require something to have happened first | `PostToolUse` records, `PreToolUse` checks | state file per session |
| Depend on what the user said | `UserPromptSubmit` | read `prompt`, store a flag |
| Act around compaction | `PreCompact` | exit 2 refuses it |
| Reset or remind | `SessionStart` | stdout is added to the context |

Rules that keep a guardrail honest:
1. Block with **exit code 2**. Another error code lets the action through, unless the hook sets `onFailure: block`.
2. Catch every exception and exit 2.
3. Say in the message what to do instead.
4. Test both cases: what must be blocked and what must pass.
5. Do not turn a judgement into a mechanical check. "Look at everything", "do not assume" or "is it beautiful"
   cannot be verified by a script; a script that pretends to will be satisfied instead of the rule.

## Examples from experience (`custom/`)
| File | What went wrong | What it blocks | Limit |
|---|---|---|---|
| `queue_only.py` | heavy renders started outside the queue | `remotion render`, background Blender | only the listed patterns |
| `explicit_go.py` | a question treated as a go-ahead | changes and commands without an explicit "do it" | literal match: "do it later?" would pass |
| `no_compaction.py` | after compaction, the user's method was lost | compaction | a request that already hit the limit fails |
| `keep_originals.py` | the original must stay untouched | file edits under given folders | does not cover shell commands |

To enable one, add it next to the others in the managed settings (copy it into the protected folder first):

    "PreToolUse": [
      {"matcher": "Bash|PowerShell",
       "hooks": [{"type": "command", "command": "C:\\Program Files\\Python312\\python.exe",
                  "args": ["-I", "C:\\Program Files\\ClaudeCode\\guardrails\\queue_only.py"],
                  "onFailure": "block"}]}
    ]

`explicit_go.py` is registered twice: under `UserPromptSubmit` (no matcher) and under `PreToolUse` with matcher
`Edit|Write|NotebookEdit|Bash|PowerShell`.
