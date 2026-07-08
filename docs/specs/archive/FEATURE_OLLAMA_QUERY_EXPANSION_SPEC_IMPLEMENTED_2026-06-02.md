# FEATURE: Ollama Query Expansion — v1.0.0

**Spec ID**: FEATURE_OLLAMA_QUERY_EXPANSION_SPEC  
**Status**: Implemented  
**Priority**: Medium  
**Estimated effort**: ~3h  
**Branch**: `feature/ollama-query-expansion`  
**Depends on**: v0.8.0 (PR #238 — Ollama Shared Location Copy)

---

## 1. Problem Statement

FTS5 is a literal token-matcher. A query for `"error handling"` misses documents that contain `"exception management"`, `"try/catch"`, or `"validation guard"` — even though they answer the same question. Semantic search (sqlite-vec embeddings) partially compensates via vector similarity, but FTS5 contributes significantly to the final RRF score and its recall weakness suppresses relevant results.

**Root cause**: Users write queries in one vocabulary; documentation uses another.

---

## 2. Goals

- Boost FTS5 recall by generating 2 alternative query phrasings via a local Ollama model before the FTS search step.
- Keep the change purely additive: when Ollama is unavailable or the feature is disabled, the search pipeline is **byte-for-byte identical** to v0.8.0.
- Gate the feature behind an explicit toggle (default OFF) so users accept the latency tradeoff consciously.
- Bound worst-case latency with a hard 2-second timeout.

---

## 3. Architecture Overview

### Today (v0.8.0)

```
user query
    │
    ├─► _sanitize_fts_query ─► _fts_search (1× FTS5 query)   ─┐
    │                                                          ├─► _rrf_fuse ─► top 10
    └─► _semantic_search (embeddings)                         ─┘
```

### After (v0.9.0, expansion enabled)

```
user query
    │
    ├─► _expand_query (Ollama, 2s timeout)
    │       └─► [variant1, variant2]  ([] if Ollama unavailable)
    │
    ├─► _sanitize_fts_query ─► _fts_search (original)    ─┐
    ├─► _sanitize_fts_query ─► _fts_search (variant1)    ├─► _multi_fts_rrf ─► merged FTS list ─┐
    ├─► _sanitize_fts_query ─► _fts_search (variant2)    ─┘                                     ├─► _rrf_fuse ─► top 10
    └─► _semantic_search (embeddings, unchanged)                                                ─┘
```

When expansion is disabled or times out, `variants = []` → `all_fts_queries = [safe_query]` → `_multi_fts_rrf` is skipped → exact v0.8.0 behavior.

---

## 4. Prerequisite: PR #238 Merged

This spec targets `feature/ollama-query-expansion` branched from `main` **after** PR #238 is merged. The implementation requires:
- `_OLLAMA_HOST`, `_OLLAMA_MODEL`, `_OLLAMA_EXE_PATH` globals (added in v0.8.0)
- `_load_ollama_config()`, `_save_ollama_config()` helpers
- `_check_session_token(request)` auth guard
- `ollama>=0.4.0` dependency in `pyproject.toml`

---

## 5. `server.py` Changes

> **Prerequisite**: This section assumes PR #238 has been merged into `main`. Do NOT implement on a `main` that lacks `_OLLAMA_HOST`, `_OLLAMA_MODEL`, `_check_session_token`, and `asyncio` import. Create `feature/ollama-query-expansion` from `main` only after merge.

### 5.1 New Global

Add alongside `_OLLAMA_HOST` / `_OLLAMA_MODEL` / `_OLLAMA_EXE_PATH`:

```python
_QUERY_EXPANSION_ENABLED: bool = False
```

### 5.2 New `_load_query_expansion_enabled() -> bool`

```python
def _load_query_expansion_enabled() -> bool:
    try:
        with _conn(load_vec=False) as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'query_expansion_enabled'"
            ).fetchone()
            if row:
                return row["value"] == "1"
    except Exception as exc:
        _logger.debug(f"_load_query_expansion_enabled: {exc}")
    return False
```

Call in `main()` after `_load_ollama_config()`:

```python
global _QUERY_EXPANSION_ENABLED
_QUERY_EXPANSION_ENABLED = _load_query_expansion_enabled()
```

### 5.3 New `_expand_query_sync(query: str) -> list[str]`

Synchronous; run via thread executor. Returns 0–2 variant strings. Returns `[]` on any failure — never raises.

```python
def _expand_query_sync(query: str) -> list[str]:
    if not _QUERY_EXPANSION_ENABLED:
        return []
    if not _OLLAMA_MODEL:
        return []
    try:
        import ollama
        client = ollama.Client(host=_OLLAMA_HOST)
        prompt = (
            "You are a search query expander for a software developer knowledge base.\n"
            "Given a search query, write 2 alternative queries using different but related terminology.\n"
            "One query per line. No explanations. No numbering. Just the queries.\n\n"
            f"Original query: {query}\n"
            "Alternative queries:"
        )
        resp = client.generate(model=_OLLAMA_MODEL, prompt=prompt)
        raw = resp.response if hasattr(resp, "response") else str(resp)
        variants = [line.strip() for line in raw.splitlines() if line.strip()]
        return variants[:2]
    except Exception as exc:
        _logger.debug(f"_expand_query_sync: {exc}")
        return []
```

### 5.4 New `async _expand_query(query: str) -> list[str]`

Use `asyncio.to_thread` (established pattern — matches `_route_suggest`). Hard 2-second timeout. Returns `[]` on timeout or any exception. Short-circuit before dispatching the thread when expansion is disabled (avoids thread pool overhead on every search in the default-disabled state).

```python
async def _expand_query(query: str) -> list[str]:
    if not _QUERY_EXPANSION_ENABLED:
        return []
    try:
        return await asyncio.wait_for(
            asyncio.to_thread(_expand_query_sync, query),
            timeout=2.0,
        )
    except Exception:
        return []
```

> **Import**: Verify `import asyncio` is present in the top-level imports. PR #238 adds `asyncio.to_thread` usage in `_route_suggest`; if that import is not yet in the file, add it alongside the stdlib imports at the top of `server.py`.

> **Note**: `asyncio.to_thread` is correct here. Do NOT use `asyncio.get_event_loop().run_in_executor()` — it is deprecated on Python 3.10+ and raises `RuntimeError` on Python 3.12 when called from a running coroutine.

### 5.5 New `_multi_fts_rrf(result_sets, rrf_k=60, top_k=30) -> list`

Combines N ranked FTS result lists into one via Reciprocal Rank Fusion. Returns a plain list of row objects (same shape as `_fts_search` output) so it feeds directly into the existing `_rrf_fuse` as `fts_rows`.

```python
def _multi_fts_rrf(
    result_sets: list[list],
    rrf_k: int = 60,
    top_k: int = 30,
) -> list:
    scores: dict[int, float] = {}
    rows: dict[int, object] = {}
    for result_list in result_sets:
        for rank, row in enumerate(result_list):
            cid = row["chunk_id"]
            scores[cid] = scores.get(cid, 0.0) + 1.0 / (rrf_k + rank)
            if cid not in rows:
                rows[cid] = row
    fused = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [rows[cid] for cid, _ in fused[:top_k]]
```

**Contract**: When called with a single result set, returns the same row order as input (no regression).

### 5.6 Modify `search_knowledge` MCP Tool

Replace the current FTS call block:

```python
# BEFORE
with _conn() as conn:
    fts_rows = _fts_search(safe_query, conn)
    sem_rows = _semantic_search(query, conn, k=30)
    fused = _rrf_fuse(fts_rows, sem_rows)
```

```python
# AFTER
expanded = False
variants = await _expand_query(query)
if variants:
    expanded = True
    all_fts_queries = [safe_query] + [_sanitize_fts_query(v) for v in variants]
else:
    all_fts_queries = [safe_query]

with _conn() as conn:
    all_fts_results = [_fts_search(q, conn) for q in all_fts_queries]
    fts_rows = _multi_fts_rrf(all_fts_results) if len(all_fts_results) > 1 else all_fts_results[0]
    sem_rows = _semantic_search(query, conn, k=30)
    fused = _rrf_fuse(fts_rows, sem_rows)
    # ... rest of result-building stays inside `with` block (sqlite3.Row access requirement)
```

Update the result header line (mirrors existing `_(keyword fallback)_` pattern):

```python
header_note = " _(query expanded)_" if expanded else ""
lines = [f"## Search results for '{query}'{header_note}\n", ...]
```

**Important**: All row object access (`row["chunk_id"]`, `row["title"]`, etc.) must remain inside the `with _conn()` block. The `_multi_fts_rrf` call and subsequent `_rrf_fuse` call must also be inside the block. This matches the existing comment at lines ~800–818: "Build result table inside the with-block so sqlite3.Row objects are accessed while the connection is still open."

### 5.7 Extend `GET /cards/suggest-config` Response

Add two fields to **both branches** of `_route_cards_suggest_config` so the UI has one fewer HTTP round-trip and the response shape is consistent regardless of Ollama availability.

- `expansion_enabled: bool` — whether query expansion is toggled on
- `ollama_available: bool` — whether Ollama is reachable and a model is set, independent of the AI Suggest toggle

```python
# Add to BOTH return paths (success and error/disabled):
"expansion_enabled": _QUERY_EXPANSION_ENABLED,
"ollama_available": <True if Ollama is reachable and _OLLAMA_MODEL is set, else False>,
```

The `ollama_available` field is derived from the same connectivity check that already gates the success path. In the success branch it is always `True`; in the error/disabled branch it reflects whether the Ollama prereqs pass (host reachable + model configured), regardless of the `ollama_suggest_enabled` user toggle.

> **Why `ollama_available` and not `cfg.enabled`**: `cfg.enabled` conflates "Ollama not configured" with "user turned off AI Suggest". A user who disabled AI Suggest but wants Query Expansion would see the toggle hidden if we used `cfg.enabled` as the guard. `ollama_available` is the correct semantic: "can Ollama be reached and is a model configured?"

### 5.8 New `POST /search/expansion-enabled` Endpoint

Auth-gated. Stores toggle state in meta table. Updates global in-process.

```python
@mcp.custom_route("/search/expansion-enabled", methods=["POST"])
async def _route_search_expansion_enabled(request: Request) -> JSONResponse:
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    enabled = body.get("enabled")
    if not isinstance(enabled, bool):
        return JSONResponse({"error": "'enabled' must be a boolean"}, status_code=400)
    try:
        with _conn(load_vec=False) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO meta VALUES ('query_expansion_enabled', ?)",
                ("1" if enabled else "0",),
            )
    except Exception as exc:
        return JSONResponse({"error": f"DB error: {exc}"}, status_code=503)
    global _QUERY_EXPANSION_ENABLED
    _QUERY_EXPANSION_ENABLED = enabled
    return JSONResponse({"enabled": enabled})
```

**Validation notes**:
- `request.json()` wrapped in `try/except` → 400 on malformed body (matches all other POST endpoints)
- `isinstance(enabled, bool)` guard → prevents `{"enabled": "false"}` silently enabling the feature (matches `_route_suggest_toggle` pattern)
- DB write wrapped in `try/except` → 503 if meta table not yet created (matches `_route_suggest_toggle`)

---

## 6. `ui.html` Changes

### 6.1 `loadOllamaPanel()` — No New Fetches

`_suggestConfig` (fetched from `GET /cards/suggest-config`) now includes `expansion_enabled`. No additional HTTP call needed.

```javascript
// existing
_suggestConfig = suggestResp.ok ? await suggestResp.json() : null;
// _suggestConfig.expansion_enabled is now available
```

### 6.2 `renderOllamaPanel()` — Add Query Expansion Row

After the existing AI Suggest status row, call a new helper `_renderQueryExpansionRow()`:

```javascript
function _renderQueryExpansionRow() {
    const cfg = _suggestConfig;
    if (!cfg) return '';
    const enabled = cfg.expansion_enabled === true;
    const hasModel = cfg.ollama_available === true;  // Ollama reachable + model set (independent of AI Suggest toggle)

    let statusText = '';
    if (!hasModel) {
        statusText = `<span class="muted">${esc(cfg.reason || 'Ollama not configured')}</span>`;
    } else {
        statusText = enabled
            ? `<span class="ok">Enabled — model: ${esc(cfg.model || '')}</span>`
            : `<span class="muted">Disabled</span>`;
    }

    const toggleBtn = hasModel
        ? `<button onclick="toggleQueryExpansion(${!enabled})">${enabled ? 'Disable' : 'Enable'}</button>`
        : '';

    return `<tr>
        <td>Query Expansion</td>
        <td>${statusText}</td>
        <td>${toggleBtn}</td>
    </tr>`;
}
```

### 6.3 New `toggleQueryExpansion(enable)` Function

```javascript
async function toggleQueryExpansion(enable) {
    const r = await fetch(BASE + '/search/expansion-enabled', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-Settings-Token': _settingsToken,
        },
        body: JSON.stringify({ enabled: enable }),
    });
    if (r.status === 401) { lockSettings(); return; }
    await loadOllamaPanel();
}
```

---

## 7. Other File Changes

### 7.1 `pyproject.toml`

```toml
version = "0.9.0"
```

### 7.2 `CHANGELOG.md`

```markdown
## [0.9.0] — 2026-06-XX

### Added
- **Ollama Query Expansion** — Optional FTS5 recall booster. When enabled, the local Ollama
  model rewrites each search query into 2 alternative phrasings before the FTS5 step.
  All 3 FTS queries run sequentially (inner RRF fuses results), then feed into the normal outer RRF with
  semantic results. Transparent to users — result heading shows `_(query expanded)_` when
  active. Default: disabled. Toggle in Settings → Ollama → Query Expansion.
- `POST /search/expansion-enabled` — Auth-gated. Persists `query_expansion_enabled` flag in
  meta table. Same pattern as `POST /cards/suggest-enabled`.
- `GET /cards/suggest-config` now includes `expansion_enabled: bool` in its response payload.
- `_multi_fts_rrf()` internal helper — RRF fusion across N FTS result lists.
- Hard 2-second timeout on Ollama expansion call — search always returns promptly even if
  Ollama is slow or unresponsive.
```

### 7.3 `docs/manuals/KNOWLEDGE_MCP_SERVER_MANUAL.md`

Add a "Query Expansion" subsection under "Ollama Configuration" (after AI Suggest section):

```markdown
#### Query Expansion (Optional)

When enabled, the server uses the configured Ollama model to rewrite each search query into
2 alternative phrasings before the FTS5 keyword search. This improves recall for queries
where the user's vocabulary differs from the documentation's terminology.

**Example**: Searching `"error handling"` might also search `"exception management"` and
`"try catch validation"`, surfacing documents that use different but equivalent terms.

**Trade-off**: Adds ~0.5–2 seconds of latency per search (Ollama inference time). Enable
only if search recall is more important than speed for your deployment.

**How to enable**:
1. Open the dashboard → Settings tab → unlock with your password
2. Scroll to the Ollama section
3. Click **Enable** next to "Query Expansion"

The setting persists across server restarts. If Ollama becomes unreachable, searches fall
back to the standard pipeline automatically.
```

---

## 8. Testing & Acceptance Criteria

| # | Test | Expected |
|---|------|----------|
| 1 | Expansion disabled (default) + search any term | No `_(query expanded)_` in heading; behavior identical to v0.8.0 |
| 2 | Enable expansion in Settings | Toggle persists after server restart |
| 3 | Search with expansion enabled + Ollama running | `_(query expanded)_` in heading; result set broader for ambiguous queries |
| 4 | Search with expansion enabled + Ollama not running | Search still returns (no error); expansion silently skipped |
| 5 | Search with expansion enabled + Ollama takes >2s | Search returns within ~2.5s; expansion timed out; no `_(query expanded)_` |
| 6 | `_multi_fts_rrf` with 1 result set | Output order identical to input (regression guard) |
| 7 | `POST /search/expansion-enabled` with `{"enabled": "false"}` | Returns 400 "must be a boolean" |
| 8 | `POST /search/expansion-enabled` with invalid JSON body | Returns 400 "Invalid JSON" |
| 9 | `GET /cards/suggest-config` | Response includes both `expansion_enabled` and `ollama_available` in all branches |
| 10 | AI Suggest disabled (user toggle OFF) + Ollama running | Query Expansion toggle still visible and usable in UI |

---

## 9. Non-Goals

- Re-ranking of results after retrieval (separate feature)
- Summarization of search results (separate feature)
- Query expansion for topic card search tools (`search_<name>`) — can be added later if useful
- Any change to the semantic search path — embeddings already handle synonyms

---

## 10. Files to Modify

| File | Change |
|------|--------|
| `knowledge-mcp-server/server.py` | Verify/add `import asyncio`; new global; `_load_query_expansion_enabled`; `_expand_query_sync`; `_expand_query` (with short-circuit); `_multi_fts_rrf`; update `search_knowledge`; extend `_route_cards_suggest_config` (`expansion_enabled` + `ollama_available` in both branches); new `_route_search_expansion_enabled`; update `main()` |
| `knowledge-mcp-server/ui.html` | `_renderQueryExpansionRow()`, `toggleQueryExpansion()`; call from `renderOllamaPanel()` |
| `knowledge-mcp-server/pyproject.toml` | `0.8.0` → `0.9.0` |
| `knowledge-mcp-server/CHANGELOG.md` | v0.9.0 entry |
| `docs/manuals/KNOWLEDGE_MCP_SERVER_MANUAL.md` | Query Expansion subsection |
