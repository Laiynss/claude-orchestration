"""PreCompact: refuse compaction, so that work continues in a new session that reads the rules again.

Experience behind it: after a compaction, the summary led the assistant back to its own method instead of the user's.
If compaction was needed to recover from a context-limit error, refusing it makes that request fail.
Hand over to a new session before reaching that point.
"""
import sys

sys.stderr.write("GUARDRAIL: compaction refused. Start a new session with the rules and a handover, and continue there.\n")
sys.exit(2)
