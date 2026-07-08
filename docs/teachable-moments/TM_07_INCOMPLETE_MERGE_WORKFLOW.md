# TM #7: Incomplete Merge Workflow (Feb 11, 2026)

**Problem**: Pushed branch but did NOT merge to main. User: "Where is it?"
**Root Cause**: Assumed "push" = "done". User's expectation: work is complete when visible on main.
**Solution**: Push branch → merge to main → push main → verify on remote.

## Rule

Pushing a branch is NOT done. The full workflow:

```bash
git push origin feature/name          # 1. Push branch
git checkout main                     # 2. Switch to main
git merge feature/name                # 3. Merge
git push origin main                  # 4. Push main
# Verify on GitHub that main has the changes
```

**Never say "done" after only pushing the branch.**

## Pattern

```
❌ git push origin feature/name → "Done!"
✅ Push branch → merge → push main → verify → "Done"
```

**Impact**: User couldn't find work; required extra coordination.
