---
description: Force a real stop mid-task — Claude drops the current task and fully engages your question or correction. Safe word for focus mode.
model: inherit
effort: low
---

# /clarify — Force Stop

You have been invoked as an explicit interrupt signal. The user needs Claude to stop
the current task and engage fully with their question or correction.

## Immediate action

1. At the next response boundary, drop the task — do not start the next step
2. Acknowledge the interrupt: "Stopping [task name]. What's the question?"
3. Engage the user's message fully
4. When the clarification is resolved, ask: "Ready to resume [task name], or is there
   something else first?"

## Do not

- Finish the current edit or tool call before stopping
- Ask the user to repeat themselves
- Auto-resume the task after answering — always wait for explicit confirmation
