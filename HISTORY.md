# History

**This is not a Git log.** The original setup was not under version control. This page was written on 2026-12-03.
Entries before Nov 9 come from the author's account (work done under another account); later entries come from
file dates, local editor snapshots and dates noted in the instruction file. There were no pull requests or
code reviews. All dates are in 2026.

| Date | What happened | Trace |
|---|---|---|
| Oct 3 | First rule in `CLAUDE.md` | author's account |
| Oct 3-17 | Two-week study of Claude's behaviour | author's account |
| Oct 19 | Custom tooling, prototype | author's account |
| Oct 23 | Custom tool finalised for certain tasks | author's account |
| Oct 26 | Rules in `CLAUDE.md` improved | author's account |
| Oct 28 | Follow-up study of the behaviour | author's account |
| Nov 1 | Tool extended to Blender, Roblox Studio, audio tracks and more | author's account |
| Nov 4 | Tool named "Prisme" | author's account |
| Nov 7 | `CLAUDE.md` rules rebuilt; first hooks and guardrails installed (prototype) and tested | author's account |
| Nov 9 | `deleguer.py`, the batch delegation script (now `delegate/batch.py`) | file date |
| Nov 12 | Render queue created (now `queue/`) | session record, file dates |
| Nov 12 | First snapshot of the shared instruction file, "common rules for all sessions", 26 lines | snapshot |
| Nov 15 | `agent.py`, the headless agent launcher (now `delegate/agent.py`) | file date |
| Nov 16-20 | Instruction file grows from 118 to 152 lines | snapshots |
| Nov 18 | Last change to the original queue engine | file date |
| Nov 19-22 | Rule against doing what is easy | noted in the file |
| Nov 21 | Instruction file retitled around prohibitions | snapshot |
| Nov 22 | Retitled again: only the user's words, facts, and prohibitions the user asked for; rule on working for the viewer | snapshot, noted in the file |
| Nov 25 | Rules against looking selectively, skimming and agreeing without checking; agents and compaction procedure | noted in the file |
| Nov 28 | Rule against creating what already exists in better form | noted in the file |
| Dec 3 | Rule against assuming more than what is said | noted in the file |
| Dec 3 | Public version: translation and configuration of the scripts, condensed `CLAUDE.md` with spelling corrected, new MCP example and demo, second version of the guardrails: finalised, then polished, plus custom guardrails | this repository |

Earlier states of the code are not included in this repository.
