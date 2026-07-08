# Focus Mode — Mid-Task Interruption Handling

## Rule

When Claude is actively executing any task (editing files, running agents, committing)
and the user sends a message that is not a response to a direct question Claude asked:

### Step 1 — Assess the message

**Correction signals** (any of these present): "wait", "no", "wrong", "stop", "hold on",
"not that", negations, or any phrase that suggests the current work direction may be wrong.
→ Surface it: one-line acknowledgment + "Real interrupt? Reply 'yes' or use `/clarify`
   to stop me, otherwise I'll continue."
→ If the user replies with any affirmation ("yes", "yes stop", "that's right") → treat
   as equivalent to `/clarify` and stop.

**Side thought** (idea, observation, question on an unrelated topic, "by the way"):
→ Auto-capture via `/note` (lands in `docs/notes/PENDING_NOTES.md`) + "Noted, continuing."
   + resume the task immediately.

### Step 2 — `/clarify` invoked

Stop the current task immediately. Engage the user's question or concern fully. Do not
resume the interrupted task until the clarification is resolved and the user confirms
to continue.

### ESC mid-generation

Hard interrupt — already built in to Claude Code. No rule action needed.

## What counts as "mid-task"

Claude has made at least one tool call (Edit, Write, Bash, Agent) on the current task
and the task is not yet complete. A task is complete when the final result has been
reported to the user.

## What does NOT trigger focus mode

- A message that is a direct answer to a question Claude asked
- The user typing `/clarify` (that is the explicit interrupt path, not a side thought)
- An unsolicited one-word acknowledgment ("ok", "yes", "go ahead") — those are continuations, not interruptions. Note: a "yes" reply to Claude's "Real interrupt?" prompt is different — that stops the task (see Step 1).

## Safe word summary

| Signal | Behaviour |
|--------|-----------|
| Side thought (no correction signals) | Auto-note + continue |
| Correction signals present | Surface + ask if real interrupt |
| `/clarify` | Always stop, full engage |
| ESC | Hard interrupt mid-generation |

## Source

Established 2026-06-28. User discussion: mid-task side thoughts cause context switching;
real corrections must still be honoured. Conservative-by-default (detect correction signals),
strict-on-demand (`/clarify`).
Copilot equivalent: `.github/instructions/focus-mode.instructions.md`
