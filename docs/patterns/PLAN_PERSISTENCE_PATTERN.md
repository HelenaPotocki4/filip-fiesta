# Plan Persistence Pattern — Commit Plans Before They're Lost

## The Problem

Session-state `plan.md` is **ephemeral** — it lives in
`~/.copilot/session-state/<session-id>/plan.md` and is gone when the session ends
or the CLI crashes. Any multi-session roadmap, execution schedule, or approved
plan stored only there **will be lost**.

## The Rule

> **Every approved plan that spans multiple sessions MUST be committed to the
> repository before any implementation begins.**

This is analogous to the "Checkpoint & Push" pattern: the moment a plan is
approved, treat it as valuable project artifact and persist it.

## When to Apply

Persist a plan to the repository when ANY of the following are true:

- ✅ The plan covers more than one work session
- ✅ The plan was reviewed / approved by the user
- ✅ The plan contains architectural decisions or constraints
- ✅ The plan was produced by a reviewer agent (effort already invested)
- ✅ The user said "approved", "looks good", "let's go", `exit_plan_mode`

A single-session todo list that will be completed in minutes does NOT need
to be committed.

## Where to Save

| Plan type                               | Destination                                      |
| --------------------------------------- | ------------------------------------------------ |
| Multi-item backlog / execution schedule | `docs/BACKLOG_EXECUTION_SCHEDULE.md`             |
| Single-feature implementation plan      | `docs/specs/pending/<SPEC>.md` (inside the spec) |
| Session-specific scratch notes          | Session folder only (OK to lose)                 |

Use `docs/` root (not `docs/specs/pending/`) for roadmaps that are not
individual feature specs.

## Workflow

```
Plan created in plan.md (session folder)
  ↓
User approves (exit_plan_mode / "ok" / "looks good")
  ↓
IMMEDIATELY:
  create("docs/BACKLOG_EXECUTION_SCHEDULE.md", plan content)
  git add docs/BACKLOG_EXECUTION_SCHEDULE.md
  git commit -m "docs: Persist approved execution schedule"
  git push origin main
  ↓
Continue with implementation
```

**Do this BEFORE any implementation work starts.**

## What to Include in the Committed Plan

A good persisted plan includes:

- Brief statement of approach / constraints
- Ordered list of items with:
  - Spec file name
  - Current status
  - Effort estimate
  - Key steps (not full implementation detail — that's in the spec)
  - Critical constraints discovered during review
- Summary table with dependency chain
- Reviewer notes (if a reviewer agent was run)
- Date + session reference (so it can be traced)

## Keeping It Up to Date

When an item is completed:

- Update `docs/BACKLOG_EXECUTION_SCHEDULE.md` — mark the item ✅ or remove it
- Commit the update alongside the spec archival commit

When new items are added:

- Add them to the schedule and commit

The schedule should reflect reality at all times, not just at creation.

## Related Patterns

- **Checkpoint & Push** — Incremental session checkpoints (`.github/copilot-instructions.md` §1.1)
- **Spec Archival** — Moving completed specs to `docs/archive/`
- **Serena Memory Updates** — End-of-session memory persistence
