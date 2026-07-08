# TM #6: Branch Scope Creep — Modifying Unrelated Files (Feb 11, 2026)

**Problem**: Modified `copilot-instructions.md` on a BC27-specific branch instead of creating a separate branch.
**Root Cause**: Discovered a related issue mid-work and fixed it on the same branch.
**Solution**: `git stash` → `git checkout main` → new branch → `git stash pop`.

## Rule

**One branch = one concern.** When you discover an unrelated issue mid-work:

1. `git stash` current changes
1. `git checkout main && git checkout -b fix/unrelated-issue`
1. `git stash pop` to apply stash on new branch
1. Fix the unrelated issue on the new branch

Ask yourself: *"Does this change relate to the branch's stated purpose?"*

- YES → fix here
- NO → stash, new branch, fix there

## Pattern

```
❌ Fix unrelated issue on current branch
✅ One branch = one concern; new concern → new branch
```

**Impact**: Mixed concerns make PRs harder to review and revert.
