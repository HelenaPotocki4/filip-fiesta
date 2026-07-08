# TM #85: Stale Plan File Re-execution Risk After CLI Crash (June 2026)

**Doc Type**: Teachable Moment
**Tags**: plan file, stale plan, CLI crash, session recovery, re-execution, git log check, compaction
**Date Added**: 2026-06-26

## What Happened

After a Claude Code CLI crash, a resumed session surfaced a leftover plan file describing
work (TM #84 + the review mode selection rule) that had already been completed and merged
in PR #318. The plan file carried no "done" marker. The agent caught this by cross-referencing
`git log` before acting — had it not, it would have recreated already-existing files, rebumped
version numbers, and opened a PR for already-merged work.

## Root Cause

Plan files persist on disk across CLI crashes and compaction cycles but carry no completion
state — a plan for shipped work looks identical to a plan for pending work. The existing
`compaction_stop.md` rule covers a different failure mode (halt state for explicitly paused
tasks lost during compaction), not plans that are stale because the work already shipped,
especially after a crash with no compaction summary to flag it.

## Rule

At session start, when a plan file surfaces (via system-reminder or manual read): run
`git log --oneline -10` before acting on it, check whether the commits it describes are
already present, and if so treat the plan as stale (overwrite or archive it) rather than
re-executing. A stale plan is expected after a crash; the failure is acting on it without
verifying first.

## Links

- Full article: `docs/articles/teachable-moments/TM_85_STALE_PLAN_REEXECUTION_RISK.md`
