# TM #93: Combined Branch Not Pulled from Main After Merge — User Had to Prompt It

**Doc Type**: Teachable Moment
**Tags**: AI Agent Behaviour, Git Workflow, Branch Management, Combined Branch, Anti-Pattern, Checklist
**Date Added**: 2026-06-28

______________________________________________________________________

## What Happened

The user asked to merge two existing branches (PR #535 and #536) into a new combined branch:

> "merge them into new branch, then checkout that branch"

The agent:

1. Created `docs/register-binding-combined` from main ✅
1. Merged `origin/docs/archive-physical-register-binding-spec` ✅
1. Merged `origin/docs/register-binding-manual-fixes-and-gaps` ✅
1. Resolved conflicts ✅
1. Committed the merge ✅

Then declared the branch ready and started reading files for a review.

The problem: main had advanced since the source branches were created (PR #537 was merged
to main during this session). The combined branch started current with main at creation time —
but became stale mid-session when PR #537 merged. A `git log --oneline HEAD..origin/main`
check after the merge commit would have shown this immediately. The agent did not run it.

> "wait, this is not what I wanted. First, pull changes from main to this branch"

The agent did not proactively pull from main. The user had to prompt it.

______________________________________________________________________

## Root Cause

The combined branch was created from the current main at creation time — so at creation it
was up to date. But PR #537 had been merged to main earlier in the same session. The source
branches (PR #535, #536) predated that merge.

After resolving the merge conflicts and committing, the agent declared "done" without
verifying the branch was current with main. A `git log --oneline origin/main..HEAD` check
would have shown the gap immediately.

______________________________________________________________________

## Rule

**After creating a combined branch and merging source branches, always verify it is current
with main before declaring ready.**

Companion rule: `.claude/rules/combined_branch_workflow.md`

```bash
git fetch origin
git log --oneline origin/main..HEAD    # commits on branch not on main
git log --oneline HEAD..origin/main    # commits on main not on branch ← this is the gap
```

If `HEAD..origin/main` shows any commits, pull main before continuing:

```bash
git merge origin/main --no-edit
```

This is especially important when:

- Multiple PRs are being combined into one branch
- The session is long and main may have advanced during the session
- Any other PR was merged to main earlier in the same session

______________________________________________________________________

## Solution — Corrected Combined Branch Workflow

```bash
1. git checkout main && git pull origin main
2. git checkout -b docs/combined-branch
3. git merge origin/branch-A --no-edit
4. git merge origin/branch-B --no-edit
5. [resolve conflicts if any]
6. git fetch origin
7. git log --oneline HEAD..origin/main   ← verify gap is zero
8. git merge origin/main --no-edit       ← pull if gap exists
9. git push origin docs/combined-branch
10. Now the branch is ready for review
```

Steps 7+8 are the ones that were skipped.

______________________________________________________________________

## Source

2026-06-28 session — after combining PR #535 and #536 into `docs/register-binding-combined`,
the branch was not pulled from main (which had PR #537 merged). User had to prompt a pull
before the review could proceed.
