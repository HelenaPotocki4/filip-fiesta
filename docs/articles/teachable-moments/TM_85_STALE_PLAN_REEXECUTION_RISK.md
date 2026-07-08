# TM #85 — Stale Plan File Re-execution Risk After CLI Crash

**Doc Type**: Teachable Moment
**Tags**: plan file, stale plan, CLI crash, session recovery, re-execution, git log check, compaction
**Date Added**: 2026-06-26

______________________________________________________________________

## What Happened

After a Claude Code CLI crash, the session was resumed in a new process. The previous plan
file (`start-with-that-tm-dreamy-tiger.md`) was still on disk and surfaced automatically
via a system-reminder at the start of the new session.

That plan described creating TM #84 + the review mode selection rule — work that had already
been completed and merged to main in PR #318 (v2.30.0). The plan file had no "done" marker.

The agent identified the plan as stale by cross-referencing `git log` before acting on it.
Had it not done that check, it would have attempted to create files that already existed,
bump version numbers already bumped, and open a PR for already-merged work.

______________________________________________________________________

## Root Cause

Plan files persist on disk across CLI crashes and compaction cycles. They carry no
completion state — a plan for shipped work looks identical to a plan for pending work.

The `compaction_stop.md` rule covers a different failure mode: halt state for explicitly
**paused** tasks is lost during compaction. That rule does not cover plans that are stale
because the **work shipped** — especially after a crash, where there is no compaction
summary to note "plan X is done."

The gap: no explicit gate requires comparing the plan file's stated work against `git log`
before the first action of a new session.

______________________________________________________________________

## Fix

At session start, when a plan file surfaces (via system-reminder or manual read):

1. Run `git log --oneline -10` before acting on the plan
1. Check whether the commits the plan describes are already in the log
1. If they are: treat the plan as stale — overwrite or archive it, then continue
1. If they are not: proceed normally

This check is already implicit in the `initialize` skill (step 4: "check current branch"
includes recent log). The new requirement is that the agent applies this check to the plan
file **explicitly** — not just as ambient context.

A stale plan is not an error; it is expected after a crash. The failure is acting on it
without verifying first.

______________________________________________________________________

## Related

- `compaction_stop.md` — covers halt state lost during compaction (different failure mode)
- `.claude/skills/initialize/` — session startup skill that runs `git log` at step 4
- TM #79 — task complexity escalation (mid-task re-assessment gate)

______________________________________________________________________

## Source

2026-06-26 — plan file for TM #84 + review mode selection rule (PR #318) surfaced after
CLI crash in the subsequent session. Identified as stale via `git log` check before
execution.
