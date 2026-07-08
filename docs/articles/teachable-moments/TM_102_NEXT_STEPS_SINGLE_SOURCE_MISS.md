# TM #102 — "What is next?" Answered from Single Source, Missed User Task

**Doc Type**: Teachable Moment
**Severity**: Medium
**Date**: 2026-07-04

______________________________________________________________________

## What Happened

User asked "what is next?" after a housekeeping session. Agent answered with only the
pending specs from `docs/specs/pending/INDEX.md` — 3 implementation tasks.

Missing from the answer: a **manual testing task** (Scenarios G + H for NI-5/NI-7
physical register binding) that had been the explicit "Your Step" next action in
`SESSION_LOG.md` since June 30.

User caught the omission: *"was there not a task of manual testing of new physical cash
register, or something like that?"*

______________________________________________________________________

## Root Cause

Agent checked only `INDEX.md` when answering "what is next?" User tasks — manual testing,
verification steps, decisions — are never in `INDEX.md`. They only appear in
`SESSION_LOG.md` next steps or similar handoff notes.

Single-source lookup → incomplete answer.

______________________________________________________________________

## Why SESSION_LOG.md Alone Is Not Enough Either

The inverse failure is also real: SESSION_LOG.md is written by the agent at session end
and can be wrong, outdated, or incomplete. It is a summary, not a verified state.

Correct approach: aggregate from multiple sources, then verify each item against ground
truth (git log + files on disk).

| Source           | Trust  | Use for                                  |
| ---------------- | ------ | ---------------------------------------- |
| `INDEX.md`       | Medium | Planned specs                            |
| `SESSION_LOG.md` | Low    | Hints about user tasks and blockers      |
| `git log`        | High   | What was actually done                   |
| Files on disk    | High   | Whether a spec/task is genuinely pending |

______________________________________________________________________

## Fix Applied

This repo already has `.claude/rules/list_pending_work.md` governing exactly this
question ("what's next?" → list pending work instead of asking) — a separate new rule
file (`next_steps_query.md`, as originally drafted for this incident) would duplicate it.
Instead, `list_pending_work.md`'s "Sources to check" list was extended with a 5th source —
**planned specs** (`docs/specs/pending/INDEX.md`) — and a verification instruction was added:
cross-check `SESSION_LOG.md` claims against `git log --oneline -10` and files on disk before
presenting the merged list, per the trust table above. The same additions were mirrored into
the newly-created `.github/instructions/list-pending-work.instructions.md` (this rule had no
Copilot mirror before now).

______________________________________________________________________

## Prevention

Before answering any "what is next?" or "what should I work on?" question:

1. Check `INDEX.md` for specs
1. Check `SESSION_LOG.md` for user tasks / blockers (low trust — verify)
1. Run `git log --oneline -10` to cross-check what was recently done
1. Verify spec files exist on disk
1. Present the merged, verified list with source noted for each item

## Source

Incident: 2026-07-04. Captured as a draft article and folded into this repo's KB on
2026-07-05, alongside TM #100 and TM #101 — three articles proposed together and processed
in one pass. See also TM #100, a structurally related incident on the same rule
(`list_pending_work.md`): a skill's own completion report being mistaken for having
satisfied this broader check.

## Related

- Concise version: `docs/teachable-moments/TM_102_NEXT_STEPS_SINGLE_SOURCE_MISS_CONCISE.md`
- Rule: `.claude/rules/list_pending_work.md`
- Copilot mirror: `.github/instructions/list-pending-work.instructions.md`
- `docs/articles/teachable-moments/TM_100_SKILL_REPORT_NOT_SUBSTITUTE_FOR_PENDING_WORK.md` —
  another gap in the same rule, fixed in the same pass
