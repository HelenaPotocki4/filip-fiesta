# TM #90: `git branch -r --merged main` Silently Misses Squash-Merged Branches (June 2026)

**Doc Type**: Teachable Moment
**Tags**: git, squash-merge, branch-detection, housekeeping, GitHub CLI
**Date Added**: 2026-06-27

______________________________________________________________________

## What Happened

Housekeeping Step 6 used `git branch -r --merged main` to list stale remote branches. It
reported 7 branches — all correct. It silently missed `origin/feature/gift-card-gates`, which
had a merged PR (#115) but was still live on the remote.

## Root Cause

`git branch -r --merged <ref>` checks whether the branch **tip commit** is reachable from
`<ref>` in the commit graph. In a **squash merge**, GitHub creates one new commit on `main`
containing all the squashed changes — the original branch commits are not ancestors of `main`.
The branch tip is unreachable, so git considers it "not merged" and skips it silently.

The same blind spot applies to **rebase merges** (each commit is rewritten; originals are
not in `main`'s graph).

`git branch -r --merged` is only reliable for regular merge commits (merge commit with two parents — the branch tip IS in `main`'s history).

## Fix

Supplement with a GitHub API check for merged PRs whose branches still exist:

```bash
# Standard check (regular merge commits only):
git branch -r --merged main | grep -v "HEAD\|main"

# Squash/rebase-merged branches:
gh pr list --state merged --json headRefName,number --limit 100 \
  | jq -r '.[] | "\(.number) \(.headRefName)"' \
  | while read number branch; do
      git ls-remote --exit-code --quiet origin "$branch" 2>/dev/null && \
        echo "  origin/$branch (PR #$number squash-merged — branch not deleted)"
    done
```

Applied to: `.claude/skills/housekeeping/SKILL.md §Step 6`

## Source

June 2026 — housekeeping step 6 missed `origin/feature/gift-card-gates` despite its PR being merged. The branch tip was not reachable from `main` because the merge was a squash. Discovered during stale-branch cleanup. Template version: v2.44.0.

______________________________________________________________________

## Links

- 🔗 Concise: `docs/teachable-moments/TM_90_GIT_SQUASH_MERGE_BRANCH_DETECTION_CONCISE.md`
