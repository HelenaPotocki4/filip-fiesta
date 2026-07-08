---
globs:
  - "docs/specs/pending/**"
  - "docs/specs/archive/**"
---

# Specification Creation Rules

## Chunked Creation (CRITICAL)
ALWAYS break large specifications into smaller chunks:
- Small spec (≤300 lines): Create in 1-2 chunks
- Medium spec (301-800 lines): Create in 3-5 chunks  
- Large spec (>800 lines): Create in 5-10+ chunks
- Target per chunk: ~200-300 lines maximum

## Creation Pattern
1. Create file with header + overview (first chunk)
2. Use edit() to append subsequent sections
3. Verify after each chunk
4. Announce plan: "Creating in X chunks: [list sections]"

## Filename Requirements
- Format: `FEATURE_NAME_SPEC.md` or `UPDATE_NAME_SPEC.md` or `BUG_NAME_FIX.md`
- Allowed characters: Uppercase letters (A-Z), digits (0-9), underscores (_), and `.md` extension
- Examples: ✅ `FEATURE_USER_AUTHENTICATION_SPEC.md`, ❌ `feature-name-spec.md`

## Before Creating Specs
- Check `docs/specs/pending/INDEX.md` for existing specs
- Avoid creating duplicates
- If working on planned feature, update its status in INDEX.md

## Spec Lifecycle
1. Create in `docs/specs/pending/`
2. Update INDEX.md with new entry
3. After implementation: move to `docs/specs/archive/` with `_IMPLEMENTED_YYYY-MM-DD`
