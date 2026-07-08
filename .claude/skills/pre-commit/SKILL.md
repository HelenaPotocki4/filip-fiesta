---
description: Run pre-commit validation checks before committing code
allowed-tools: Read Glob Grep Bash
model: haiku
effort: medium
---

# Pre-Commit Validation

Run mandatory quality checks before committing:

## 1. Check for common issues

### Imports/References
!`git diff --cached --name-only | head -20`

### Look for debugging artifacts
!`git diff --cached | grep -n "console\.log\|print(\|debugger\|TODO\|FIXME\|HACK" || echo "No debug artifacts found"`

### Look for secrets
!`git diff --cached | grep -in "password\|secret\|api.key\|token.*=\|private.key" || echo "No potential secrets found"`

## 2. Verify test status
Check if tests exist and are relevant:
!`git diff --cached --name-only | grep -E "\.(py|ts|js|cs|java|go)$" | head -5`

## 3. Documentation check
- Changed files have updated documentation?
- Public APIs documented?
- Breaking changes noted?

## 4. Checklist Summary

Report pass/fail for each:
| Check | Status |
|-------|--------|
| No secrets/credentials | ✅/❌ |
| No debug artifacts | ✅/❌ |
| Tests passing | ✅/❌ |
| Documentation updated | ✅/❌ |
| Imports/references valid | ✅/❌ |
| Type safety maintained | ✅/❌ |

If any ❌: List specific issues and suggest fixes.
If all ✅: Report "Ready to commit" with suggested commit message.
