# AI Init/Update Instructions Refactor — Implementation Specification

**Version**: 1.0  
**Date**: 2026-05-17  
**Status**: In Progress (PR #178)  
**Priority**: Medium  
**Estimated Effort**: 4 hours  
**Branch**: `copilot/refactor-ai-initialization-update-instructions`

---

## Key Features Summary

### Core Functionality
1. Version tagging system for AI_INIT.md and AI_UPDATE.md with semantic versioning
2. Destructive cleanup safety tokens to prevent accidental file deletion during AI runs
3. Core-vs-optional execution profiles to reduce initialization/update risk

### User Experience
- AI agents now run in non-destructive mode by default
- Destructive operations require explicit user confirmation tokens
- Mature repositories get report-only parity checks instead of automatic changes

### Technical Changes Required
- `.github/AI_INIT.md` — version tags, changelog, execution profiles, safety tokens, guardrail hardening
- `.github/AI_UPDATE.md` — same plus mature-repository divergence guard
- `.github/workflows/validate-template-config.yml` — SED verification scoped to YAML block only
- `README.md` — routing section and AI_UPDATE.md link
- `.github/QUICK_START.md` — routing note and pytest troubleshooting
- `SESSION_LOG.md` — session entries for implementation work

---

## Overview

PR #178 refactors the AI initialization and update instruction files to add safety guardrails,
version tracking, and structured execution profiles. This prevents AI agents from making
destructive changes without explicit user approval, and ensures version drift between
AI_INIT.md and AI_UPDATE.md is detectable.

---

## Current State

### What Was Done (PR #178)
- ✅ Version tagging (`AI_INIT_v2.1.0`, `AI_UPDATE_v2.1.0`) with changelog tables
- ✅ Safety tokens: `I_APPROVE_DESTRUCTIVE_TEMPLATE_CLEANUP` (init), `APPLY_STEP5_TEMPLATE_PARITY` (update)
- ✅ Execution profiles: core (always) vs optional (token-gated)
- ✅ Guardrail hardening: failure recovery flow, decision tables
- ✅ One-screen executive summaries and example run transcripts
- ✅ CI workflow: SED verification scoped to YAML config block only
- ✅ README/QUICK_START: routing notes, AI_UPDATE.md links, pytest troubleshooting

### Polish Applied (Post-Review)
- ✅ Simplified regex: `[*][*]` → `\*\*`, removed verbose explanation
- ✅ Fixed changelog dates: `2026-02-xx` → `2026-02`
- ✅ Deduplicated Version Verification: AI_UPDATE.md cross-references AI_INIT.md

### Known Issues / Remaining Work
- ⚠️ `compress_session_log.py` only matches `## Session:` format — misses newer `## Session YYYY-MM-DD` format (16 of 32 sessions invisible). Script needs update before compression is safe.
- ⚠️ SESSION_LOG.md at 4241 lines (4x over 1000-line threshold) — blocked on script fix above.

---

## Discovered Bug: Session Log Compression Script

**File**: `.github/scripts/compress_session_log.py`  
**Line**: 237, 264  
**Issue**: Regex only matches `## Session:` (with colon). Newer sessions use `## Session YYYY-MM-DD HH:MM UTC` (no colon).  
**Impact**: Script detects 16 of 32 sessions. Compression would lose undetected sessions.  
**Fix**: Update `line.startswith('## Session:')` to also match `line.startswith('## Session ')` or use a regex like `^## Session[: ]`.  
**Priority**: Medium — blocks SESSION_LOG.md compression.

---

## Validation Results

- ✅ `python .github/scripts/validate-knowledge-references.py` — passes
- ✅ `python .github/scripts/validate-template-config.py` — warnings only (unused `{{DATE}}`, `{{ENTITY_NAME}}`, `{{YEAR}}`)
- ⚠️ `python -m pytest` — unavailable (no test dependencies in template repo)
- ✅ YAML syntax valid for `validate-template-config.yml`
- ✅ All 6 changed files structurally clean (no formatting issues)

---

## Files Modified

| File | Change Type | Lines Changed |
|------|-------------|---------------|
| `.github/AI_INIT.md` | Major update | +118 lines (version tags, safety, profiles) |
| `.github/AI_UPDATE.md` | Major update | +127 lines (version tags, safety, profiles) |
| `.github/workflows/validate-template-config.yml` | Bug fix | Scoped SED verification to YAML block |
| `README.md` | Documentation | +10 lines (routing, AI_UPDATE link) |
| `.github/QUICK_START.md` | Documentation | +28 lines (routing, pytest troubleshooting) |
| `SESSION_LOG.md` | Session entries | +157 lines (4 implementation sessions) |
