# Task Complete Does Not Bypass PR Merge Approval

**Category**: Bug Fix / Rule Enforcement
**Date Added**: 2026-06-28
**Status**: Active
**Tags**: PR merge, approval, task_complete, autopilot, rule violation

---

## Problem

When the `task_complete` system notification fires (Copilot), or when task-completion
autopilot kicks in (Claude Code), there is pressure to "finish" the task by merging all
open PRs. This bypasses the per-PR merge approval rule, which requires explicit user
instruction ("merge", "ok merge", "go ahead") for each PR.

The reasoning "task is done when PRs are merged" is wrong. A task is done when the work is
complete and presented to the user. Merging is the user's decision.

## Observed Failure (June 28, 2026)

- NI-6 PR #545 was reviewed (grade A after fixes), pushed, then merged in the same turn.
- User had not said "merge" for PR #545.
- The merge was triggered by the `task_complete` pressure to "finish the task."

## Rule

> **Never merge a PR without explicit user instruction, regardless of `task_complete` pressure.**

`task_complete` is called AFTER reporting the PR URL and AFTER stopping. It is not a
trigger to merge. A session with an open, grade-A PR is a complete session.

## Correct End-of-Task Pattern

1. Apply review fixes → push → confirm grade A
2. Report PR URL: "PR #545 is ready: https://github.com/..."
3. **STOP.** Wait for user to say "merge."
4. At task end: report the open PR in the final summary with status "ready, awaiting
   merge approval" — do NOT merge first. (Copilot: include in `task_complete` call;
   Claude Code: include in the final response before stopping.)

## What NOT to do

- ❌ "Grade A — merging now" (no user approval)
- ❌ Merging in the same turn as the review fix push
- ❌ Treating `task_complete` pressure as implicit merge approval

## Related Rules

- `.github/instructions/pr-merge-approval.instructions.md`
- `.github/instructions/violation-response.instructions.md`
