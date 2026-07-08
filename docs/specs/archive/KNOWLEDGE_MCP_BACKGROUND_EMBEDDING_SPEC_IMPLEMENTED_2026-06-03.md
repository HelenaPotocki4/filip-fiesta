# Knowledge MCP Server — Background Embedding Queue

**Version**: 1.5.0
**Date**: 2026-06-03
**Status**: Planned
**Priority**: High
**Estimated Effort**: 10–13 hours
**Foundation for**: v1.7.0 deduplication features

---

## Key Features Summary

### Core Functionality
1. Embedding generation moves off the upload hot-path into a persistent asyncio background worker
2. FTS5 keyword search is immediately available after upload; vector/semantic search improves progressively
3. A new `GET /embed-status` endpoint exposes queue state for the UI and external consumers
4. Crash recovery re-queues any `running` rows left behind by an unclean shutdown
5. The `--fts-only` mode flag correctly gates the worker so no embedding work is attempted

### User Experience
- Upload returns immediately — no stall on model cold-load (~90 MB ONNX)
- Status tab shows a live progress bar: `Embeddings: [====------] 94.9% (245/258)`
- Search tab shows an amber degradation banner when vector coverage is incomplete
- Admin users can distinguish `worker_active=false AND pending>0` (worker crashed) from normal completion

### Technical Changes Required
- New `embed_queue` table with priority, retry-count, and status columns
- `embed_status` column added to `documents` table with back-fill migration
- `_chunk_and_index_sync()` — remove blocking `_embed()`, enqueue instead
- `indexer.py build_index()` — skip embed step; call `_enqueue_missing_embeddings()` after FTS build
- New `_embedding_worker()` coroutine + `_EMBED_TASK` global launched from `main()`
- New `GET /embed-status` HTTP route
- Status tab and Search tab UI additions

---

## Overview

The knowledge-mcp-server (FastMCP + SQLite + sqlite-vec + FTS5, port 9130) currently blocks
on embedding generation inside `_chunk_and_index_sync()` before the upload handler returns
(server.py ~lines 2534–2545). Sentence-transformer model cold-load can add 3–8 seconds on
first call; large documents with many chunks extend this further. Both the dashboard upload
flow and the indexer rebuild path are affected.

This spec replaces that blocking call with an asyncio background task that processes an
`embed_queue` table. FTS5 search works from the moment a document is indexed. Semantic
(vector) search coverage builds progressively in the background. The UI reflects queue
state in real time via a new status endpoint.

This is a self-contained foundation change. No external dependencies are added. It unlocks
v1.7.0 dedup features which will need reliable `embed_status` tracking per document.

---

## Current State

### What Exists
- FastMCP server at `knowledge-mcp-server/server.py`
- SQLite + sqlite-vec hybrid search (FTS5 + vector) with RRF fusion
- `_chunk_and_index_sync()` runs chunking, FTS insert, and `_embed()` synchronously in a thread
- `indexer.py` has a `build_index()` function that includes an embedding pass
- `--fts-only` flag globally disables all embedding work
- No background task infrastructure; no per-document embedding state

### What's Missing
- ❌ `embed_queue` table
- ❌ `embed_status` column on `documents`
- ❌ Background worker coroutine
- ❌ `GET /embed-status` endpoint
- ❌ UI progress bar and degradation banner
- ❌ Crash-recovery reset on startup

---

## Prerequisites

None. This spec is the foundation layer. There are no unimplemented specs it depends on.

---

## New Database Schema

### Table: `embed_queue`

```sql
CREATE TABLE IF NOT EXISTS embed_queue (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  doc_id       INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  chunks_count INTEGER NOT NULL DEFAULT 0,
  priority     INTEGER NOT NULL DEFAULT 5,   -- 1=new upload (high), 5=batch/rebuild (low)
  enqueued_at  TEXT NOT NULL DEFAULT (datetime('now','utc')),
  started_at   TEXT,
  completed_at TEXT,
  attempts     INTEGER NOT NULL DEFAULT 0,
  status       TEXT NOT NULL DEFAULT 'pending'
               CHECK(status IN ('pending','running','done','failed')),
  error        TEXT
);

CREATE INDEX IF NOT EXISTS idx_embed_queue_status
  ON embed_queue(status, priority, enqueued_at);
```

**Priority values:**
- `1` — new uploads from the dashboard (high priority, visible user is waiting)
- `5` — batch/rebuild from `indexer.py build_index()` (low priority, background maintenance)

**Status lifecycle:**

```
pending → running → done
                 ↘ failed  (after MAX_EMBED_ATTEMPTS)
```

Rows in `done` or `failed` are kept for audit. The worker only picks `pending` rows.

### Column: `documents.embed_status`

```sql
ALTER TABLE documents
  ADD COLUMN embed_status TEXT NOT NULL DEFAULT 'pending'
  CHECK(embed_status IN ('pending','done','failed'));
```

This column is the authoritative per-document signal. The UI and `/embed-status` endpoint
read `documents.embed_status` for the aggregate counts, not `embed_queue`.

---

## Column Migration — Back-fill Already-Embedded Documents

**This is critical.** Without the back-fill, every document that was fully embedded before
this upgrade would be re-processed by the worker on first startup, wasting significant time
and potentially causing duplicate `chunks_vec` rows.

The migration runs once at startup, inside the schema-init block, after the `ALTER TABLE`
(which is a no-op if the column already exists):

```sql
-- Mark documents whose chunks already have vector embeddings as done.
-- Uses INSERT OR IGNORE semantics against the existing data.
UPDATE documents
   SET embed_status = 'done'
 WHERE id IN (
       SELECT DISTINCT c.doc_id
         FROM chunks c
         JOIN chunks_vec cv ON cv.chunk_id = c.id
       );
```

Execution context: called synchronously in `_init_schema()` (or equivalent) on server start,
before the background worker is created.

**Guard for idempotency**: the `ALTER TABLE ... ADD COLUMN` will raise `OperationalError` if
the column already exists. Wrap it in a try/except that ignores "duplicate column name" errors
(standard SQLite migration pattern already used in this codebase).

---

## Background Worker Design

### Global State

```python
_EMBED_TASK: asyncio.Task | None = None   # handle stored globally for status check
MAX_EMBED_ATTEMPTS = 3                    # configurable constant (see Configuration)
```

### Worker Coroutine

```python
async def _embedding_worker():
    """Runs forever. Calls _fetch_and_embed_one in a thread to avoid blocking the loop."""
    while True:
        did_work = await asyncio.to_thread(_fetch_and_embed_one)
        if not did_work:
            await asyncio.sleep(2)   # poll interval — see Configuration
```

### Atomic Fetch-and-Embed (CRITICAL — no TOCTOU race)

The fetch and embed MUST be a single `asyncio.to_thread(_fetch_and_embed_one)` call.
Do NOT split into two separate `to_thread` calls. Splitting creates a window where
another coroutine could pick the same row between the fetch and the status update.

```python
def _fetch_and_embed_one() -> bool:
    """
    Runs inside a single worker thread. Fetches one pending row, embeds its chunks,
    and updates both embed_queue and documents atomically.
    Returns True if work was done, False if queue is empty.
    """
    if _FTS_ONLY:          # respect --fts-only flag; skip all embedding work
        return False

    with _conn(load_vec=True) as conn:    # load_vec=True required for chunks_vec insert
        row = conn.execute(
            """SELECT id, doc_id FROM embed_queue
               WHERE status = 'pending'
               ORDER BY priority, enqueued_at
               LIMIT 1"""
        ).fetchone()
        if row is None:
            return False

        # Mark as running immediately — prevents double-pickup if worker restarts
        conn.execute(
            """UPDATE embed_queue
               SET status = 'running', started_at = datetime('now','utc')
               WHERE id = ?""",
            (row['id'],)
        )
        conn.commit()

        try:
            # Only embed chunks that don't already have a vector (safe re-run)
            chunks = conn.execute(
                """SELECT c.id, c.chunk_text
                     FROM chunks c
                     LEFT JOIN chunks_vec cv ON cv.chunk_id = c.id
                    WHERE c.doc_id = ?
                      AND cv.chunk_id IS NULL""",
                (row['doc_id'],)
            ).fetchall()

            if chunks:
                vecs = embed_batch([c['chunk_text'] for c in chunks])
                for chunk, vec in zip(chunks, vecs):
                    conn.execute(
                        "INSERT OR REPLACE INTO chunks_vec(chunk_id, embedding) VALUES (?, ?)",
                        (chunk['id'], sqlite_vec.serialize_float32(vec))
                    )

            conn.execute(
                "UPDATE documents SET embed_status = 'done' WHERE id = ?",
                (row['doc_id'],)
            )
            conn.execute(
                """UPDATE embed_queue
                   SET status = 'done', completed_at = datetime('now','utc')
                   WHERE id = ?""",
                (row['id'],)
            )
            conn.commit()
            return True

        except Exception as exc:
            attempts = conn.execute(
                "SELECT attempts FROM embed_queue WHERE id = ?", (row['id'],)
            ).fetchone()['attempts'] + 1
            new_status = 'failed' if attempts >= MAX_EMBED_ATTEMPTS else 'pending'
            conn.execute(
                "UPDATE embed_queue SET status = ?, attempts = ?, error = ? WHERE id = ?",
                (new_status, attempts, str(exc), row['id'])
            )
            if new_status == 'failed':
                conn.execute(
                    "UPDATE documents SET embed_status = 'failed' WHERE id = ?",
                    (row['doc_id'],)
                )
            conn.commit()
            return True   # True: work was attempted (even if it failed)
```

**Why `INSERT OR REPLACE` on `chunks_vec`**: guards against partial failures where some
vectors were inserted before the exception. On retry, only missing vectors are inserted
(the `LEFT JOIN ... IS NULL` filter), but if somehow a duplicate key exists the replace
handles it cleanly.

---

## Startup Integration

### Crash Recovery (runs before worker starts)

On an unclean shutdown, rows may be stuck in `status='running'`. The recovery block resets
them back to `pending` (up to `MAX_EMBED_ATTEMPTS`) so the worker can retry:

```python
def _recover_embed_queue(conn) -> None:
    """
    Reset 'running' rows left by a previous unclean shutdown.
    Respects MAX_EMBED_ATTEMPTS — rows that have exhausted retries are marked 'failed'.
    Call once at startup, before creating the worker task.

    Intentional behavior: crash recovery increments `attempts` before the worker retries.
    A row that crashed during its Nth attempt starts its next try with attempts=N (not N-1).
    This means a crash-recovered row has one fewer worker retry than a freshly enqueued row.
    This is by design — a crash counts as an attempt.
    """
    conn.execute(
        """UPDATE embed_queue
           SET status = 'pending', started_at = NULL, attempts = attempts + 1
           WHERE status = 'running' AND attempts < ?""",
        (MAX_EMBED_ATTEMPTS,)
    )
    conn.execute(
        """UPDATE embed_queue
           SET status = 'failed'
           WHERE status = 'running' AND attempts >= ?""",
        (MAX_EMBED_ATTEMPTS,)
    )
    # Re-enqueue any documents that are embed_status='pending' but have no queue row
    # (handles documents uploaded before the queue table existed)
    conn.execute(
        """INSERT OR IGNORE INTO embed_queue (doc_id, chunks_count, priority)
           SELECT d.id, COUNT(c.id), 5
             FROM documents d
             JOIN chunks c ON c.doc_id = d.id
            WHERE d.embed_status = 'pending'
            GROUP BY d.id""",
    )
    conn.commit()
```

### Task Creation in `main()`

Use Serena `find_symbol("main")` on `server.py` to locate the exact startup point.
Insert after the event loop is running (inside async context or lifespan handler):

```python
global _EMBED_TASK
_recover_embed_queue(conn)          # must run before task is created
_EMBED_TASK = asyncio.create_task(_embedding_worker())
logger.info("Background embedding worker started")
```

**Placement constraint**: `asyncio.create_task()` requires a running event loop. If the
server uses a FastMCP lifespan context manager, place the call inside the `async with`
body. If it uses a top-level `asyncio.run(main())`, place it inside `async def main()`.

---

## API: GET /embed-status

### Route

`GET /embed-status` — public (no auth required; read-only status data)

### Response Shape

```json
{
  "pending":          12,
  "running":          1,
  "done":             245,
  "failed":           0,
  "total":            258,
  "percent_complete": 94.9,
  "worker_active":    true,
  "worker_error":     null
}
```

### Field Definitions

| Field | Type | Description |
|-------|------|-------------|
| `pending` | int | Documents with `embed_status='pending'` |
| `running` | int | Documents currently being embedded (queue row status='running') |
| `done` | int | Documents fully embedded |
| `failed` | int | Documents that exhausted all retry attempts |
| `total` | int | Total document count (`pending + running + done + failed`) |
| `percent_complete` | float | `(done / total) * 100`, rounded to 1 decimal; `100.0` when total=0 |
| `worker_active` | bool | `_EMBED_TASK is not None and not _EMBED_TASK.done()` |
| `worker_error` | str\|null | Exception string if `_EMBED_TASK.done()` with exception; else `null` |

### Implementation Notes

- Counts are read from `documents.embed_status` (not `embed_queue`) for accuracy
- `running` count reads `embed_queue.status='running'` (document may briefly show `pending`
  while the queue row flips to `running` — acceptable eventual consistency)
- `worker_error` is surfaced by calling `_EMBED_TASK.exception()` inside a try/except
  `asyncio.CancelledError` guard

```python
@app.get("/embed-status")
async def embed_status():
    counts = await asyncio.to_thread(_get_embed_counts)
    worker_error = None
    if _EMBED_TASK is not None and _EMBED_TASK.done():
        try:
            exc = _EMBED_TASK.exception()
            if exc is not None:
                worker_error = str(exc)
        except asyncio.CancelledError:
            worker_error = "worker cancelled"
    worker_active = _EMBED_TASK is not None and not _EMBED_TASK.done()
    total = counts['pending'] + counts['running'] + counts['done'] + counts['failed']
    pct = round((counts['done'] / total) * 100, 1) if total > 0 else 100.0
    return {**counts, "total": total, "percent_complete": pct,
            "worker_active": worker_active, "worker_error": worker_error}
```

---

## UI Changes

### Status Tab — Embedding Progress Bar

Add a new row to the Status tab below the existing server health indicators:

```
Embeddings:  [████████████████░░░░]  94.9%  (245 / 258)
```

**Colour states:**
- Green (`#22c55e`): `percent_complete == 100.0`
- Amber (`#f59e0b`): `pending > 0` (work in progress, worker healthy)
- Red (`#ef4444`): `worker_active == false AND pending > 0` (worker crashed or not started)

**Poll interval**: 3 seconds (same as existing status poll). Reuse the existing status
polling loop; add embed-status as a second fetch in the same tick.

**Worker crashed indicator**: if `worker_error` is non-null, show a dismissible alert:
```
Embedding worker stopped: <error string>
```

### Search Tab — Degradation Banner

When `pending > 0`, render an amber banner above the search results:

```
Some articles are not yet fully embedded — keyword results are shown immediately;
semantic (vector) search coverage is improving in the background.
```

Hide the banner when `pending == 0` (all docs embedded) or when in `--fts-only` mode
(semantic search is never available anyway).

---

## Pipeline Changes

### `server.py`: `_chunk_and_index_sync()`

**Remove** the blocking embed block (~lines 2534–2545). This is the call site that stalls
uploads. Replace with an enqueue:

```python
# REMOVE this block:
# vecs = _embed([c.text for c in chunks])
# for chunk, vec in zip(chunks, vecs):
#     conn.execute("INSERT OR REPLACE INTO chunks_vec ...", ...)

# ADD in its place:
conn.execute(
    "UPDATE documents SET embed_status = 'pending' WHERE id = ?",
    (doc_id,)
)
conn.execute(
    """INSERT INTO embed_queue (doc_id, chunks_count, priority)
       VALUES (?, ?, 1)""",
    (doc_id, len(chunks))
)
# FTS insert remains — keyword search is immediately available
```

**Use priority=1** for all uploads from `_chunk_and_index_sync()` (user is waiting on
the dashboard).

### `indexer.py`: `build_index()`

**Skip** the existing embedding pass entirely. After the FTS build completes, enqueue
all documents that need embedding:

```python
def _enqueue_missing_embeddings(conn) -> int:
    """
    Insert embed_queue rows for any documents that have chunks but no vectors.
    Uses INSERT OR IGNORE — safe to call multiple times (idempotent).
    Returns number of documents enqueued.
    """
    cur = conn.execute(
        """INSERT OR IGNORE INTO embed_queue (doc_id, chunks_count, priority)
           SELECT d.id, COUNT(c.id), 5
             FROM documents d
             JOIN chunks c ON c.doc_id = d.id
             LEFT JOIN chunks_vec cv ON cv.chunk_id = c.id
            WHERE cv.chunk_id IS NULL
            GROUP BY d.id"""
    )
    conn.commit()
    return cur.rowcount
```

Call `_enqueue_missing_embeddings(conn)` at the end of `build_index()`, after the FTS
index is complete. The background worker in `server.py` will pick up the queue rows when
it polls.

**Note for `--fts-only` mode**: `_enqueue_missing_embeddings()` should still insert rows
(they will be ignored by the worker due to the `_FTS_ONLY` guard). This keeps the queue
in a consistent state if the server is later restarted without `--fts-only`.

---

## Configuration

Add to the configuration constants block in `server.py` (near the top, alongside existing
constants):

```python
# Background embedding worker
MAX_EMBED_ATTEMPTS   = 3     # Number of times a failed document is retried before marking 'failed'
EMBED_WORKER_POLL_S  = 2.0   # Seconds to sleep between queue polls when queue is empty
```

Both values are module-level constants. They do not need to be exposed via CLI args or
config file in v1.5.0 (can be made configurable in a future release if operational
monitoring reveals they need tuning).

**`MAX_EMBED_ATTEMPTS` semantics**: a document that fails all 3 attempts has its
`embed_status` set to `'failed'` and its queue row set to `status='failed'`. It will not
be retried automatically. A future admin API endpoint can reset `failed` rows back to
`pending` (out of scope for this spec).

---

## Testing Checklist

### Unit Tests

- [ ] `_fetch_and_embed_one()` returns `False` when `embed_queue` is empty
- [ ] `_fetch_and_embed_one()` returns `False` when `_FTS_ONLY=True` regardless of queue state
- [ ] `_fetch_and_embed_one()` marks row `running` before calling `embed_batch()`
- [ ] `_fetch_and_embed_one()` marks row `done` and document `embed_status='done'` on success
- [ ] `_fetch_and_embed_one()` increments `attempts` and resets to `pending` on first failure
- [ ] `_fetch_and_embed_one()` marks row and document `failed` after `MAX_EMBED_ATTEMPTS` failures
- [ ] `_fetch_and_embed_one()` skips chunks that already have vectors (LEFT JOIN IS NULL filter)
- [ ] `_recover_embed_queue()` resets `running` rows to `pending` on startup
- [ ] `_recover_embed_queue()` marks exhausted `running` rows `failed`
- [ ] `_recover_embed_queue()` inserts queue rows for `embed_status='pending'` documents with no queue row
- [ ] `_enqueue_missing_embeddings()` is idempotent (second call inserts 0 rows)

### Integration Tests

- [ ] Upload a document — response returns immediately (< 500 ms, model already warm)
- [ ] After upload, FTS search returns the new document before embedding completes
- [ ] After worker processes the queue, vector search returns the new document
- [ ] `/embed-status` returns correct counts after upload + before worker runs
- [ ] `/embed-status` returns `percent_complete=100.0` after worker drains queue
- [ ] `/embed-status` `worker_active=true` while worker is running
- [ ] Simulate worker crash: set `_EMBED_TASK = None`; verify `worker_active=false` in response
- [ ] Restart server with `running` rows in queue; verify they are reset to `pending`
- [ ] Schema migration: add column to existing DB; verify back-fill sets `embed_status='done'`
  for all docs that already had `chunks_vec` rows
- [ ] Back-fill migration is idempotent (run twice, second pass changes 0 rows)

### Manual Testing

- [ ] Upload a large PDF (>50 chunks); confirm dashboard returns immediately
- [ ] Watch Status tab progress bar advance as worker embeds in background
- [ ] Observe amber degradation banner in Search tab while embedding is in progress
- [ ] Banner disappears once `pending=0`
- [ ] Upload two documents rapidly; confirm both appear in queue, worker processes both
- [ ] Run `indexer.py` rebuild; confirm `_enqueue_missing_embeddings()` fires and worker picks up
- [ ] Start server with `--fts-only`; confirm worker logs nothing and queue stays untouched
- [ ] Kill server mid-embedding; restart; confirm worker resumes (crash recovery)

### Security / Edge Cases

- [ ] `embed_queue` `ON DELETE CASCADE` — delete a document; confirm its queue row is removed
- [ ] Queue with 0 rows and `--fts-only=False` — worker sleeps without error
- [ ] `embed_batch()` raises exception — row increments attempts; server keeps running
- [ ] `/embed-status` called before any documents are indexed — returns `total=0, percent_complete=100.0`

---

## File Change Summary

| File | Change Type | Description |
|------|-------------|-------------|
| `server.py` | Modify | Remove blocking `_embed()` from `_chunk_and_index_sync()`; add enqueue |
| `server.py` | Modify | Add `_init_schema()` back-fill migration + `ALTER TABLE documents ADD COLUMN embed_status` |
| `server.py` | Add | `_fetch_and_embed_one()` — atomic sync worker function |
| `server.py` | Add | `_embedding_worker()` — async coroutine; `asyncio.to_thread` wrapper |
| `server.py` | Add | `_recover_embed_queue()` — startup crash recovery |
| `server.py` | Add | `_get_embed_counts()` — sync helper for status query |
| `server.py` | Add | `GET /embed-status` route |
| `server.py` | Modify | `main()` — call `_recover_embed_queue()` then `asyncio.create_task(_embedding_worker())` |
| `server.py` | Modify | Constants block — add `MAX_EMBED_ATTEMPTS`, `EMBED_WORKER_POLL_S` |
| `indexer.py` | Modify | `build_index()` — remove embedding pass; call `_enqueue_missing_embeddings()` |
| `indexer.py` | Add | `_enqueue_missing_embeddings()` — idempotent queue insert helper |
| UI (Status tab) | Modify | Add embedding progress bar row with colour states |
| UI (Search tab) | Modify | Add degradation banner when `pending > 0` |

**Estimated total files changed**: 2 Python files + 1–2 UI files (depending on whether
status/search tabs are in separate template files or a single HTML template).

---

## Acceptance Criteria

### AC-1: Upload Latency
- Upload of any document returns HTTP 200 within 500 ms (model warm) or 1 s (cold start),
  measured from request submission to response receipt.

### AC-2: FTS Availability
- FTS keyword search returns results for an uploaded document immediately (before the
  worker has processed its queue row).

### AC-3: Vector Coverage Progression
- After the worker processes a document's queue row, `search_knowledge()` with a semantic
  query returns that document in results.

### AC-4: Status Endpoint Accuracy
- `/embed-status` `percent_complete` matches `(done / total) * 100` within 0.1 percentage
  point at any point in time.

### AC-5: Crash Recovery
- Server restarted with `running` queue rows converts them to `pending`; worker re-embeds
  the affected documents without creating duplicate `chunks_vec` entries.

### AC-6: Back-fill Idempotency
- Running schema init on an existing database with fully-embedded documents sets all their
  `embed_status` to `'done'` and inserts no queue rows for them.

### AC-7: FTS-Only Guard
- Starting the server with `--fts-only` results in `worker_active=false` and no
  embedding-related DB writes.

---

## Estimated Effort

| Task | Estimated Hours |
|------|----------------|
| Schema migration + back-fill (server.py) | 1 h |
| `_fetch_and_embed_one()` + worker + recovery | 3 h |
| Startup integration + `main()` wiring | 1 h |
| `GET /embed-status` route | 1 h |
| Pipeline changes (`_chunk_and_index_sync`, `indexer.py`) | 2 h |
| UI changes (progress bar + banner) | 1.5 h |
| Tests + manual verification | 2 h |
| **Total** | **11.5 h** |

---

## Questions & Decisions

### Q1: Should done/failed rows be pruned from embed_queue?
**Decision**: No pruning in v1.5.0. Rows are retained for audit and future dedup features.
A separate admin maintenance endpoint can be added in a later release.

### Q2: Should MAX_EMBED_ATTEMPTS be configurable via CLI?
**Decision**: No, for v1.5.0. Module-level constant is sufficient. Add CLI flag if
operational experience shows 3 is frequently wrong.

### Q3: Should the worker run in a separate process?
**Decision**: No. `asyncio.to_thread()` moves CPU/IO work off the event loop without
process isolation complexity. A separate process would require IPC for queue state and
is not warranted by the current load profile.

### Q4: What happens if embed_batch() is called with an empty list?
**Decision**: The `if chunks:` guard in `_fetch_and_embed_one()` prevents calling
`embed_batch([])`. The queue row is still marked `done` (all vectors already present).

---

## Future Enhancements (Out of Scope for v1.5.0)

- Admin endpoint to reset `failed` documents back to `pending`
- Configurable `MAX_EMBED_ATTEMPTS` and `EMBED_WORKER_POLL_S` via CLI or config file
- Webhook or SSE stream for real-time embedding progress (vs. polling)
- Per-document re-embed on content update (requires dedup feature from v1.7.0)
- Worker concurrency > 1 (currently single-threaded by design to avoid model memory spikes)

---

## End of Specification

**Next Steps**:
1. Review and approve specification
2. Begin implementation with schema migration (lowest risk, reversible)
3. Implement and unit-test `_fetch_and_embed_one()` in isolation before wiring startup
4. Wire startup integration + test crash recovery with a manually-broken queue
5. Implement `/embed-status` and verify against UI
6. Remove blocking embed from pipeline; run integration tests
7. Update `SESSION_LOG.md`, commit, push, create PR
8. After merge: move spec to `docs/specs/archive/KNOWLEDGE_MCP_BACKGROUND_EMBEDDING_SPEC_IMPLEMENTED_YYYY-MM-DD.md`
