# How to Claude

Claude is a tool that makes it easier to design an idea. It does not let you have it think in your place or find ideas
in your place.

There are two very distinct cases:
- Give it a general context + one sentence of execution.
- Give it a whole program to follow, complete and detailed, then tell it to execute.

If your prompt is between the two, the results will not be satisfying.

Never leave Claude without a reference, of whatever type (visual, oral, audio).

If it asks you questions whose answer is obvious, it is because it does not have enough context about you, either in
its memory or in the conversation.

Claude is not a storage machine: it optimizes on the last thing that was said. Context can be lost before the
conversation is full.

Compacting a conversation creates a summary with only the information needed to continue the last task that was being
executed. No rule set before it will be taken into account or respected.

## Teach it how to do the thing
Do not only say what you want: teach Claude how it is done. Point it to methods and tools that already exist, and
have it use them. Ideally, it creates nothing of its own.

- An existing tool has already been built, used and corrected by others. What Claude writes from scratch still has to
  be tested and fixed.
- A method you give it replaces one it would have to guess.

## It saves tokens
Working this way costs fewer tokens:
- with a method and a reference, it spends less on searching and trial and error;
- with an existing tool, it does not have to write, test and debug its own;
- with a clear request, there is less to redo.

## Example: Prisme, a custom tool
No existing tool covered the need, so I had one made. Claude did not decide what it should be: I told it exactly what
to do.

This custom tool, Prisme, greatly improves what Claude can do, and how fast, on specific points: maps, visual effects,
animation, editing, sound, video and 3D.

On large tasks that involve visuals, the token savings are very significant.

Prisme's code is not included in this repository.
