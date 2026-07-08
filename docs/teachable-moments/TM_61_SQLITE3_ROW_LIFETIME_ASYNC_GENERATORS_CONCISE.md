# TM-61: sqlite3.Row Is Not JSON-Serializable — Materialize to Dicts Before yield

**Category**: Python / SQLite / Async\
**Severity**: 🟡 Medium (TypeError crash when json.dumps hits a sqlite3.Row or an (float, Row) tuple)\
**Date Added**: 2026-06-02

______________________________________________________________________

## What Happened

When building an NDJSON streaming endpoint in FastMCP, the first draft passed `_rrf_fuse()` output directly to `json.dumps` across a `yield` boundary:

```python
async def _generate():
    with _conn() as conn:
        fts_rows = _fts_search(safe_query, conn)
        sem_rows = _semantic_search(query, conn, k=30)
        fused = _rrf_fuse(fts_rows, sem_rows)
        # fused: list[tuple[float, sqlite3.Row]]  ← NOT JSON-serializable

    yield json.dumps({"phase": "base", "results": fused}) + "\n"  # 💥 TypeError
```

`_rrf_fuse` returns `list[tuple[float, sqlite3.Row]]`. Neither `tuple` (when mixed-typed) nor `sqlite3.Row` is handled by the default JSON encoder. `json.dumps` raises `TypeError: Object of type Row is not JSON serializable`.

A secondary trap: even if you try `[dict(r) for r in fused]`, you get `TypeError` again because `r` is a `(float, Row)` tuple, not a `Row` — `dict()` on a 2-tuple produces `{0: float, 1: Row}`, not the column mapping you want.

______________________________________________________________________

## The Fix

Unpack the `(score, row)` tuples correctly and convert each `sqlite3.Row` to a plain dict **before leaving the `with _conn()` block**:

```python
async def _generate():
    with _conn() as conn:
        fts_rows = _fts_search(safe_query, conn)
        sem_rows = _semantic_search(query, conn, k=30)
        fused = _rrf_fuse(fts_rows, sem_rows)
        # fused: list[tuple[float, sqlite3.Row]]

        # Unpack (score, row) tuples and convert to plain dicts:
        base_payload = [dict(row) for _score, row in fused]   # ✅ JSON-serializable
        seen_fps = {row["filepath"] for _score, row in fused}  # ✅ plain set of strings

    # conn closed — safe to yield
    yield json.dumps({"phase": "base", "results": base_payload}) + "\n"
```

______________________________________________________________________

## Rule

> **Always unpack `(score, row)` tuples from `_rrf_fuse` before serializing.** Convert `sqlite3.Row` to `dict(row)` — not `dict(r)` where `r` is the full tuple. Do this inside the `with _conn():` block as good practice, though the actual failure is a JSON-serialization error that would occur regardless of connection state.

| ✅ Correct                                    | ❌ Wrong                                             |
| --------------------------------------------- | ---------------------------------------------------- |
| `[dict(row) for _, row in fused]`             | `[dict(r) for r in fused]` — `r` is a tuple          |
| `[row["filepath"] for _, row in fused]`       | `[r["id"] for r in fused]` — `r` is a tuple          |
| `json.dumps([dict(row) for _, row in fused])` | `json.dumps(fused)` — tuples + Rows not serializable |

______________________________________________________________________

## When This Bites You

- Anywhere `_rrf_fuse()` output is passed to `json.dumps`, a Starlette `JSONResponse`, or any serialization step.
- When iterating `fused` and treating each element as a `Row` rather than a `(score, row)` pair.
- In streaming/generator functions where the error surface is less obvious because the generator may not run until after the `with` block exits.

______________________________________________________________________

## Related

- `knowledge-mcp-server/server.py` — `POST /search/stream` → `_generate()` where fix was applied
- `FASTMCP_NDJSON_STREAMING_PATTERN.md` — complete streaming endpoint pattern with correct unpacking
- TM-60 — asyncio.shield race condition in keepalive loops
