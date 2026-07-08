# TM #76 — Squash-Merge Deletes Base Branch and Auto-Closes Stacked PRs

**Doc Type**: Teachable Moment
**Tags**: GitHub, Pull Request, Squash Merge, Stacked PRs, Branch Cleanup, git rebase, PR workflow
**Date Added**: 2026-06-23

______________________________________________________________________

## What Happened

PR #297 (`fix/quality-tab-layout`) was squash-merged via `gh pr merge --squash`. GitHub's
default squash-merge behaviour deleted the source branch (`fix/quality-tab-layout`) after
merge. PR #298 was stacked on top of it (`fix/quality-tab-cards` targeting `fix/quality-tab-layout`
as its base). When the base branch disappeared, GitHub auto-closed PR #298 with the reason:
"closed because the base branch was deleted."

Attempts to fix PR #298 failed:

- `gh pr merge #298` → "not mergeable: merge commit cannot be cleanly created"
- GitHub UI showed no option to change the base branch of a **closed** PR

______________________________________________________________________

## Root Cause

GitHub resolves a PR's base branch at close time. If the base branch is deleted (which
squash-merge does by default), the PR is closed immediately with no opportunity to redirect
it. This is not recoverable on the closed PR itself.

Stacked PRs are structurally fragile against squash-merges when the intermediate branches
are cleaned up.

______________________________________________________________________

## Fix (after the fact)

1. Identify what commits are on the feature branch that didn't land in main:
   ```
   git log origin/main..fix/quality-tab-cards
   ```
1. Rebase onto main:
   ```
   git checkout fix/quality-tab-cards
   git rebase origin/main
   git push --force-with-lease
   ```
1. Create a new PR targeting `main` directly:
   ```
   gh pr create --title "..." --base main
   ```

The new PR (#299) replaced the auto-closed #298.

______________________________________________________________________

## Prevention

Two options:

| Option                                                         | Trade-off                                                                          |
| -------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| **Don't use squash-merge when PRs are stacked**                | Preserves base branch; merge commit history stays                                  |
| **Rebase stacked branch onto main before merging the base PR** | Breaks the stack before squash-merge runs; the second PR is already targeting main |

The simpler default: **never stack a PR on a non-main branch unless you are prepared to
rebase it before the base branch is merged**. If squash-merge is the team standard,
stacking on feature branches is structurally unsafe.

______________________________________________________________________

## Related

- PR #298 (auto-closed), PR #299 (replacement)
- `docs/articles/patterns/GIT_BRANCH_PROTECTION_RULES.md` — branch naming conventions

______________________________________________________________________

## Source

Observed: 2026-06-23 quality tab refactor session.
PR #297 squash-merged → PR #298 auto-closed → created PR #299 as replacement.
