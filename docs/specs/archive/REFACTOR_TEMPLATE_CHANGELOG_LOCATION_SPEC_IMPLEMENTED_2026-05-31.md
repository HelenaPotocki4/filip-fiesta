# REFACTOR: Move TEMPLATE_CHANGELOG.md to Repository Root

**Status**: IMPLEMENTED 2026-05-31
**PR**: refactor/template-changelog-location → main

## Objective

Move `.github/TEMPLATE_CHANGELOG.md` to `TEMPLATE_CHANGELOG.md` (repository root). The changelog covers the entire template — not just the GitHub-side — so its current location under `.github/` is misleading. The init instructions already expect it at the root (Step 5k: `rm -f TEMPLATE_CHANGELOG.md`), making this a correction of a pre-existing inconsistency.

## Scope

### Files to Move
- `.github/TEMPLATE_CHANGELOG.md` → `TEMPLATE_CHANGELOG.md`

### References to Update (~15 files)

| File | Current reference | Fix |
|------|------------------|-----|
| `.github/AI_INIT.md` | `.github/TEMPLATE_CHANGELOG.md` | `TEMPLATE_CHANGELOG.md` |
| `.github/AI_UPDATE.md` | `.github/TEMPLATE_CHANGELOG.md` | `TEMPLATE_CHANGELOG.md` |
| `.github/copilot-instructions.md` | `.github/TEMPLATE_CHANGELOG.md` | `TEMPLATE_CHANGELOG.md` |
| `.github/HOW_TO_USE.md` | `.github/TEMPLATE_CHANGELOG.md` | `TEMPLATE_CHANGELOG.md` |
| `.github/prompts/session-shutdown.prompt.md` | `.github/TEMPLATE_CHANGELOG.md` | `TEMPLATE_CHANGELOG.md` |
| `.github/TEMPLATE_FEATURES.md` | `.github/TEMPLATE_CHANGELOG.md` | `TEMPLATE_CHANGELOG.md` |
| `.github/workflows/validate-instructions-date.yml` | `.github/TEMPLATE_CHANGELOG.md` | `TEMPLATE_CHANGELOG.md` |
| `.claude/AI_INIT.md` | `.github/TEMPLATE_CHANGELOG.md` | `TEMPLATE_CHANGELOG.md` |
| `.claude/AI_UPDATE.md` | `.github/TEMPLATE_CHANGELOG.md` | `TEMPLATE_CHANGELOG.md` |
| `.claude/skills/shutdown/SKILL.md` | `TEMPLATE_CHANGELOG.md` | already correct (no path prefix) — verify |
| `README.md` | `.github/TEMPLATE_CHANGELOG.md` | `TEMPLATE_CHANGELOG.md` |
| `SESSION_LOG.md` | `.github/TEMPLATE_CHANGELOG.md` | `TEMPLATE_CHANGELOG.md` |
| `docs/specs/pending/INDEX.md` | `.github/TEMPLATE_CHANGELOG.md` | `TEMPLATE_CHANGELOG.md` |
| `docs/articles/TEMPLATE_AI_INIT_UPDATE_V1_2_0_PATCH.md` | historical reference — update or leave |
| `distribution/al-template/` files | `.github/TEMPLATE_CHANGELOG.md` | `TEMPLATE_CHANGELOG.md` |

### Files That Reference Deletion at Root (already correct after move)
- `.github/AI_INIT.md` Step 5k: `rm -f TEMPLATE_CHANGELOG.md` — currently a no-op since file is in `.github/`; will work correctly after move

## Implementation Notes

**Additional files found during implementation (not in original spec)**:
- `.github/scripts/check-instructions-date.py` line 30 — `CHANGELOG_PATH` computed via `parent.parent` of `.github/scripts/`, resolving to `.github/`. Fixed to `parent.parent.parent` (repo root). Critical find: would have broken `validate-instructions-date.yml` on every run.
- `.github/AI_UPDATE.md` body instructions (not just version note) — multiple references to `.github/TEMPLATE_CHANGELOG.md` in guardrail table, required reads table, and step 1.5 content.
- `.github/.distribution-build/exclusions.txt` — updated explicit entry to `TEMPLATE_CHANGELOG.md` (root).

**Files correctly skipped**:
- `SESSION_LOG.md` — historical entries; do not rewrite history
- `docs/specs/archive/` — archived historical references
- `.github/HOW_TO_USE.md` — already used bare `TEMPLATE_CHANGELOG.md`
- `.claude/skills/shutdown/SKILL.md` — already used bare `TEMPLATE_CHANGELOG.md`
- `distribution/al-template/` files — already used bare paths

## Verification

```bash
# Confirm old location is gone
[ ! -f .github/TEMPLATE_CHANGELOG.md ] && echo "✅ old path gone"

# Confirm new location exists
[ -f TEMPLATE_CHANGELOG.md ] && echo "✅ new path present"

# Confirm no stale references remain
grep -r "\.github/TEMPLATE_CHANGELOG" --include="*.md" --include="*.yml" .
# Expected: no output (SESSION_LOG and archived specs excepted)

# Validate knowledge references
python .github/scripts/validate-knowledge-references.py
```

## Notes

- `TEMPLATE_CHANGELOG.md` is deleted during project initialization (Step 5k) — moving it to root makes that step actually work
- The `distribution/al-template/` copies may also need updating if they reference the old path
- Keep the `.gitignore` unchanged — TEMPLATE_CHANGELOG.md at root is not ignored and should not be
