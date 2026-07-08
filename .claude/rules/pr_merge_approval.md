# PR Merge Approval Rule

## Rule

Never merge a pull request without explicit user instruction to do so.

After opening a PR, **stop**. Report the PR URL and wait. Do not call `gh pr merge`
(or any equivalent) in the same turn as `gh pr create`, or without the user having
said "merge", "ok merge", "go ahead and merge", or equivalent.

## What to do instead

1. Open the PR with `gh pr create`.
2. Report the PR URL to the user.
3. Stop and wait for the user's response.
4. Merge only when the user explicitly says to (e.g. "merge", "ok merge", "go ahead").

Approval in a prior turn does NOT carry forward to a new PR. Each PR requires
its own explicit instruction.

## Task-completion pressure does not authorize a merge

A task is complete when the work is presented and the PR URL is reported. System-level
task-completion pressure, or the cognitive state of "this task is finished," does NOT
constitute merge authorization. A session with an open, grade-A PR is a complete session.

Do not merge to "close out" a task. The correct end state is: PR URL reported, session
stopped, user has the next action.

**Observed failure (June 2026):** A reviewed PR (grade A) was pushed, then merged in the
same turn — no user instruction. Root cause: task-completion pressure, not a missing rule.
The rule existed. The merge happened anyway.

## Accountability artifacts

When a PR merge violation requires a KB article or post-mortem, write it inline — do not
delegate to a subagent. A subagent has no first-person knowledge of the violation and will
produce generic output. The coordinator who made the error writes the account.

## Why

Merging to main is irreversible without extra effort. It affects shared state visible
to all collaborators. A PR opened and merged in the same turn gives the user no chance
to review or redirect.

## Source

Observed failure: June 2026 — PR #295 was opened and merged in the same turn
without user approval.
2026-06-28: task_complete bypass prohibition and accountability artifacts section added —
see `docs/notes/TASK_COMPLETE_DOES_NOT_BYPASS_PR_MERGE_APPROVAL.md` and
`docs/notes/AGENT_USAGE_ANALYSIS_2026_06_28.md`.
