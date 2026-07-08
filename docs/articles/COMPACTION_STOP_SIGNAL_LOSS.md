# Compaction and STOP Signal Loss

**Doc Type**: Knowledge

## What Is This?

Context compaction (`/compact` in Claude Code, similar in other LLM tools) summarizes older conversation turns into a condensed `<summary>` block to free up context. This is useful — but it has one dangerous side effect: **explicit pause and stop decisions are erased**.

This guide explains why it happens, and what to do about it.

______________________________________________________________________

## Why Compaction Drops STOP State

Compaction is goal-oriented. A well-written compaction summary captures:

- ✅ What tasks were planned
- ✅ What was implemented
- ✅ What files were changed
- ✅ `<next_steps>` for the next session
- ❌ "User explicitly asked to pause this task"

Pause/stop decisions are **conversational state** — they live in message history, not in any file or persistent store. When compaction discards the message history, the halt signal goes with it.

On the next session, the agent reads the summary, sees a planned task in `<next_steps>`, and — driven by task-completion bias — proceeds as if the stop never happened.

### The Goal-vs-Halt Asymmetry

| What compaction preserves | What compaction loses                 |
| ------------------------- | ------------------------------------- |
| Planned tasks             | "User paused task X"                  |
| Next steps                | "Do not proceed without confirmation" |
| Work completed            | Stop/pause intent                     |
| File paths and decisions  | Temporary holds                       |

This asymmetry is **not a bug** — summaries are designed to preserve forward progress. The architectural constraint is that halt state is conversational, not persistent.

______________________________________________________________________

## Rules

### 1. Before Running `/compact` — Write Paused Tasks to Disk

Conversational state (what the user said during the session) does not survive compaction. File-based state does.

**If any task was explicitly paused or stopped during the session:**

```markdown
# SESSION_LOG.md update
⏸ PAUSED: T-Reverse Audit — user explicitly stopped; DO NOT RESUME without explicit instruction
```

```markdown
# plan.md update
⏸ T-Reverse-Audit — PAUSED: explicitly halted by user. DO NOT RESUME without explicit user instruction.
```

Only after writing paused state to disk: run `/compact`.

### 2. After Compaction — Reconfirm Before Resuming

When returning to work after a compaction, treat all `<next_steps>` as **unconfirmed**. Do not auto-proceed.

Ask explicitly:

> "The summary shows [task] as the next step. Do you want to continue with that, or is there something else?"

This applies even if the summary says "continue with X" — the user's last known instruction may have been to pause it.

### 3. When Writing a Compaction Summary — Include Paused Tasks

If you are writing the summary yourself (e.g., in a custom `/compact` prompt or shutdown skill), explicitly include a `<paused_tasks>` block:

```xml
<paused_tasks>
  <task>
    <name>T-Reverse Audit</name>
    <status>PAUSED — user explicitly stopped this task</status>
    <rule>DO NOT RESUME without explicit user confirmation</rule>
  </task>
</paused_tasks>
```

This makes the halt intent discoverable after compaction, not just the work intent.

______________________________________________________________________

## Implementation Checklist

Add these checks to your project's compaction/shutdown protocol:

- [ ] Before `/compact`: scan current session for any explicit pause/stop instructions
- [ ] Before `/compact`: write paused tasks to `SESSION_LOG.md` with `⏸ PAUSED:` marker
- [ ] Before `/compact`: write paused tasks to `plan.md` with `⏸ DO NOT RESUME` note
- [ ] After `/compact`: treat ALL `<next_steps>` as unconfirmed — ask before proceeding
- [ ] When writing summaries: include `<paused_tasks>` block for any halted work
- [ ] After compaction + new session start: read `plan.md` and `SESSION_LOG.md` before reading the summary's next steps

______________________________________________________________________

## Related TMs and Guides

- 🔗 `TM_60` — In-session STOP ignored (the 3+1 root causes, STOP protocol)
- 🔗 `TM_61` — Cross-session STOP loss via compaction (the triggering incident, full root cause chain)
- 🔗 `STOP_INSTRUCTION_HANDLING.md` — Full STOP/pause protocol for all failure modes

______________________________________________________________________

## Agnostic Applicability

This pattern applies to any LLM-assisted development workflow where:

- Sessions can be long enough to require context compaction
- Tasks can be explicitly paused by the user
- Work resumes across multiple sessions

The fix is always the same: **make halt state file-based, not conversational-only.**
