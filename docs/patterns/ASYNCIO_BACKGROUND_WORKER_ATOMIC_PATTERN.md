# asyncio Background Worker: Atomic Fetch-and-Process Pattern

**Category**: Pattern
**Date Added**: 2026-06-03
**Status**: Active
**Tags**: Python, asyncio, asyncio.to_thread, background worker, TOCTOU, concurrency, queue, embedding

______________________________________________________________________

## Overview

When building a background worker in asyncio that reads from a DB queue, processes each item, and marks it done, splitting the "fetch" and "process" into two separate `asyncio.to_thread` calls creates a TOCTOU (Time-Of-Check-Time-Of-Use) race. The correct pattern wraps the entire fetch-and-process unit in a single `asyncio.to_thread` call.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

A background embedding worker reads a row from `embed_queue`, embeds the document, and marks it done. The naive implementation calls `asyncio.to_thread` twice:

```python
# WRONG — two separate thread calls
async def _embedding_worker():
    while True:
        row = await asyncio.to_thread(_get_next_pending)     # Thread 1
        if row is None:
            await asyncio.sleep(2)
            continue
        await asyncio.to_thread(_embed_doc, row['doc_id'])   # Thread 2
```

### When Does This Problem Occur?

Between the two `await` points, the asyncio event loop is running. Another coroutine — such as a concurrent upload handler or a second worker task — can run between the two calls. That coroutine may fetch and start processing the **same row**, leading to:

- Duplicate embedding work (both workers embed the same document)
- Race condition on `UPDATE embed_queue SET status='running'` (both mark it running)
- Potential double insertion into `chunks_vec`

### Impact

- Wasted CPU/memory from duplicate embedding (model load is expensive)
- Data corruption risk if chunk embeddings are inserted twice
- Incorrect `attempts` counter

______________________________________________________________________

## Solution

Wrap the entire **fetch + mark-running + embed + mark-done** sequence in a single `asyncio.to_thread` call so it executes atomically in one thread:

```python
async def _embedding_worker():
    """Single asyncio.Task; processes embed_queue until empty, then sleeps."""
    while True:
        did_work = await asyncio.to_thread(_fetch_and_embed_one)
        if not did_work:
            await asyncio.sleep(2)
        # asyncio.to_thread yields naturally — no explicit sleep(0) needed

def _fetch_and_embed_one() -> bool:
    """Runs in a thread. Atomically fetches + embeds one document.
    Returns True if work was done, False if queue was empty."""
    if _FTS_ONLY:            # guard: no-op in keyword-only mode
        return False
    with _conn(load_vec=True) as conn:
        # Fetch + mark running in one transaction (no yield between)
        row = conn.execute(
            """SELECT id, doc_id FROM embed_queue
               WHERE status = 'pending'
               ORDER BY priority, enqueued_at LIMIT 1"""
        ).fetchone()
        if row is None:
            return False
        conn.execute(
            "UPDATE embed_queue SET status='running', started_at=datetime('now','utc') WHERE id=?",
            (row['id'],)
        )
        conn.commit()

        # Embed (still inside the thread — no yield point)
        try:
            chunks = conn.execute(
                """SELECT c.id, c.chunk_text FROM chunks c
                   LEFT JOIN chunks_vec cv ON cv.chunk_id = c.id
                   WHERE c.doc_id = ? AND cv.chunk_id IS NULL""",
                (row['doc_id'],)
            ).fetchall()
            if chunks:
                vecs = embed_batch([c['chunk_text'] for c in chunks])
                for chunk, vec in zip(chunks, vecs):
                    conn.execute(
                        "INSERT OR REPLACE INTO chunks_vec(chunk_id, embedding) VALUES (?, ?)",
                        (chunk['id'], sqlite_vec.serialize_float32(vec))
                    )
            conn.execute("UPDATE documents SET embed_status='done' WHERE id=?", (row['doc_id'],))
            conn.execute(
                "UPDATE embed_queue SET status='done', completed_at=datetime('now','utc') WHERE id=?",
                (row['id'],)
            )
            conn.commit()
            return True
        except Exception as exc:
            _handle_embed_failure(conn, row, exc)
            return True  # did attempt work
```

### Why this is safe

- The entire fetch + embed + update runs in a single OS thread with no `await` points
- The asyncio event loop cannot interleave another coroutine during this call
- The `status='running'` update inside the transaction is the "lock" — SQLite's WAL mode serializes concurrent writes

### Failure handling

```python
def _handle_embed_failure(conn, queue_id: int, doc_id: int, prior_attempts: int,
                          exc: Exception) -> None:
    # Pass prior_attempts from the original SELECT — avoids a second DB round-trip
    attempts = prior_attempts + 1
    new_status = 'failed' if attempts >= MAX_EMBED_ATTEMPTS else 'pending'
    conn.execute(
        "UPDATE embed_queue SET status=?, attempts=?, error=? WHERE id=?",
        (new_status, attempts, str(exc), queue_id)
    )
    if new_status == 'failed':
        conn.execute(
            "UPDATE documents SET embed_status='failed' WHERE id=?", (doc_id,)
        )
    conn.commit()
```

The SELECT in `_fetch_and_embed_one` must include `attempts`: `SELECT id, doc_id, attempts FROM embed_queue ...`

### Starting the worker

**If using FastMCP with `stateless_http=True`**: use a daemon thread, not `asyncio.create_task`. FastMCP's `streamable_http_app()` hardcodes the Starlette lifespan — any `lifespan=` passed to the `FastMCP()` constructor is silently ignored for HTTP startup (see TM #62).

```python
_EMBED_THREAD: threading.Thread | None = None
_embed_worker_error: str | None = None

def _embedding_worker() -> None:
    """Sync variant — runs in a daemon thread."""
    global _embed_worker_error
    try:
        _embed_schema_ready.wait(120)  # wait for DB init event
        while True:
            did_work = _fetch_and_embed_one()
            if not did_work:
                time.sleep(EMBED_WORKER_POLL_S)
    except Exception as exc:
        _embed_worker_error = str(exc)

# In main(), before mcp.run()
_EMBED_THREAD = threading.Thread(target=_embedding_worker, daemon=True, name="embed-worker")
_EMBED_THREAD.start()
```

Check worker health via the thread handle:

```python
"worker_active": _EMBED_THREAD is not None and _EMBED_THREAD.is_alive(),
"worker_error": _embed_worker_error,
```

**If using standard ASGI / Starlette directly** (lifespan works normally):

```python
_EMBED_TASK: asyncio.Task | None = None

@asynccontextmanager
async def lifespan(app):
    global _EMBED_TASK
    _EMBED_TASK = asyncio.create_task(_embedding_worker())
    yield
    _EMBED_TASK.cancel()

"worker_active": _EMBED_TASK is not None and not _EMBED_TASK.done(),
```

______________________________________________________________________

## Key Points

- **Never split fetch + process into two `asyncio.to_thread` calls** — the yield between them is the race window
- The single-thread call is the "lock" — no concurrent coroutine can interleave
- `asyncio.to_thread` yields back to the event loop after completion, so no extra `await asyncio.sleep(0)` is needed
- Store the task handle globally to surface errors in health endpoints

______________________________________________________________________

## Related

- `KNOWLEDGE_MCP_BACKGROUND_EMBEDDING_SPEC.md` — spec that applies this pattern
- Python docs: `asyncio.to_thread` — "runs blocking functions in a separate thread"

## Source

`knowledge-mcp-server/` — identified during spec review for `KNOWLEDGE_MCP_BACKGROUND_EMBEDDING_SPEC.md` (v1.5.0). Reviewer flagged as BLOCKER B3.
