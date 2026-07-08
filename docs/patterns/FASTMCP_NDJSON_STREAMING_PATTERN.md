# FastMCP NDJSON 2-Phase Streaming Pattern

**Category**: Pattern\
**Date Added**: 2026-06-02\
**Status**: Active\
**Tags**: fastmcp, streaming, ndjson, async, sqlite3, search

______________________________________________________________________

## Overview

Pattern for building a 2-phase NDJSON streaming endpoint in FastMCP: return base results immediately, then stream expanded/enriched results once a slow async operation completes, with keepalive heartbeats to prevent client timeouts.

Implemented in `knowledge-mcp-server/server.py` (`POST /search/stream`).

______________________________________________________________________

## When to Use

Use this pattern when:

- Phase 1 result is fast (~50–300 ms) and immediately useful
- Phase 2 result requires a slow external call (Ollama, LLM, external API)
- Client is a browser dashboard that needs immediate feedback
- You want to avoid a loading spinner for the full duration of the slow operation

Do NOT use for MCP tool responses — MCP is synchronous (single return value). Use the smart early return pattern instead (see below).

______________________________________________________________________

## Pattern

### Server — `POST /search/stream` endpoint

```python
@mcp.custom_route("/search/stream", methods=["POST"])
async def _route_search_stream(request: Request) -> StreamingResponse:
    # Auth check
    if not _check_session_token(request):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    # Parse + sanitize
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)
    query: str = (body.get("query") or "").strip()[:500]
    if not query:
        return JSONResponse({"error": "query required"}, status_code=400)
    safe_query = _sanitize_fts_query(query)

    async def _generate():
        timeout_s = _QUERY_EXPANSION_TIMEOUT
        expand_task = None           # ← initialize BEFORE try (A7 pattern)
        try:
            expand_task = (
                asyncio.create_task(_expand_query(query, timeout_s))
                if _QUERY_EXPANSION_ENABLED else None
            )

            # Phase 1: unpack (score, row) tuples and materialize inside the with-block
            with _conn() as conn:
                fts_base = _fts_search(safe_query, conn)
                sem_rows = _semantic_search(query, conn, k=30)
                fused_base = _rrf_fuse(fts_base, sem_rows)
                # fused_base: list[tuple[float, sqlite3.Row]]
                # ↓ Unpack tuples and convert to plain dicts BEFORE conn closes (TM-61)
                base_payload = [dict(row) for _s, row in fused_base]
                seen_fps1 = {row["filepath"] for _s, row in fused_base}

            # conn closed — safe to yield
            yield json.dumps({"phase": "base", "results": base_payload,
                               "total": len(base_payload)}) + "\n"

            if expand_task is not None:
                variants: list[str] = []
                exp_ms: int = 0

                # Keepalive loop — asyncio.shield prevents 15s timeout from
                # cancelling the underlying expand_task
                while not expand_task.done():
                    try:
                        await asyncio.wait_for(
                            asyncio.shield(expand_task), timeout=15.0
                        )
                        break  # completed cleanly inside tick
                    except asyncio.TimeoutError:
                        yield json.dumps({"keepalive": True}) + "\n"

                # Recover result unconditionally — handles normal path AND
                # race where TimeoutError fires at exact same tick as task (TM-60)
                if expand_task.done():
                    try:
                        variants, exp_ms = expand_task.result()
                    except Exception:
                        pass

                if variants:
                    with _conn() as conn:
                        extra = [
                            _fts_search(_sanitize_fts_query(v), conn)
                            for v in variants
                        ]
                        fused_exp = _rrf_fuse(
                            _multi_fts_rrf([_fts_search(safe_query, conn)] + extra),
                            _semantic_search(query, conn, k=30),
                        )
                        # Unpack tuples, dedup by filepath
                        exp_payload = [dict(row) for _s, row in fused_exp]
                        seen_fps2 = {row["filepath"] for _s, row in fused_exp}

                    # Only send phase 2 if filepath set differs from phase 1
                    if seen_fps2 != seen_fps1:
                        yield json.dumps({
                            "phase": "expanded",
                            "results": exp_payload,
                            "total": len(exp_payload),
                            "variants": variants,
                            "exp_ms": exp_ms,
                        }) + "\n"
        finally:
            if expand_task is not None and not expand_task.done():
                expand_task.cancel()

    return StreamingResponse(
        _generate(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
```

### Client JS — NDJSON reader with spinner

```javascript
async function doSearchStream(query) {
    const resp = await fetch(BASE + '/search/stream', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-Settings-Token': _settingsToken || '',
        },
        body: JSON.stringify({ query, limit: _searchLimit }),
    });
    if (!resp.ok || !resp.body) {
        return doSearchBasic(query);   // fallback
    }

    const reader = resp.body.getReader();
    const decoder = new TextDecoder();
    let buf = '';

    while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buf += decoder.decode(value, { stream: true });
        const lines = buf.split('\n');
        buf = lines.pop();   // keep incomplete last chunk

        for (const line of lines) {
            if (!line.trim()) continue;
            const event = JSON.parse(line);
            if (event.keepalive) continue;
            if (event.phase === 'base') {
                renderResults(event.results);
                if (_expansionEnabled) showExpandingSpinner(true);
            } else if (event.phase === 'expanded') {
                renderResults(event.results);
                showExpandingSpinner(false);
                showExpansionFooter(event.variants, event.exp_ms);
            }
        }
    }
    showExpandingSpinner(false);   // ← always clear on stream close (spinner leak fix)
}
```

______________________________________________________________________

## Key Implementation Rules

1. **Unpack `(score, row)` tuples from `_rrf_fuse`** — result is `list[tuple[float, sqlite3.Row]]`; iterate as `for _score, row in fused`, not `for r in fused` (TM-61).
1. **Convert `sqlite3.Row` to `dict(row)` inside `with _conn():`** — `sqlite3.Row` is not JSON-serializable; materialize before yielding or passing to `json.dumps`.
1. **`expand_task = None` before `try:`** — assign inside `try:` to avoid `UnboundLocalError` in `finally:` if task creation raises.
1. **Use `asyncio.shield`** in keepalive loop to protect expand_task from cancellation when 15 s `wait_for` fires.
1. **Recover result after loop unconditionally** — task may have completed at exact same tick as `TimeoutError` (TM-60).
1. **Always clear spinner on stream close** — `showExpandingSpinner(false)` after the reader loop, not only on `expanded` event.
1. **`X-Accel-Buffering: no`** — prevents nginx from buffering the stream; `Cache-Control: no-cache` prevents intermediary caching.
1. **Filepath dedup** — deduplicate by filepath in both phase 1 and phase 2 independently.

______________________________________________________________________

## MCP Smart Early Return (Complementary Pattern)

For MCP tool calls (synchronous, single response), expensive async operations should be skipped when base results are already sufficient:

```python
_MCP_SKIP_THRESHOLD = 3   # skip expansion if base returns >= this many results

async def search_knowledge(query: str) -> str:
    ...
    # Fuse base results first
    base_fused = _rrf_fuse(fts_rows, sem_rows)

    if expand_task is not None:
        if len(base_fused) >= _MCP_SKIP_THRESHOLD:
            expand_task.cancel()    # skip — base results are sufficient
            expand_task = None
        else:
            # Only wait for expansion when base results are thin
            try:
                variants, exp_ms = await asyncio.wait_for(
                    expand_task, timeout=_MCP_EXPANSION_TIMEOUT
                )
            except Exception:
                variants, exp_ms = [], 0
    ...
```

This gives ~200 ms response time on typical queries (≥3 results) and only pays the Ollama cost when expansion is most likely to help.

______________________________________________________________________

## Related

- TM-60 — asyncio.shield race condition at tick boundary
- TM-61 — sqlite3.Row lifetime in async generators
- `FASTMCP_ASYNC_TO_THREAD_PATTERN.md` — running blocking code in FastMCP
- `PYTHON_ASYNC_CONCURRENCY_GUIDE.md` — asyncio task lifecycle
