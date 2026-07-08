---
applyTo: "**"
---

# State Persistence — Save Checkpoints for Multi-Step Tasks

## Rule

For any multi-step migration, batch operation, or long-running task, save execution
checkpoints at meaningful milestones so failures can resume without restarting from scratch.

## What "meaningful milestone" means

- After completing a discrete phase (e.g., after all files in a batch are renamed)
- After a non-reversible action (e.g., after a database migration step is applied)
- After any step that took more than ~2 minutes to complete

## How to save state

Write progress to the plan file or `SESSION_LOG.md`:

```
COMPLETED: [step name] — [N/M items processed]
NEXT: [next step name]
```

## Why

A batch task that processes items 1–50 of 200 and then fails must not restart from item 1.
Without checkpoints, re-runs produce duplicates, missed items, or corrupt state. The note
costs 5 seconds; restarting from scratch can cost hours.
