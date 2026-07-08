# Planned Updates Index

Last Updated: July 6, 2026 (v2.49.52)


## 🔴 High Priority

| Spec File | Feature | Status | Estimated | Assigned |
|-----------|---------|--------|-----------|----------|
| _(none)_ | | | | |

## 🟡 Medium Priority

| Spec File | Feature | Status | Estimated | Assigned |
|-----------|---------|--------|-----------|----------|
| _(none)_ | | | | |

## 🟢 Low Priority / Future

| Spec File | Feature | Status | Estimated | Assigned |
|-----------|---------|--------|-----------|----------|
| (Language variant files — Java, TypeScript, Go) | Add language-specific template variants for non-Python/non-C# languages | No spec yet | ~8h per language | - |

---

## Recently Completed (Archived)

| Spec File | Feature | Completed | Archive Location |
|-----------|---------|-----------|------------------|
| FIX_HOOK_CONTRACT_BUGS_AND_TM_RENUMBERING_SPEC.md | Rejected a duplicate TM, resolved a TM #106/#107 numbering collision across new articles, and fixed 3 live bugs the new articles exposed in this repo's own hooks: bare-path Copilot hook command fields (fail-open no-op), deny-via-`exit 1` instead of `exit 0`+stdout JSON, and Claude Code hook docs missing `${CLAUDE_PROJECT_DIR}` (incl. correcting a false claim in `DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md`). | July 6, 2026 | docs/specs/archive/FIX_HOOK_CONTRACT_BUGS_AND_TM_RENUMBERING_SPEC_IMPLEMENTED_2026-07-06.md |
| GIT_STATE_INJECTION_HOOK_SPEC.md | Git-state injection hook (v2.49.37) — opt-in, fail-open `UserPromptSubmit` hook (`.claude/hooks/inject-git-state.ps1`) injecting a live branch/dirty/ahead-behind banner via one `--porcelain=v2 --branch` call with a hard ~2s subprocess timeout; silent when clean; counters `branch_before_edit.md` (the repo's most-violated rule). Sibling to the tool-map hook. Merged PR #387. | July 5, 2026 | docs/specs/archive/GIT_STATE_INJECTION_HOOK_SPEC_IMPLEMENTED_2026-07-05.md |
| TOOL_ROUTING_MAP_CORE_SPEC.md | Tool-routing map — Stage Core: `/sync-tool-map` enumeration/distill skill + fail-open `UserPromptSubmit` injection hook (`.claude/hooks/inject-tool-map.ps1`) + curated example map + opt-in setup doc + Copilot mirror. Stage A (topic-card re-authoring) shipped in PR #385; Stage Optional (server storage + Ollama dynamic slicing) remains documented-only, not built. | July 5, 2026 | docs/specs/archive/TOOL_ROUTING_MAP_CORE_SPEC_IMPLEMENTED_2026-07-05.md |
| KNOWLEDGE_MCP_V320_ANALYTICS_SPEC.md | Knowledge MCP v3.2.0 — Analytics overhaul: per-tool tracking, coverage gaps, dead zone, date range filter, collapsible sections, CSV export, Suggest Tags, /note skill, .mcp.json guard | June 27, 2026 | docs/specs/archive/KNOWLEDGE_MCP_V320_ANALYTICS_SPEC_IMPLEMENTED_2026-06-27.md |
| KNOWLEDGE_MCP_V310_NEW_TOOLS_SPEC.md | Knowledge MCP v3.1.0 — 3 new MCP tools (`get_related_articles`, `add_note`, `get_recent_articles`) + per-document dedup + contextual chunk expansion | June 27, 2026 | docs/specs/archive/KNOWLEDGE_MCP_V310_NEW_TOOLS_SPEC_IMPLEMENTED_2026-06-27.md |
| FEATURE_ARTICLE_AUDITOR_WRITER_AGENTS_SPEC.md | Two new agents (`article-auditor`, `article-writer`) + `empty_section` false-positive fix in `format_checker.py` | June 15, 2026 | docs/specs/archive/FEATURE_ARTICLE_AUDITOR_WRITER_AGENTS_SPEC_IMPLEMENTED_2026-06-15.md |
| REFACTOR_KB_ARTICLES_TO_ARTICLES_DIR_SPEC.md | Move ~155 KB article files from `docs/knowledge/knowledge/` flat layout into `docs/articles/` subdirs (`al/`, `agents/`, `csharp/`, `maui/`, `tools/`, root); merge 3 conflicting MCP server files; delete 7 stale duplicates; audit and clean ~94 dangling INDEX rows | June 14, 2026 | docs/specs/archive/REFACTOR_KB_ARTICLES_TO_ARTICLES_DIR_SPEC_IMPLEMENTED_2026-06-14.md |
| FEATURE_DOCTYPE_IN_DOCUMENT_SPEC.md | Knowledge MCP v2.3.0 — explicit **Doc Type** field, label mapping, migration, format checker ERROR, `/api/classify-preview` endpoint, UI Ollama pre-population | June 14, 2026 | docs/specs/archive/FEATURE_DOCTYPE_IN_DOCUMENT_SPEC_IMPLEMENTED_2026-06-14.md |
| KNOWLEDGE_MCP_TOPIC_CARD_CONSOLIDATION_SPEC.md | Knowledge MCP v2.2.0 — Language-aware doc_types (python/al/csharp/maui/dev_tool); filter_tags OR logic in `_make_card_tool`; `GET /doc-types` endpoint; dynamic UI pickers; Ollama co-classification; language card defaults updated | June 7, 2026 | docs/specs/archive/KNOWLEDGE_MCP_TOPIC_CARD_CONSOLIDATION_SPEC_IMPLEMENTED_2026-06-07.md |
| KNOWLEDGE_MCP_SEARCH_QUALITY_SPEC.md | Search quality phase 2 — doc dedup guard (sha256 UNIQUE + index_skipped table), doc-level FTS5 boost (docs_fts title/tag), corpus stopwords, Skipped Files UI, scan-path browser, dev_tools path fix | June 7, 2026 | docs/specs/archive/KNOWLEDGE_MCP_SEARCH_QUALITY_SPEC_IMPLEMENTED_2026-06-07.md |
| KNOWLEDGE_MCP_CONTENT_MANAGEMENT_SPEC.md | Knowledge MCP v2.0.0 — Duplicate/Similar Article Detection + Auto-Organization (Virtual Folders) + Physical Move-to-Folders; doc_embeddings vec0 table; folder tree UI; 13 API endpoints | June 5, 2026 | docs/specs/archive/KNOWLEDGE_MCP_CONTENT_MANAGEMENT_SPEC_IMPLEMENTED_2026-06-05.md |
| FEATURE_CENTRALIZED_AI_STACK_SPEC.md | Centralized AI Stack — Ollama as Windows Service (`OllamaService` via NSSM), `C:\OllamaCentralModels` shared model storage, `DependOnService` ordering, `NO_MATCH_FOUND` stop-signals in `search_knowledge` + `_make_card_tool`, `deploy_ollama_service.ps1` one-shot script | June 5, 2026 | docs/specs/archive/FEATURE_CENTRALIZED_AI_STACK_SPEC_IMPLEMENTED_2026-06-05.md |
| KNOWLEDGE_MCP_V180_SPEC.md | knowledge-mcp-server v1.8.0 — Editor & Quality of Life: save diff approval, progress bars, batch result summaries, article history, line numbers, quality tab redesign, Smart Reformat, Smart Reformat All; + bug fixes (ghost article, Ollama toggle labels, smart reformat apply) | June 5, 2026 | docs/specs/archive/KNOWLEDGE_MCP_V180_SPEC_IMPLEMENTED_2026-06-05.md |
| KNOWLEDGE_MCP_ARTICLE_FORMAT_CHECKER_SPEC.md | knowledge-mcp-server v1.7.0 — Article Quality Grader; 0–100 score per article; configurable threshold; 3-tier checks (structural/metadata/template); format_issues table; 9 API endpoints; Quality UI tab; Ollama on-demand suggestions; safe file apply | June 3, 2026 | docs/specs/archive/KNOWLEDGE_MCP_ARTICLE_FORMAT_CHECKER_SPEC_IMPLEMENTED_2026-06-03.md |
| KNOWLEDGE_MCP_BACKGROUND_EMBEDDING_SPEC.md | knowledge-mcp-server v1.6.0 — background embedding queue; non-blocking uploads; FTS immediate + vector progressive; embed_queue table; GET /embed-status; UI progress bar; crash recovery | June 3, 2026 | docs/specs/archive/KNOWLEDGE_MCP_BACKGROUND_EMBEDDING_SPEC_IMPLEMENTED_2026-06-03.md |
| FEATURE_ANALYTICS_PAGINATION_SPEC.md | Analytics tables pagination — 15 rows/page, full-dataset sort+filter before slice, server LIMIT 50→500 | June 3, 2026 | docs/specs/archive/FEATURE_ANALYTICS_PAGINATION_SPEC_IMPLEMENTED_2026-06-03.md |
| FEATURE_COMBINED_DOCS_TAB_SPEC.md | Merge Readme + Manual nav tabs into single Docs tab with README/Manual section pills, localStorage persistence, migration | June 3, 2026 | docs/specs/archive/FEATURE_COMBINED_DOCS_TAB_SPEC_IMPLEMENTED_2026-06-03.md |
| KNOWLEDGE_MCP_V140_SPEC.md | Knowledge MCP Server v1.4.0 — configurable branding, About modal, Admin tab password gate, Upload Article page (MD/PDF/DOCX) | June 4, 2026 | docs/specs/archive/KNOWLEDGE_MCP_V140_SPEC_IMPLEMENTED_2026-06-04.md |
| FEATURE_OLLAMA_QUERY_EXPANSION_SPEC.md | Ollama-powered FTS5 query expansion (v1.3.0) — 2 alternative phrasings per query, inner-RRF merge of 3 result sets, configurable timeout, streaming search, MCP smart early return | June 2, 2026 | docs/specs/archive/FEATURE_OLLAMA_QUERY_EXPANSION_SPEC_IMPLEMENTED_2026-06-02.md |
| FEATURE_MAUI_KB_FOUNDATION_SPEC.md | .NET MAUI KB Foundation — 10 new articles, new maui/ section (222 → 232 total) | May 31, 2026 | docs/specs/archive/FEATURE_MAUI_KB_FOUNDATION_SPEC_IMPLEMENTED_2026-05-31.md |
| FEATURE_CSHARP_KB_TIER2_EXPANSION_SPEC.md | C# KB Tier-2 — 10 new articles + 5 updates (212 → 222 total) | May 31, 2026 | docs/specs/archive/FEATURE_CSHARP_KB_TIER2_EXPANSION_SPEC_IMPLEMENTED_2026-05-31.md |
| FEATURE_PYTHON_3_12_TO_3_16_KB_UPDATE_SPEC.md | Python 3.12–3.16 KB update — 6 new articles + 4 existing updates (206 → 212 total) | May 31, 2026 | docs/specs/archive/FEATURE_PYTHON_3_12_TO_3_16_KB_UPDATE_SPEC_IMPLEMENTED_2026-05-31.md |
| FEATURE_PYTHON_QT_GUI_ARTICLE_SPEC.md | Add PyQt6 vs PySide6 library selection & API differences KB article — 205 → 206 total | May 31, 2026 | docs/specs/archive/FEATURE_PYTHON_QT_GUI_ARTICLE_SPEC_IMPLEMENTED_2026-05-31.md |
| FEATURE_CSHARP_KB_FOUNDATION_SPEC.md | Add 10 foundational C# language-reference articles — 195 → 205 total | May 31, 2026 | docs/specs/archive/FEATURE_CSHARP_KB_FOUNDATION_SPEC_IMPLEMENTED_2026-05-31.md |
| FEATURE_AL_ADVANCED_KB_EXPANSION_SPEC.md | Add 10 foundational AL language-reference articles — 185 → 195 total | May 31, 2026 | docs/specs/archive/FEATURE_AL_ADVANCED_KB_EXPANSION_SPEC_IMPLEMENTED_2026-05-31.md |
| FEATURE_PYTHON_ADVANCED_KB_SPEC.md | Add 6 advanced Python KB articles (async, decorators, pytest, context managers, functional, performance) — 179 → 185 total | May 31, 2026 | docs/specs/archive/FEATURE_PYTHON_ADVANCED_KB_SPEC_IMPLEMENTED_2026-05-31.md |
| FEATURE_PYTHON_KNOWLEDGE_BASE_EXPANSION_SPEC.md | Add 11 foundational Python language reference articles to the knowledge base | May 31, 2026 | docs/specs/archive/FEATURE_PYTHON_KNOWLEDGE_BASE_EXPANSION_SPEC_IMPLEMENTED_2026-05-31.md |
| REFACTOR_TEMPLATE_CHANGELOG_LOCATION_SPEC.md | Move `TEMPLATE_CHANGELOG.md` from `.github/` to repo root; updated ~12 file references + fixed `check-instructions-date.py` path bug | May 31, 2026 | docs/specs/archive/REFACTOR_TEMPLATE_CHANGELOG_LOCATION_SPEC_IMPLEMENTED_2026-05-31.md |
| ARCH_REVIEW_AGNOSTIC_TEMPLATE_IMPROVEMENT_PLAN.md | Template architecture review — P0/P1 completed; P2/P3 KB-tagging and relevance-scoring items superseded by Knowledge MCP; remainder deprioritised | May 30, 2026 | docs/specs/archive/ARCH_REVIEW_AGNOSTIC_TEMPLATE_IMPROVEMENT_PLAN_ARCHIVED_2026-05-30.md |
| FEATURE_BC_VENDOR_PAYMENT_SCHEDULE_SPEC.md | BC AL vendor payment schedule — synthetic demo spec to exercise AL KB patterns; no real implementation target | May 30, 2026 | docs/specs/archive/FEATURE_BC_VENDOR_PAYMENT_SCHEDULE_SPEC_ARCHIVED_2026-05-30.md |
| FEATURE_MARKDOWN_MCP_SERVER_SPEC.md | Local hybrid-search knowledge MCP server — FastMCP + SQLite FTS5 + sqlite-vec + sentence-transformers, RRF fusion, 5 tools, config-driven paths, watchdog live re-index | May 29, 2026 | docs/specs/archive/FEATURE_MARKDOWN_MCP_SERVER_SPEC_IMPLEMENTED_2026-05-29.md |
| FEATURE_AL_KNOWLEDGE_BASE_EXPANSION_SPEC.md | AL knowledge base expansion — 18 new articles (139 → 157 total, 40 → 58 AL articles) across language architecture, performance, observability, and integration | May 29, 2026 | docs/specs/archive/FEATURE_AL_KNOWLEDGE_BASE_EXPANSION_SPEC_IMPLEMENTED_2026-05-29.md |
| UPDATE_CLAUDE_CODE_CONFIGURATION_ALIGNMENT_SPEC.md | Claude Code config alignment — force-with-lease deny fix, researcher model upgrade, MCP template bug, secrets deny rules, skills cleanup | May 27, 2026 | docs/specs/archive/UPDATE_CLAUDE_CODE_CONFIGURATION_ALIGNMENT_SPEC_IMPLEMENTED_2026-05-27.md |
| UPDATE_AI_INIT_UPDATE_INSTRUCTIONS_REFACTOR_SPEC.md | Refactor AI init/update instructions — version tags, safety tokens, execution profiles, guardrail hardening | May 17, 2026 | docs/specs/archive/UPDATE_AI_INIT_UPDATE_INSTRUCTIONS_REFACTOR_SPEC_IMPLEMENTED_2026-05-17.md |
| FEATURE_MICROSOFT_365_COPILOT_RESEARCHER_SPEC.md | Added Researcher agent support to template agent registry and documentation with clarification-first, citation-backed research workflow guidance | May 19, 2026 | docs/specs/archive/FEATURE_MICROSOFT_365_COPILOT_RESEARCHER_SPEC_IMPLEMENTED_2026-05-19.md |
| UPDATE_KNOWLEDGE_GUARDRAILS_SPEC.md | Apply newly collected guardrail knowledge with emphasis on anti-hallucination rules, validation workflow, and template-script fixes | May 9, 2026 | docs/specs/archive/UPDATE_KNOWLEDGE_GUARDRAILS_SPEC_IMPLEMENTED_2026-05-09.md |
| UPDATE_INITIALIZATION_TEMPLATE_CLEANUP_SPEC.md | Post-initialization cleanup: remove irrelevant language examples from copilot-instructions.md and language-specific build files; integrate into initialization workflow with security env vars | Mar 17, 2026 | docs/specs/archive/UPDATE_INITIALIZATION_TEMPLATE_CLEANUP_SPEC_IMPLEMENTED_2026-03-17.md |
| CURRENT_STATE_ANALYSIS_SPEC.md (Phases 1-3) | Template audit: added workflow agent, fixed docs (QUICK_START, README, TEMPLATE_CHANGELOG, TEMPLATE_FEATURES), archived stale files, compressed 5 agents (4,932→1,979 lines, 60% reduction) | Mar 17, 2026 | docs/specs/archive/CURRENT_STATE_ANALYSIS_SPEC_IMPLEMENTED_2026-03-17.md |
| UPDATE_NEW_KNOWLEDGE_IMPLEMENTATION_SPEC.md (Phase 3) | Agent file compression: spec-writer (1329→463), manual-writer (1088→366), reviewer (887→374), workflow (858→461), developer (770→315) | Mar 17, 2026 | (inline with Phase 1-2 archive) |
| UPDATE_NEW_KNOWLEDGE_IMPLEMENTATION_SPEC.md (Phase 2) | Copilot Instructions Optimization: Added TOC (28 links), quick reference boxes (3), consolidated redundant sections. Improved navigation and usability (+126 lines) | Feb 16, 2026 | docs/specs/archive/UPDATE_NEW_KNOWLEDGE_IMPLEMENTATION_SPEC_PHASE2_IMPLEMENTED_2026-02-16.md |
| UPDATE_NEW_KNOWLEDGE_IMPLEMENTATION_SPEC.md (Phase 1) | Knowledge Base Integration: Added 15 pattern references to copilot-instructions.md and updated INDEX.md (28 → 34 entries, 33/34 referenced, 97% coverage) | Feb 15, 2026 | docs/specs/archive/UPDATE_NEW_KNOWLEDGE_IMPLEMENTATION_SPEC_PHASE1_IMPLEMENTED_2026-02-15.md |
| UPDATE_NEW_KNOWLEDGE_APPLICATION_SPEC.md | Apply new knowledge from docs/articles/ to repository (26 articles) | Feb 12, 2026 | docs/specs/archive/UPDATE_NEW_KNOWLEDGE_APPLICATION_SPEC_IMPLEMENTED_2026-02-12.md |
| UPDATE_COPILOT_INSTRUCTIONS_REORGANIZATION_SPEC.md | Reorganize copilot-instructions.md for conciseness | Feb 10, 2026 | docs/specs/archive/UPDATE_COPILOT_INSTRUCTIONS_REORGANIZATION_SPEC_IMPLEMENTED_2026-02-10.md |
| FEATURE_NEW_COPILOT_KNOWLEDGE_INTEGRATION_SPEC.md | New Copilot Knowledge Integration System | Feb 5, 2026 | docs/specs/archive/FEATURE_NEW_COPILOT_KNOWLEDGE_INTEGRATION_SPEC_IMPLEMENTED_2026-02-05.md |
| UPDATE_COPILOT_INSTRUCTIONS_REUSABLE_PATTERNS_SPEC.md | Integrate universal reusable patterns into copilot instructions | Feb 3, 2026 | docs/specs/archive/UPDATE_COPILOT_INSTRUCTIONS_REUSABLE_PATTERNS_SPEC_IMPLEMENTED_2026-02-03.md |
| UPDATE_COPILOT_INSTRUCTIONS_OPTIMIZATION_SPEC.md | Copilot Instructions Optimization - Modular Knowledge Architecture | Feb 3, 2026 | docs/specs/archive/UPDATE_COPILOT_INSTRUCTIONS_OPTIMIZATION_SPEC_IMPLEMENTED_2026-02-03.md |
| FEATURE_SESSION_LOG_COMPRESSION_SPEC.md | Session Log Compression and Archive System | Jan 24, 2026 | docs/specs/archive/FEATURE_SESSION_LOG_COMPRESSION_SPEC_IMPLEMENTED_2026-01-24.md |

---

## Legend

**Status Values:**
- `Planned` - Specification complete, ready to implement
- `In Progress` - Currently being worked on
- `Testing` - Implementation complete, testing in progress
- `Blocked` - Waiting on dependency or decision
- `On Hold` - Paused, will resume later
- `Review` - Needs review before implementation

**Priority:**
- 🔴 **High** - Critical for current release
- 🟡 **Medium** - Important but not blocking
- 🟢 **Low** - Nice to have, future enhancement

---

## How to Update This Index

When creating a new spec:
```markdown
1. Create spec file in docs/specs/pending/
2. Add entry to appropriate priority section above
3. Set status to "Planned"
4. Update "Last Updated" date at top
```

When starting work:
```markdown
1. Change status to "In Progress"
2. Add your name/session to "Assigned" column
3. Update "Last Updated" date
```

When completing:
```markdown
1. Move spec to docs/specs/archive/ with _IMPLEMENTED_YYYY-MM-DD suffix
2. Add entry to "Recently Completed" section
3. Remove from priority sections
4. Update "Last Updated" date
```

---

**📝 Note**: Keep this index updated as specs are created, started, and completed!
