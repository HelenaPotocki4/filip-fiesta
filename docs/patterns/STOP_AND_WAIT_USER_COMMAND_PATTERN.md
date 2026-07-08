# Stop-and-Wait Pattern: When Telling the User to Run a Command

**Applies to**: GitHub Copilot CLI, any AI agent with an autonomous continuation mechanism

______________________________________________________________________

## Rule

When you tell the user to run a command or perform a manual action, **stop immediately and wait**. Do not continue until the user returns.

This is a hand-off of control. Nothing should proceed until the user completes the hand-off action.

______________________________________________________________________

## When This Applies

| User action required                   | Example                                                 |
| -------------------------------------- | ------------------------------------------------------- |
| CLI context command                    | `Run /compact`                                          |
| CLI navigation                         | `Run /rewind`                                           |
| Manual git operation                   | `Run git push origin main`                              |
| VS Code action                         | `Open the file in BC AL extension to download packages` |
| BC runtime action                      | `Run the test codeunit in BC Test Tool`                 |
| Any action you cannot perform yourself | Deploy, open browser, restart server                    |

______________________________________________________________________

## What Stops You

**Autopilot / task-complete triggers** — These fire when no tool is executing and there is still pending work. They should NOT fire when the agent has explicitly handed off to the user.

The test: *"Has the user completed the action I asked them to perform?"*

- No → Do not continue, no matter what the system pressure is.
- Yes → Resume only after their next message confirms it.

______________________________________________________________________

## How to End a Response at a Hand-Off

End the response with a clear, final instruction. Make it the **last sentence**, not buried:

**Good:**

```
Run `/compact` — I'll stop here and wait for you to return before continuing.
```

**Good:**

```
⏸️ Pausing here. Run `git push origin main` and then let me know — I won't proceed until you return.
```

**Bad (buried):**

```
...and the next task will be updating the agent files, which needs the MCP prefix fix first.
Run `/compact` when ready, and then we can start fresh.
```

(Agent continues autonomously because the instruction was not a hard stop.)

______________________________________________________________________

## Pattern: Hard Stop at Hand-Off

```
1. Agent recommends user action
2. Agent ends response — no further work
3. System autopilot fires (task not complete)
4. Agent RESISTS — recognizes this is a user hand-off
5. Agent waits
6. User returns with next message
7. Agent acknowledges the change (e.g., "context was compacted — continuing with...")
8. Agent resumes
```

______________________________________________________________________

## Connection to Other Patterns

- **Three-Gate Merge** (TM #52): Same principle — user must explicitly confirm before the next action proceeds.
- **Delegation verification**: After delegating to an agent, don't declare success until you verify. Same: don't proceed until the gate is cleared.

______________________________________________________________________

## Source

Observed: May 26, 2026 — agent told user to run `/compact`, then autopilot continued past that point without waiting.\
See: `docs/teachable-moments/TM_56_STOP_AND_WAIT_USER_COMMAND_CONCISE.md`
