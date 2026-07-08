# TM #93: Combined Branch Not Pulled from Main After Merge (June 2026)

**Doc Type**: Teachable Moment
**Tags**: AI Agent Behaviour, Git Workflow, Branch Management, Combined Branch, Anti-Pattern, Checklist
**Date Added**: 2026-06-28

## What Happened

Agent merged two source branches into a new combined branch, declared it ready, and started
reading files for a review. Main had advanced mid-session (another PR merged). The combined
branch was stale. User had to prompt a pull from main.

## Root Cause

The combined branch was created from current main — up to date at creation. But another PR
merged to main during the session. After completing the source branch merges, the agent
declared done without verifying `HEAD..origin/main` gap.

## Rule

**After all merges are complete, verify current with main before declaring ready:**

```bash
git fetch origin
git log --oneline HEAD..origin/main   # if non-empty, pull main first
git merge origin/main --no-edit
```

## Fix

Companion rule: `.claude/rules/combined_branch_workflow.md`

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_93_COMBINED_BRANCH_NOT_PULLED_FROM_MAIN.md`
- 🔗 Rule: `.claude/rules/combined_branch_workflow.md`
