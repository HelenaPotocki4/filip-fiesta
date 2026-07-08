# Knowledge MCP Server v3.1.0 — New MCP Tools & Search Improvements

- **Date**: 2026-06-27
- **Author**: Filip Morić
- **Status**: Draft (partial — see notes below)
- **Branch**: `feature/knowledge-mcp-v310-new-tools`
- **Reviewed**: 2026-06-27 — items 2 and 5 (search dedup) already landed in v3.0.0

---

## Overview

### Problem

The Knowledge MCP server (v3.0.0) exposes 6 built-in tools, all of which are **read-only lookups**.
Agents can search and retrieve knowledge but cannot:
- Discover what articles are *related* to one they just read (similarity data exists in the DB but is not exposed as a tool)
- *Write* new knowledge captured during a session back into the KB without opening the dashboard
- Ask "what's new in the KB?" without running a search

~~Additionally, `search_knowledge` returns up to 10 *chunk-level* results — multiple chunks from the
same document each occupy a result row, reducing diversity. A query about "AL error handling" can
return 3 rows from the same article, leaving only 7 slots for distinct documents.~~
**✅ Already implemented in v3.0.0** — per-document dedup landed (top_k=50 over-fetch, dedup by filepath, slice to limit). See `server.py` lines 5107–5118.

### Goal

1. Add 3 new built-in MCP tools: `get_related_articles`, `add_note`, `get_recent_articles`
2. ~~Fix `search_knowledge` result diversity by collapsing chunk-level hits to one row per document~~ **✅ Done in v3.0.0**
3. Expand the top result with adjacent chunks for better single-call context

### Non-Goals

- Cross-encoder re-ranking (separate future spec)
- Changing the embedding model or retrieval pipeline
- Dashboard UI changes beyond the Built-in Tools toggle section
- `add_note` does NOT write a `.md` file to disk — it indexes content in the DB only (same as upload-via-UI)

---

## Label Mapping

`doc_type` parameter for `add_note` is validated against `_LABEL_TO_DOCTYPE` from `indexer.py`:

| Label (agent passes this) | Internal DB key |
|---------------------------|-----------------|
| `AL Language`             | `al`            |
| `C# / .NET`               | `csharp`        |
| `MAUI`                    | `maui`          |
| `Python`                  | `python`        |
| `Dev Tools & MCP`         | `dev_tool`      |
| `Teachable Moment`        | `teachable_moment` |
| `Instruction`             | `instruction`   |
| `Pattern`                 | `pattern`       |
| `Knowledge`               | `knowledge`     |
| `Guide`                   | `guide`         |

---

## Requirements

### Functional

1. `get_related_articles(filepath_or_title)` returns up to 5 articles related to the given doc, with title, filepath, similarity score (0–1), and tags, sourced from `doc_similarities`
2. `get_related_articles` falls back to FTS + semantic search (direct function calls, not the MCP wrapper) when no similarity pairs exist for the target document
3. `add_note(title, content, doc_type, tags)` indexes the provided content into the KB and returns chunk count and quality grade
4. `add_note` validates `doc_type` against `_LABEL_TO_DOCTYPE`; rejects unknown values with a clear error listing valid options
5. `add_note` generates a filename from the title; appends `_<unix_timestamp>` before `.md` if a document with that filepath already exists in `documents`
6. `get_recent_articles(limit)` returns a markdown table of the N most recently indexed documents, ordered by `created_at DESC`; limit capped at 50
7. ~~`search_knowledge` collapses multiple chunk hits from the same document to one row (best-scoring chunk kept); result table shows up to 10 distinct documents~~ **✅ Already implemented in v3.0.0** (top_k=50 over-fetch + filepath dedup)
8. The top-ranked result in `search_knowledge` includes adjacent chunks (ordinal±1 from the same document) as a "Context" section appended to the response

### Non-Functional

9. All 3 new tools follow the existing `asyncio.to_thread(_sync)` pattern for DB work (no blocking in async body)
10. All 3 new tools appear in `_BUILTIN_TOOL_DEFAULTS` and are individually toggleable via the Settings Built-in Tools UI
11. Tool docstrings follow `MCP_TOOL_DESCRIPTION_ROUTING_QUALITY_PATTERN.md` — include both what to use it for and what NOT to use it for

---

## Technical Design

### 1. `get_related_articles` tool

**Registration** (in `main()` alongside other built-in tools):
```python
_BUILTIN_TOOL_DEFAULTS["get_related_articles"] = (
    "Find articles related to a given document by semantic similarity. "
    "Pass a filepath (e.g. 'docs/articles/...) or a partial document title. "
    "Returns up to 5 related articles with similarity scores. "
    "Not for: general keyword searches — use search_knowledge for those."
)
```

**Implementation** (`server.py`, new async function):
```python
async def get_related_articles(filepath_or_title: str) -> str:
    """Find articles related to a given document by semantic similarity.

    Args:
        filepath_or_title: Filepath (e.g. 'docs/articles/PATTERN_FOO.md')
                           or partial document title keyword
    """
    if not _index_ready:
        return _NOT_READY_MSG
    _log_tool("get_related_articles", {"input": filepath_or_title})
    def _sync():
        with _conn(load_vec=True) as conn:
            # Step 1: Resolve to a doc_id
            row = conn.execute(
                "SELECT id, title, filepath FROM documents WHERE filepath = ?",
                (filepath_or_title,)
            ).fetchone()
            if not row:
                _safe = filepath_or_title.lower().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
                row = conn.execute(
                    "SELECT id, title, filepath FROM documents WHERE LOWER(title) LIKE ? ESCAPE '\\' LIMIT 1",
                    (f"%{_safe}%",)
                ).fetchone()
            if not row:
                return f"No document found matching '{filepath_or_title}'. Use search_knowledge() to find documents."

            doc_id, doc_title, doc_fp = row["id"], row["title"], row["filepath"]

            # Step 2: Query doc_similarities (canonical ordering: min_id, max_id)
            sim_rows = conn.execute(
                """
                SELECT d.title, d.filepath, d.tags, d.doc_type, s.similarity
                FROM doc_similarities s
                JOIN documents d ON d.id = CASE WHEN s.source_doc_id = ? THEN s.similar_doc_id ELSE s.source_doc_id END
                WHERE s.source_doc_id = ? OR s.similar_doc_id = ?
                ORDER BY s.similarity DESC
                LIMIT 5
                """,
                (doc_id, doc_id, doc_id)
            ).fetchall()

            if sim_rows:
                lines = [
                    f"## Articles related to '{doc_title}'\n",
                    "| # | Title | Similarity | Type | Tags |",
                    "|---|-------|-----------|------|------|",
                ]
                fps = []
                for i, r in enumerate(sim_rows, 1):
                    fps.append(r["filepath"])
                    score = f"{r['similarity']:.2f}"
                    lines.append(f"| {i} | [{r['title']}]({r['filepath']}) | {score} | {r['doc_type']} | {r['tags'] or '—'} |")
                _record_hits(fps, f"related:{doc_fp}", "mcp_get_related")
                return "\n".join(lines)

            # Step 3: Fallback — direct FTS + semantic search (not MCP wrapper)
            safe_q = _sanitize_fts_query(doc_title)
            fts_rows = _fts_search(safe_q, conn, limit=5)
            sem_rows = _semantic_search(doc_title, conn, k=10)
            fused = _rrf_fuse(fts_rows, sem_rows)
            fused = [r for _, r in fused if r["filepath"] != doc_fp][:5]
            if not fused:
                return f"No related articles found for '{doc_title}'. Run similarity scan via the dashboard to populate similarity data."
            lines = [
                f"## Articles related to '{doc_title}' _(similarity index empty — keyword fallback)_\n",
                "| # | Title | Type | Tags |",
                "|---|-------|------|------|",
            ]
            fps = []
            for i, r in enumerate(fused, 1):
                fps.append(r["filepath"])
                lines.append(f"| {i} | [{r['title']}]({r['filepath']}) | {r['doc_type']} | {r.get('tags') or '—'} |")
            _record_hits(fps, f"related_fallback:{doc_fp}", "mcp_get_related")
            return "\n".join(lines)
    try:
        result = await asyncio.to_thread(_sync)
        _log_tool_done("get_related_articles")
        return result
    except Exception as e:
        _log_tool_err("get_related_articles", e)
        raise
```

---

### 2. `add_note` tool

**Label mapping** — **inline-duplicate** `_LABEL_TO_DOCTYPE` in `server.py` (same pattern as `format_checker.py` — the CHANGELOG explicitly chose duplication over import to avoid cross-module private-variable coupling). Do NOT `from indexer import _LABEL_TO_DOCTYPE` — importing private symbols across modules is fragile and `format_checker.py` established the precedent for this exact dict.

```python
# In server.py — duplicate (do not import from indexer):
_LABEL_TO_DOCTYPE_SRV: dict[str, str] = {
    "AL Language": "al", "C# / .NET": "csharp", "MAUI": "maui",
    "Python": "python", "Dev Tools & MCP": "dev_tool",
    "Teachable Moment": "teachable_moment", "Instruction": "instruction",
    "Pattern": "pattern", "Knowledge": "knowledge", "Guide": "guide",
}
```

Note: `_DOCTYPE_TO_LABEL_SRV` already exists in server.py (inverse mapping, used by `_inject_doc_type_field`). Check whether `_LABEL_TO_DOCTYPE_SRV` also already exists before adding it.

**Filename collision guard**:
```python
import time as _time
filename = title.lower().replace(" ", "_") + ".md"
with _conn(load_vec=False) as conn:
    exists = conn.execute(
        "SELECT 1 FROM documents WHERE filepath = ?", (filename,)
    ).fetchone()
if exists:
    filename = title.lower().replace(" ", "_") + f"_{int(_time.time())}.md"
```

**`_BUILTIN_TOOL_DEFAULTS` entry** (7th tool):
```python
"add_note": (
    "Save a new article or note into the knowledge base during this session. "
    "Use when you want to preserve a finding, workaround, or reference for future sessions. "
    "Not for: updating or editing existing articles — use the dashboard for edits."
)
```

**Full function**: follows `asyncio.to_thread(_sync)` pattern; calls `_chunk_and_index_sync(filename, title, doc_type_key, tags, raw_text_with_injected_doctype)`.

---

### 3. `get_recent_articles` tool

**`_BUILTIN_TOOL_DEFAULTS` entry** (8th tool):
```python
"get_recent_articles": (
    "List the most recently added articles in the knowledge base, newest first. "
    "Use at session start to check what has been added since last time. "
    "Not for: searching by topic — use search_knowledge for that."
)
```

**Query**:
```sql
SELECT title, filepath, doc_type, tags, created_at
FROM documents
ORDER BY created_at DESC
LIMIT :limit
```
Limit capped: `limit = min(max(1, limit), 50)`.

---

### 4. Per-document dedup in `search_knowledge`

**Change**: In `search_knowledge`, replace the `_rrf_fuse` call with `top_k=30` to over-fetch, then dedup:

```python
# Before (current):
base_fused = _rrf_fuse(fts_base, sem_rows, sparse_rows)

# After:
base_fused_raw = _rrf_fuse(fts_base, sem_rows, sparse_rows, top_k=30)
# Collapse to one row per document (best chunk = first occurrence in ranked list)
_seen_fps: dict[str, object] = {}
for score, row in base_fused_raw:
    if row["filepath"] not in _seen_fps:
        _seen_fps[row["filepath"]] = (score, row)
base_fused = list(_seen_fps.values())[:10]
```

Apply the same pattern to the `fused` variable after the expansion path.

Note: `_rrf_fuse` current signature accepts `sparse_rows` as the 3rd positional arg (added in v3.0.0). The `top_k` kwarg must be passed explicitly to avoid misalignment.

---

### 5. Contextual chunk expansion for top hit

**After the result table is built**, for the #1 ranked result:

```python
if base_fused:
    top_score, top_row = base_fused[0]
    top_ordinal = top_row.get("ordinal")  # need ordinal in SELECT — verify chunks SELECT includes it
    if top_ordinal is not None and top_ordinal > 0:
        with _conn(load_vec=False) as conn:
            ctx_chunks = conn.execute(
                "SELECT chunk_text, ordinal FROM chunks "
                "WHERE doc_id = ? AND ordinal IN (?, ?) ORDER BY ordinal",
                (top_row["doc_id"], top_ordinal - 1, top_ordinal + 1)
            ).fetchall()
        if ctx_chunks:
            ctx_texts = "\n\n".join(c["chunk_text"] for c in ctx_chunks)
            _result += f"\n\n---\n\n**Context (adjacent sections from top result):**\n\n{ctx_texts}"
```

**Prerequisite**: Verify that `_fts_search` and `_semantic_search` SELECT `ordinal` and `doc_id` columns from `chunks`. If not, add them to the SELECT list. Chunk schema has both columns (see `_ensure_embed_schema`).

---

## Testing Strategy

1. **`get_related_articles` — similarity data exists**: Run similarity scan via dashboard, then call `get_related_articles("docs/articles/AL_ERROR_HANDLING.md")` → expect ≤5 results with similarity scores
2. **`get_related_articles` — no similarity data**: Call against a newly indexed doc before scan → expect keyword fallback results, no crash
3. **`get_related_articles` — partial title**: Call with `"Error Handling"` (no filepath) → expect LIKE-matched fallback
4. **`add_note` — success**: Call with valid title/content/doc_type/tags → expect `{"ok": true, "chunks": N}` equivalent and doc appears in `search_knowledge` results
5. **`add_note` — duplicate title**: Call twice with same title → second call succeeds with timestamped filename, both docs in DB
6. **`add_note` — invalid doc_type**: Call with `doc_type="garbage"` → expect error listing valid labels
7. **`get_recent_articles`**: Call after adding a note → added note appears as first result
8. **`get_recent_articles` limit**: Call with `limit=200` → capped at 50, no error
9. **Search dedup**: Query a term that previously returned the same doc 3× → now returns 3 distinct docs in those slots
10. **Contextual expansion**: Query returning a mid-document chunk → response includes "Context" section with adjacent chunks

---

## Implementation Plan

| Phase | Work | Files | Effort |
|-------|------|-------|--------|
| 1 | Add `get_related_articles` function + registration | `server.py` | 2h |
| 2 | Add `add_note` function + label validation + collision guard | `server.py` | 2h |
| 3 | Add `get_recent_articles` function | `server.py` | 1h |
| 4 | ~~Per-document dedup in `search_knowledge`~~ | ~~`server.py`~~ | ✅ Done (v3.0.0) |
| 5 | Contextual chunk expansion (verify ordinal in SELECT, append context block) | `server.py` | 1h |
| 6 | UI: add 3 new tools to Built-in Tools toggle section | `ui.html` | 1h |
| 7 | Test all scenarios, bump version to 3.1.0 | `pyproject.toml`, `CHANGELOG.md` | 1h |

**Total estimated effort**: ~9h  
**Target version**: `3.1.0`

### Migration Checklist (for implementer)

1. `_BUILTIN_TOOL_DEFAULTS` has 9 entries after this change (current 6 incl. `get_answer` + 3 new = 9)
2. `_rrf_fuse` signature unchanged — `top_k=30` passed as kwarg only in `search_knowledge`
3. `chunks` table SELECT in `_fts_search` and `_semantic_search` includes `ordinal` and `doc_id`
4. `indexer._LABEL_TO_DOCTYPE` is accessible from `server.py` (same process, module already imported)
5. `CHANGELOG.md` entry added for v3.1.0
6. `knowledge-mcp-server/CHANGELOG.md` updated (separate file from repo CHANGELOG)

### Related KB Articles

- `docs/articles/tools/MCP_PYTHON_SDK_GUIDE.md` §Dynamic Tool Registration — pattern for conditional tool registration
- `docs/articles/agents/MCP_TOOL_DESCRIPTION_ROUTING_QUALITY_PATTERN.md` — docstring structure for `when_to_use` / `when_not_to_use`
- `docs/articles/agents/BGE_M3_MULTI_RETRIEVAL_PATTERN.md` — why chunk-level results need dedup
- `docs/articles/agents/KNOWLEDGE_MCP_ARCHITECTURE_OVERVIEW.md` — topic card and built-in tool architecture
