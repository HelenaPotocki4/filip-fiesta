---
applyTo: "**"
---

# Paused Task State Rule

## Rule

Before clearing or compacting context, write any explicitly paused or stopped tasks to
`SESSION_LOG.md` (and to the plan file if one exists) with a `⏸ PAUSED:` marker:

```
⏸ PAUSED: [task name] — user explicitly stopped; DO NOT RESUME without explicit instruction
```

**Marking a paused task as resumed:** when the user explicitly confirms resuming a
previously-paused task, append a new line below the `⏸ PAUSED:` entry (do not delete or edit
the original):

```
▶ RESUMED: [task name]
```

**Per-task, last-marker-wins**: a task's current status is whichever marker — `⏸ PAUSED:` or
`▶ RESUMED:` — is the LAST one written for that specific task name, by file position. Not the
last marker in the file overall (an unrelated task's `RESUMED` line never clears a different
task's active pause), and not "was it ever resumed" (if a task is paused, resumed, then paused
again under the same name, it is active again). The task name alone is enough to match the two
lines — the reason doesn't need to repeat.

After any context reset, treat **all** `<next_steps>` or planned continuations as **unconfirmed**.
Ask explicitly before resuming:

> "The summary shows [task] as the next step. Do you want to continue with that, or is something else first?"

This applies even if the summary says "continue with X" — the user's last instruction may have been to pause it.

## When writing a compaction summary

Include a `<paused_tasks>` block for any halted work so the machine-readable halt signal
survives the reset:

```xml
<paused_tasks>
  <task>
    <name>[task name]</name>
    <status>PAUSED — user explicitly stopped this task</status>
    <rule>DO NOT RESUME without explicit user confirmation</rule>
  </task>
</paused_tasks>
```

## Why

Context reset is goal-oriented. It preserves planned tasks and next steps but discards
conversational state — including "do not proceed." Making halt state file-based is the only
reliable fix. If a paused task is not written to disk, the next session will auto-resume it.

## Source

`docs/articles/COMPACTION_STOP_SIGNAL_LOSS.md`
Observed failure: agent resumed a paused task on the next session because the halt instruction
existed only in message history.

2026-07-06: `▶ RESUMED:` marker added — the `⏸ PAUSED:` convention had no way to mark a paused
task resolved, so a stale pause note could accumulate indefinitely.
