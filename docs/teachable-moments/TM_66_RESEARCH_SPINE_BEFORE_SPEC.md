# TM #66: Research the Spine Before Writing the Spec

**Category**: Teachable Moment\
**Date Added**: 2026-06-07\
**Status**: Active\
**Tags**: Spec Writing, Planning, Knowledge MCP, Topic Cards, System Architecture, Multi-System Impact, Design Review

______________________________________________________________________

## The Situation

In a design session about Knowledge MCP topic cards, a request seemed straightforward: "Add `filter_types` to language cards to let them return only knowledge articles."

The change looked simple. A new column on the `topic_cards` table, a filter in the search route, maybe a UI toggle. Spec estimated at ~200 lines.

Actual research discovered the field being changed — `doc_type` — was a **classification spine** connecting 7 subsystems. Every consumer of `doc_type` had to be inventoried and analyzed before a single line of spec could be written.

The spec ended up 600+ lines, with sections for:
- FTS search filtering changes
- Semantic search filtering changes
- Quality grader impact (Tier B + C checks)
- Folder auto-organization logic
- Ollama classification prompt format
- Database seed and migration functions
- UI fallback constants and card filter toggles

Missing **any** of these subsystems during planning produces **silent failures** — the feature appears to work but produces wrong results. Example: language cards return zero results because existing articles still have `doc_type="knowledge"` (the old constant).

______________________________________________________________________

## The Lesson

When a data field drives behavior across multiple subsystems, **any change to its taxonomy requires researching ALL consumers before planning the spec.**

This is not a testing problem. This is a **planning problem**. It manifests as:
- Specs that look complete but miss critical subsystems
- Features that pass initial tests but fail in production
- Silent data loss (cards filtered by wrong criteria)
- Schema migrations that work on new databases but corrupt existing data

The fix is to enumerate **all consumers** before writing the spec, not after.

______________________________________________________________________

## How to Apply This

### 1. Identify the Spine Field

A field is a "spine" if it appears in:
- WHERE clauses and filters
- switch/elif/if chains that route behavior
- Mapping dictionaries (e.g., `DOCTYPE_TO_FOLDER`)
- Ollama prompt strings
- Seed/migration functions
- UI pickers, dropdowns, and fallback constants

Signs: The field's values matter for logic, not just display.

### 2. Enumerate All Consumers

For the `doc_type` spine in Knowledge MCP, consumers were:

| Subsystem | File | Impact |
|-----------|------|--------|
| **FTS Search Filtering** | `server.py` → `_fts_search()` | WHERE clause filters by `doc_type` |
| **Semantic Search Filtering** | `server.py` → `_semantic_search()` | Filters chunk embeddings before RRF fusion |
| **Quality Grader Tier B** | `format_checker.py` | `_check_template()` validates using `doc_type` prefix rules |
| **Quality Grader Tier C** | `format_checker.py` | `_PREFIX_TO_DOCTYPE` mapping for filename prefix classification |
| **Folder Auto-Organization** | `folders.py` | `DOCTYPE_TO_FOLDER` maps values to storage locations |
| **Folder Validation** | `folders.py` | `VALID_FOLDERS` must align with `doc_type` values |
| **Ollama Classify Prompt** | `server.py` → `/organize/classify` | Prompt lists valid `doc_type` values |
| **DB Seed Function** | `server.py` | Seeds initial articles with hardcoded `doc_type` |
| **Migration Function** | `server.py` | `_migrate_card_filters()` updates legacy cards |
| **Card Defaults** | `server.py` | Topic cards default to `filter_types=None` |
| **Card UI** | `ui.html` | Fallback list + filter toggle generation |

### 3. For Each Consumer, Assess Impact

Ask:
- Does this subsystem **query** the field? (search filters, WHERE clauses)
- Does this subsystem **classify/generate** the field? (Ollama, seed functions)
- Does this subsystem **validate** against the field? (quality grader rules)
- Does this subsystem **organize** by the field? (folder mapping)
- Does this subsystem **display** choices for the field? (UI dropdowns, fallbacks)

Example: Ollama's classify endpoint says "valid doc types are: knowledge, guide, pattern, troubleshoot". If you add "python" as a new value, Ollama's prompt must be updated first, or classification produces wrong results.

### 4. Only After Full Enumeration: Write the Spec

The spec must document:
- The taxonomy change (what values are added/removed/renamed)
- For each consumer: what changes, if any
- For each change: the risk of missing it (what breaks silently)
- Migration strategy for existing data
- UI/seed/migration updates required

______________________________________________________________________

## Real Example: Knowledge MCP `doc_type`

Adding `"python"` as a new `doc_type` value requires:

1. **FTS Search**: Add to WHERE clause in `_fts_search()` filter
2. **Semantic Search**: Add to chunk table filter in `_semantic_search()`
3. **Quality Grader**: Add prefix rule (`PYTHON_`) and template validation
4. **Ollama**: Add to classify prompt; add to seed function
5. **Folder Logic**: Add entry to `DOCTYPE_TO_FOLDER` and `VALID_FOLDERS`
6. **Migrations**: Update any card seed that hardcodes old values
7. **UI**: Add to fallback constants; toggle generation logic checks this set
8. **Database**: Backfill or explicitly handle existing `doc_type="knowledge"` rows

If you skip #3 (Ollama), new documents never get classified. If you skip #5 (folder logic), documents organize to the wrong folder. If you skip #7 (UI), the filter toggle doesn't show up or shows stale options. All three manifest as silent failures.

______________________________________________________________________

## Related Patterns & Articles

- `SPINE_CONCEPT_PROPAGATION_PATTERN.md` — the agnostic version of this lesson
- `docs/articles/KNOWLEDGE_MCP_ARCHITECTURE_OVERVIEW.md` — how `doc_type` flows through the system
- `.claude/rules/specification.md` — spec creation rules; pair with spine enumeration
- `.claude/rules/plan_quality_gate.md` — this lesson applies at grade C → B gating
- `.claude/rules/discussion_first.md` — the operational rule derived from this TM

______________________________________________________________________

## Version History

| Date       | Version | Changes | Author |
|-----------|---------|---------|--------|
| 2026-06-07 | 1.0 | Initial creation — lesson learned from topic card design session | Claude Sonnet 4.6 |
