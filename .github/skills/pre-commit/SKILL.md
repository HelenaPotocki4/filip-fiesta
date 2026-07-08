---
name: pre-commit
description: |
  Run pre-commit validation checks before committing code changes. Use when asked to
  validate, check, or review staged changes before a commit. Checks for secrets,
  debug artifacts, test coverage, and documentation completeness.
---

# Pre-Commit Validation

Run mandatory quality checks before committing. Work through each section and report
pass/fail for every item.

## Step 1 — Identify staged files

```
git diff --cached --name-only
```

List the files about to be committed.

## Step 2 — Scan for debugging artifacts

```
git diff --cached | grep -n "console\.log\|print(\|debugger\|TODO\|FIXME\|HACK"
```

Flag any hits — do not block on TODOs if they are intentional and noted.

## Step 3 — Scan for potential secrets

```
git diff --cached | grep -in "password\s*=\|secret\s*=\|api.key\s*=\|token\s*=\|private.key"
```

Flag any hits. Secrets must not be committed.

## Step 4 — Check imports and references

```
git diff --cached --name-only
```

For each changed source file, verify:
- All imports/using statements resolve (no missing symbols introduced)
- No references to deleted or renamed functions/classes
- No circular dependencies introduced

## Step 5 — Test coverage check

For each changed source file (`.py`, `.ts`, `.js`, `.cs`, `.java`, `.go`, `.al`):
- Does a corresponding test file exist?
- Were tests added alongside the change?

## Step 6 — Documentation check

- Changed public APIs documented (docstrings / XML docs)?
- Breaking changes noted?
- README updated if user-visible behaviour changed?

## Step 7 — Checklist Summary

Report pass/fail for each check:

| Check | Status |
|-------|--------|
| No secrets/credentials | ✅/❌ |
| No debug artifacts | ✅/❌ |
| Tests present | ✅/❌ |
| Documentation updated | ✅/❌ |
| Imports/references valid | ✅/❌ |

If any ❌: list the specific issues and suggest fixes before committing.

If all ✅: report "Ready to commit" and suggest a conventional commit message based on
the staged changes (feat/fix/docs/refactor/test).
