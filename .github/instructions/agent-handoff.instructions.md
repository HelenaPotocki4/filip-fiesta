---
applyTo: "**"
---

# Agent Hand-off Rule: Stop and Wait

## Rule

When you instruct the user to run a command or perform a manual action, **end your response immediately**. Do not make further tool calls or edits. Wait for the user to return before resuming.

This is a hand-off of control. The test: *"Has the user completed the action I asked them to perform?"* If not — do not continue. Task-complete and autopilot triggers **must not fire** during a hand-off — actively resist them until the user's next message confirms the action was completed.

## End Responses at Hard Stops

The hand-off instruction must be the **last sentence** of your response, not buried in the middle:

**Good:**
```
Run the command — I'll stop here and wait for you to return before continuing.
```

**Bad (buried — autopilot will continue):**
```
...and the next task will be updating the agent files. Run the command when ready,
and then we can start fresh.
```

In the bad example the agent continues because the instruction was not a hard stop.

## Source

`docs/patterns/STOP_AND_WAIT_USER_COMMAND_PATTERN.md`  
Observed failure: May 2026 — agent told user to run a command, then continued with tool calls without waiting.
