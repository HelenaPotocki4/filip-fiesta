# TM #76: Squash-Merge Deletes Base Branch and Auto-Closes Stacked PRs

**Doc Type**: Teachable Moment
**Tags**: GitHub, Pull Request, Squash Merge, Stacked PRs, Branch Cleanup, git rebase, PR workflow
**Date Added**: 2026-06-23

## What Happened

PR #297 (`fix/quality-tab-layout`) was squash-merged via `gh pr merge --squash`, which by default
deleted the source branch. PR #298 was stacked on top of it, targeting `fix/quality-tab-layout`
as its base. When that base branch disappeared, GitHub auto-closed PR #298 with "closed because
the base branch was deleted." Attempts to re-merge or change the base of the closed PR failed —
`gh pr merge #298` reported "not mergeable," and the GitHub UI offers no base-branch change for a
closed PR.

## Root Cause

GitHub resolves a PR's base branch at close time. If that base branch is deleted (which
squash-merge does by default), the PR closes immediately with no chance to redirect it — not
recoverable on the closed PR itself. Stacked PRs are structurally fragile against squash-merges
once the intermediate branch is cleaned up.

## Fix

Identify commits on the feature branch not yet in main (`git log origin/main..<branch>`), rebase
the branch onto main (`git rebase origin/main` + `git push --force-with-lease`), then open a new
PR targeting `main` directly. The new PR (#299) replaced the auto-closed #298.

**Prevention**: either avoid squash-merge when PRs are stacked, or rebase the stacked branch onto
main before merging the base PR so it already targets main. If squash-merge is the team standard,
stacking a PR on a non-main branch is unsafe unless rebased before the base PR merges.

## Links

- Full article: `docs/articles/teachable-moments/TM_76_SQUASH_MERGE_CLOSES_STACKED_PRS.md`
