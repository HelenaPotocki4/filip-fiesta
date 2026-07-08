# Compaction STOP Signal Loss

## Rule

Before running `/compact`: if any task was explicitly paused or stopped during this session,
write it to disk first — halt state is conversational and does not survive compaction.

**SESSION_LOG.md entry:**
```
⏸ PAUSED: [task name] — user explicitly stopped; DO NOT RESUME without explicit instruction
```

**plan file entry (if one exists):**
```
⏸ [task name] — PAUSED: explicitly halted by user. DO NOT RESUME without explicit user instruction.
```

**Marking a paused task as resumed:**
When the user explicitly confirms resuming a previously-paused task, append a new line below
the `⏸ PAUSED:` entry (do not delete or edit the original):
```
▶ RESUMED: [task name]
```
**Per-task, last-marker-wins**: a task's current status is whichever marker — `⏸ PAUSED:` or
`▶ RESUMED:` — is the LAST one written for that specific task name, by file position. Not the
last marker in the file overall (an unrelated task's `RESUMED` line never clears a different
task's active pause), and not "was it ever resumed" (if a task is paused, resumed, then paused
again under the same name, it is active again — the earlier resume no longer applies once a
later pause exists). The task name alone is enough
to match a `▶ RESUMED:` line to its `⏸ PAUSED:` entry — the reason doesn't need to repeat. This
is the exact matching logic `.claude/hooks/inject-paused-task-banner.ps1` implements.

Only after writing paused state to disk: run `/compact`.

## After compaction — reconfirm before resuming

Do not auto-proceed on any `<next_steps>`. Treat them all as **unconfirmed**. Ask explicitly before acting:

> "The summary shows [task] as the next step. Do you want to continue with that, or is something else first?"

This applies even if the summary says "continue with X" — the user's last instruction may have been to pause it.

## When writing a compaction summary

Include a `<paused_tasks>` block for any halted work:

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

Compaction is goal-oriented. It preserves planned tasks and next steps but discards
conversational state — including "do not proceed." Making halt state file-based is the
only reliable fix.

## Source

`docs/articles/COMPACTION_STOP_SIGNAL_LOSS.md`  
Observed failure: agent told user to run `/compact`, then resumed a paused task on the
next session because the halt instruction existed only in message history.

2026-07-06: `▶ RESUMED:` marker added — the `⏸ PAUSED:` convention had zero real usage in this
repo's history and no way to mark one resolved. A new opt-in `UserPromptSubmit` hook
(`.claude/hooks/inject-paused-task-banner.ps1`, see
`docs/articles/tools/HALT_STATE_AND_VERSION_DRIFT_BANNERS.md`) now force-injects a reminder for
any still-active pause every turn, closing the same "text-only convention nobody follows" gap
this rule already names as its own root cause.
