# The study

Observations from one user's daily use of Claude, starting in October 2026 (dates in [HISTORY.md](HISTORY.md)).

## What went wrong, and the response

| What happened | Written rule ([CLAUDE.md](CLAUDE.md)) | Code |
|---|---|---|
| A question was treated as a go-ahead | A question is not a go-ahead | [explicit_go.py](guardrails/custom/explicit_go.py) |
| After a compaction, the summary led the assistant back to its own method instead of the user's | Agents, context and compaction | [no_compaction.py](guardrails/custom/no_compaction.py) |
| Heavy renders were started outside the queue on a loaded laptop | Heavy work goes through the queue | [queue_only.py](guardrails/custom/queue_only.py), [queue/](queue/) |
| The original had to stay untouched | | [keep_originals.py](guardrails/custom/keep_originals.py) |
| A refusal of one way of doing something was read as a refusal to take part at all | Forbidden: assuming more than what is said | |
| Hours were spent building by hand what the existing product and its community tools already provided | Forbidden: creating what already exists in better form | |
| Instructions have to be read before acting | Read the whole file before any action | [guard.py](guardrails/guard.py) |

## What code can and cannot enforce

A script can check that a command matches a pattern, or that lines of a file were returned to the model. It cannot
check that they were understood, or that nothing was assumed. Those stay written rules.
See [Writing your own](guardrails/README.md#writing-your-own).

## Conclusions on prompting

See [How to Claude](HOW_TO_CLAUDE.md).

## Status

The public guardrails are rewrites for this repository. The read-first guardrail has been tested with simulated hook
events only. Limits are listed next to each of them in [guardrails/README.md](guardrails/README.md).
