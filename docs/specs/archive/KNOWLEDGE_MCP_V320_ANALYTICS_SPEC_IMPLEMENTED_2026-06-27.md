# Knowledge MCP Server v3.2.0 — Analytics & Performance Improvements

- **Date**: 2026-06-27
- **Author**: Filip Morić
- **Status**: Draft (partial — see notes below)
- **Branch**: `feature/knowledge-mcp-v320-analytics`
- **Reviewed**: 2026-06-27 — WAL mode (item 3) already in v3.0.0; tag suggestion endpoint partially exists

---

## Overview

### Problem

The Knowledge MCP server (v3.0.0) has several gaps in observability and analytics:

1. **No per-tool analytics**: `doc_hits` and `failed_queries` track searches but not *which tool* triggered them. `source` is a free-text field (`"mcp_search"`, `"mcp_get_tm"`) — no structured breakdown by tool name exists in the Analytics tab.
2. **No coverage gap detection**: Failed queries are shown as a flat list. There is no aggregation to identify *topic areas* the KB doesn't cover — turning raw misses into actionable content work requires manual inspection.
3. ~~**SQLite lock contention**: The embedding worker, quality worker, and concurrent MCP tool calls all write to the same SQLite DB using the default DELETE journal mode. Under load this causes brief lock waits; WAL mode eliminates this.~~
   **✅ Already implemented in v3.0.0** — `_conn()` sets `PRAGMA journal_mode = WAL` on every connection (line 702). No startup-time call needed.
4. **Missing tags have no quick fix in the Quality tab**: When the Quality tab flags a `missing_tags` issue on an article, there is no one-click path to suggest tags — the user must manually edit the article file.
   ⚠️ **Partial**: `/doc-suggest-tags` endpoint exists (line 4447) and calls Ollama, but takes `doc_id` as a query param and returns `{"suggestion": ...}`. The Quality tab button integration and the `/quality-suggest-tags` route in this spec are not yet implemented.

### Goal

1. Add `tool_name` column to `doc_hits` and `failed_queries` → enable per-tool hit/miss analytics
2. Add Coverage Gaps report to Analytics tab — clusters failed queries by shared keywords
3. ~~Enable WAL journal mode at startup — eliminates read/write lock contention~~ **✅ Done in v3.0.0**
4. Add "Suggest Tags" button for `missing_tags` quality warnings — Ollama-powered, one-click

### Non-Goals

- Cross-encoder re-ranking or any retrieval pipeline changes
- Changing the embedding model
- Replacing SQLite with a different database
- Auto-applying suggested tags without user review

---

## Schema Changes

### `doc_hits` — add `tool_name` column

```sql
ALTER TABLE doc_hits ADD COLUMN tool_name TEXT DEFAULT NULL;
CREATE INDEX IF NOT EXISTS idx_dh_tool ON doc_hits (tool_name);
```

**Migration key**: `migrate_doc_hits_tool_name_v1` (stored in `meta` table to prevent re-run).

### `failed_queries` — add `tool_name` column

```sql
ALTER TABLE failed_queries ADD COLUMN tool_name TEXT DEFAULT NULL;
CREATE INDEX IF NOT EXISTS idx_fq_tool ON failed_queries (tool_name);
```

**Migration key**: `migrate_failed_queries_tool_name_v1`

Both migrations are additive (`ALTER TABLE ADD COLUMN`) — existing rows get `NULL` for `tool_name`, backward-compatible with old data. Migrations run inside `_ensure_analytics_tables()` via `try/except OperationalError` (column-already-exists guard), same pattern as all other migrations.

---

## Requirements

### Functional

1. `_record_hits(filepaths, query, source, tool_name=None)` accepts an optional `tool_name` parameter and writes it to `doc_hits.tool_name`
2. `_record_miss(query, source, quality, tool_name=None)` accepts an optional `tool_name` and writes it to `failed_queries.tool_name`
3. All existing callers of `_record_hits` and `_record_miss` pass an explicit `tool_name` string matching the MCP tool name (e.g. `"search_knowledge"`, `"get_pattern"`, `"get_teachable_moment"`)
4. `GET /analytics` response includes a `tool_stats` key: list of `{tool_name, hit_count, miss_count, miss_rate}` objects
5. Analytics tab shows a "By Tool" section with a breakdown table under the existing Top Articles card
6. `GET /analytics/coverage-gaps` endpoint returns top-10 keyword clusters from `failed_queries`, each with ≥3 member queries
7. Coverage Gaps card appears in the Analytics tab below Zero-Result Queries; each cluster has a "Create Article" button
8. `POST /quality-suggest-tags` endpoint accepts `{"doc_id": int}`, calls Ollama with title + excerpt, returns `{"tags": "tag1, tag2, ..."}` (5 comma-separated tags)
9. Quality tab shows a "Suggest Tags" button on `missing_tags` issue rows; button hidden when Ollama not configured

### Non-Functional

10. ~~WAL journal mode is enabled once at startup in `main()` via a dedicated short-lived connection before `build_index()` is called~~ **✅ Already in v3.0.0** — fires via `_conn()` on every connection open
11. Coverage gap clustering is pure Python (token-overlap, no ML) — must complete in < 200ms for up to 10,000 failed query rows
12. `POST /quality-suggest-tags` requires admin session token (same guard as `POST /quality-generate-suggestions`)
13. `GET /analytics/coverage-gaps` is public (no auth) — same as `GET /analytics`

---

## Technical Design

### 1. Per-tool hit/miss tracking

**Schema migration** (add to `_ensure_analytics_tables()`):
```python
def _ensure_analytics_tables() -> None:
    with _conn(load_vec=False) as conn:
        # ... existing table creation ...

        # Migration: add tool_name to doc_hits
        if not conn.execute(
            "SELECT value FROM meta WHERE key='migrate_doc_hits_tool_name_v1'"
        ).fetchone():
            try:
                conn.execute("ALTER TABLE doc_hits ADD COLUMN tool_name TEXT DEFAULT NULL")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_dh_tool ON doc_hits (tool_name)")
            except sqlite3.OperationalError:
                pass  # column already exists
            conn.execute("INSERT OR REPLACE INTO meta VALUES ('migrate_doc_hits_tool_name_v1', '1')")
            conn.commit()  # explicit commit — _ensure_analytics_tables may be called mid-transaction

        # Same pattern for failed_queries (use migration key 'migrate_failed_queries_tool_name_v1') ...
```

**Updated `_record_hits` signature**:
```python
def _record_hits(filepaths: list[str], query: str | None, source: str, tool_name: str | None = None) -> None:
```

Insert: `INSERT INTO doc_hits (doc_id, query, source, tool_name, hit_at) VALUES (?, ?, ?, ?, ?)`

**Updated `_record_miss` signature**:
```python
def _record_miss(query: str, source: str, quality: str = "miss", tool_name: str | None = None) -> None:
```

**Caller updates** — pass `tool_name=` at every call site:

| Call site | `tool_name` value |
|-----------|-------------------|
| `search_knowledge` | `"search_knowledge"` |
| `get_teachable_moment` | `"get_teachable_moment"` |
| `get_pattern` | `"get_pattern"` |
| `get_instruction` | `"get_instruction"` |
| topic card tools (`_make_card_tool`) | card's `tool_name` from DB — **use default-arg capture, not closure**: `def search_fn(query, _tn=card["tool_name"]): _record_hits(..., tool_name=_tn)` to avoid Python closure-over-loop-variable bug |
| `get_related_articles` (v3.1.0) | `"get_related_articles"` |
| `_route_search` (dashboard) | `"dashboard_search"` |

**`GET /analytics` extension** — add `tool_stats` key:
```python
tool_stats = conn.execute("""
    SELECT tool_name,
           COUNT(*) AS hit_count
    FROM doc_hits
    WHERE tool_name IS NOT NULL
    GROUP BY tool_name
    ORDER BY hit_count DESC
""").fetchall()

miss_stats = conn.execute("""
    SELECT tool_name,
           COUNT(*) AS miss_count
    FROM failed_queries
    WHERE tool_name IS NOT NULL
    GROUP BY tool_name
""").fetchall()
```

Merge into `{tool_name: {hits, misses, miss_rate}}` dict in Python before returning.

**UI**: "By Tool" table below Top Articles — columns: Tool | Hits | Misses | Miss Rate %. Color-code miss rate: green < 10%, amber 10–30%, red > 30%.

---

### 2. WAL journal mode

**Location**: `main()` function in `server.py`, before `_run_initial_index()` is called.

```python
def main():
    # Enable WAL mode once — sticky on the DB file, persists across restarts
    try:
        with sqlite3.connect(str(DB_PATH)) as _wal_conn:
            _wal_conn.execute("PRAGMA journal_mode=WAL")
    except Exception as exc:
        _logger.warning(f"Failed to enable WAL mode: {exc}")

    _run_initial_index()
    # ... rest of main()
```

WAL mode is file-persistent — this single startup call is sufficient. Do NOT add it to `_conn()` (redundant on every connection open and adds log noise).

---

### 3. Topic coverage gap report

**Algorithm** (pure Python, no ML):

```python
def _cluster_failed_queries(min_cluster_size: int = 3) -> list[dict]:
    with _conn(load_vec=False) as conn:
        rows = conn.execute(
            "SELECT query FROM failed_queries WHERE quality IN ('miss', 'no_match')"
        ).fetchall()

    stopwords = _QUERY_STOPWORDS  # already defined in server.py

    # Tokenize: lowercase, split, strip stopwords
    tokenized = []
    for r in rows:
        tokens = frozenset(
            t for t in r["query"].lower().split()
            if t not in stopwords and len(t) > 2
        )
        if tokens:
            tokenized.append((r["query"], tokens))

    # Group by shared tokens — for each token, collect queries that contain it
    from collections import defaultdict
    token_to_queries: dict[str, list[str]] = defaultdict(list)
    for query, tokens in tokenized:
        for token in tokens:
            token_to_queries[token].append(query)

    # Build clusters: token is a cluster label if ≥min_cluster_size queries share it
    clusters = []
    seen_queries: set[str] = set()
    for token, queries in sorted(token_to_queries.items(), key=lambda x: -len(x[1])):
        fresh = [q for q in queries if q not in seen_queries]
        if len(fresh) < min_cluster_size:
            continue
        clusters.append({
            "label": token,
            "count": len(fresh),
            "queries": fresh[:10],  # show max 10 sample queries per cluster
        })
        seen_queries.update(fresh)
        if len(clusters) >= 10:
            break

    return clusters
```

**New endpoint** `GET /analytics/coverage-gaps`:
```python
@mcp.custom_route("/analytics/coverage-gaps", methods=["GET"])
async def _route_coverage_gaps(request: Request) -> JSONResponse:
    gaps = await asyncio.to_thread(_cluster_failed_queries)
    return JSONResponse({"gaps": gaps, "total_clusters": len(gaps)})
```

**UI** (Analytics tab — below Zero-Result Queries):
- "Coverage Gaps" card with subtitle: "Topic areas with no KB coverage (≥3 failed queries)"
- Table: Topic | # Queries | Sample Queries
- "Create Article" button per row (same Copy → Upload tab pattern as existing failed_queries Copy button)
- Hidden when `gaps` is empty

---

### 4. Auto tag suggestion for `missing_tags`

> **Note (2026-06-27)**: `/doc-suggest-tags` (line 4447) already exists and calls Ollama with a similar prompt. It accepts `doc_id` as a query param and returns `{"suggestion": ...}`. This spec's `/quality-suggest-tags` is a separate endpoint taking JSON body and returning `{"tags": ...}` with Quality tab button integration. Consider reusing `/doc-suggest-tags` or renaming/adapting it rather than adding a second tag-suggestion endpoint.

**New endpoint** `POST /quality-suggest-tags`:
```python
@mcp.custom_route("/quality-suggest-tags", methods=["POST"])
async def _route_suggest_tags(request: Request) -> JSONResponse:
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    body = await request.json()
    doc_id = body.get("doc_id")
    if not doc_id:
        return JSONResponse({"error": "doc_id required"}, status_code=400)

    with _conn(load_vec=False) as conn:
        row = conn.execute(
            "SELECT title, content FROM documents WHERE id = ?", (doc_id,)
        ).fetchone()
    if not row:
        return JSONResponse({"error": "Document not found"}, status_code=404)

    title = row["title"]
    excerpt = (row["content"] or "")[:500]

    prompt = (
        f"Suggest exactly 5 concise, comma-separated tags for this knowledge base article.\n"
        f"Title: {title}\n"
        f"Content excerpt: {excerpt}\n\n"
        f"Return only the tags, comma-separated, no explanation. Example: AL, error handling, codeunit, try function, BC"
    )

    def _call_ollama():
        import ollama
        client = ollama.Client(host=_OLLAMA_HOST, timeout=15)
        resp = client.generate(model=_OLLAMA_MODEL, prompt=prompt)
        raw = resp.get("response", "")
        # Extract first line containing ≥4 commas (= 5 tags); fall back to first line
        first_line = raw.strip().splitlines()[0] if raw.strip() else ""
        if first_line.count(",") >= 4:
            return first_line.strip()[:200]
        # Broader fallback: any line with commas
        for line in raw.strip().splitlines():
            if "," in line:
                return line.strip()[:200]
        return raw.strip()[:200]

    try:
        tags = await asyncio.to_thread(_call_ollama)
        return JSONResponse({"tags": tags})
    except Exception as exc:
        _logger.warning(f"suggest-tags Ollama error: {exc}")
        return JSONResponse({"error": str(exc)}, status_code=503)
```

**Ollama availability guard**: endpoint returns 503 when Ollama not reachable. UI hides "Suggest Tags" button when `_suggestConfig.enabled` is false (same check as existing Ollama feature gates).

**UI** (Quality tab, `_renderIssueRow` function):
```javascript
// Existing: "Get Ollama Fix" button for issues with Ollama suggestions
// New: "Suggest Tags" button specifically for missing_tags issue_code
if (issue.issue_code === 'missing_tags' && ollamaEnabled) {
    btn = `<button onclick="suggestTags(${docId})" class="btn-sm">Suggest Tags</button>`;
}
```

`suggestTags(docId)` calls `POST /quality-suggest-tags`, shows result in a toast with a "Copy" button. User manually copies tags into the article and re-saves.

---

## Testing Strategy

1. **Per-tool tracking — hits**: Run `search_knowledge("AL error")` → check `doc_hits` table has `tool_name='search_knowledge'`
2. **Per-tool tracking — misses**: Run `search_knowledge("xyzzy123")` → check `failed_queries` has `tool_name='search_knowledge'`
3. **Per-tool tracking — topic cards**: Run `search_al_language("codeunit")` → check `doc_hits.tool_name` matches card's `tool_name`
4. **By Tool UI**: Open Analytics tab → "By Tool" section shows table with at least `search_knowledge` row
5. **WAL mode**: Run `PRAGMA journal_mode` on `knowledge.db` after startup → returns `wal`
6. **WAL concurrency**: Trigger an embed worker run and a quality scan simultaneously with a search → no `OperationalError: database is locked` in logs
7. **Coverage gaps**: Insert 5 failed queries containing "AL performance" → `GET /analytics/coverage-gaps` returns a cluster with label "performance" (or "al") and count ≥3
8. **Coverage gaps minimum**: Insert 2 failed queries with a shared token → that cluster does NOT appear (below minimum of 3)
9. **Coverage Gaps UI**: Open Analytics tab → Coverage Gaps card visible when gaps exist, hidden when empty
10. **Suggest Tags — success**: Call `POST /quality-suggest-tags` with a valid doc_id → returns 5 comma-separated tags
11. **Suggest Tags — no Ollama**: Call endpoint when Ollama offline → returns 503 with error message; UI button hidden
12. **Suggest Tags — bad doc_id**: Call with non-existent doc_id → returns 404

---

## Implementation Plan

| Phase | Work | Files | Effort |
|-------|------|-------|--------|
| 1 | Schema migrations for `doc_hits.tool_name` + `failed_queries.tool_name` | `server.py` | 1h |
| 2 | Update `_record_hits`, `_record_miss` signatures + all call sites | `server.py` | 1.5h |
| 3 | Extend `GET /analytics` with `tool_stats` | `server.py` | 1h |
| 4 | "By Tool" section in Analytics tab UI | `ui.html` | 1h |
| 5 | ~~WAL mode in `main()`~~ | ~~`server.py`~~ | ✅ Done (v3.0.0) |
| 6 | `_cluster_failed_queries()` + `GET /analytics/coverage-gaps` | `server.py` | 2h |
| 7 | Coverage Gaps card in Analytics tab UI | `ui.html` | 1h |
| 8 | `POST /quality-suggest-tags` endpoint | `server.py` | 1h |
| 9 | "Suggest Tags" button in Quality tab UI | `ui.html` | 1h |
| 10 | Test all scenarios, bump version to 3.2.0 | `pyproject.toml`, `CHANGELOG.md` | 0.5h |

**Total estimated effort**: ~10.5h (~1.5 days)  
**Target version**: `3.2.0`

### Migration Checklist (for implementer)

1. `_ensure_analytics_tables()` runs both `migrate_doc_hits_tool_name_v1` and `migrate_failed_queries_tool_name_v1` idempotently
2. All `_record_hits` call sites (7 total — see Technical Design §1 table) updated with `tool_name=`
3. WAL pragma fires before first `build_index()` — check `main()` call order
4. `_cluster_failed_queries` uses `_QUERY_STOPWORDS` (already defined in `server.py`) — no new import
5. `POST /quality-suggest-tags` is behind session token auth (same as `/quality-generate-suggestions`)
6. Coverage Gaps card hidden via `style.display='none'` when `data.gaps.length === 0` (same pattern as embed failures badge)
7. `knowledge-mcp-server/CHANGELOG.md` entry added for v3.2.0

### Post-Implementation KB Articles

After v3.2.0 ships, create KB articles for:
- **WAL mode for SQLite MCP servers** — when to use, how to enable, gotchas (sticky on file, WAL files `.db-wal` / `.db-shm` must be included in backups)
- **Analytics-driven KB curation** — how to use coverage gaps + failed queries to prioritize new articles

### Related KB Articles (for reference during implementation)

- `docs/articles/tools/MCP_PYTHON_SDK_GUIDE.md` — FastMCP custom route pattern
- `docs/articles/agents/KNOWLEDGE_MCP_ARCHITECTURE_OVERVIEW.md` — dashboard tab architecture, auth guard patterns
