# Pattern: Set "Not Ready" State Before Destructive Operations, Not After

**Category**: Concurrency / State Machine Patterns\
**Doc Type**: Knowledge
**Date**: 2026-06-02

## Problem

In the Knowledge MCP Server's deep-reset endpoint, `_index_ready` was set to `False` **after** the database was cleared:

```python
try:
    with _conn(load_vec=True) as conn:
        conn.execute("DELETE FROM documents")   # ← DB is now empty
        conn.execute("DELETE FROM chunks_vec")
        # ... more deletes ...
    # ← transaction committed here, DB is empty

_seed_default_cards()

if scope == "factory":
    _invalidate_all_tokens()

global _index_ready
_index_ready = False   # ← set AFTER data is gone
```

Between the `with _conn()` block exiting (DB empty, transaction committed) and the `_index_ready = False` assignment, the flag is still `True`. Any concurrent MCP tool call or search request will pass the `if not _index_ready` guard, query an empty database, and return empty results — silently, with no error to the caller.

## Root Cause

The flag update was placed at the logical end of the "setup" phase rather than at the start of the "destructive" phase. The developer's mental model was "I'll mark it not-ready before starting the background reindex" — but the data was already gone before that point.

## Solution

Move the flag to `False` **before** any destructive operation:

```python
# Mark not-ready before touching the DB so concurrent search calls
# return an empty-index error rather than querying a half-wiped DB.
global _index_ready
_index_ready = False

try:
    with _conn(load_vec=True) as conn:
        conn.execute("DELETE FROM documents")   # safe — flag already False
        conn.execute("DELETE FROM chunks_vec")
        # ...
```

With this ordering, concurrent requests see the `_index_ready = False` guard and receive a `503 Index building` response rather than silently empty results.

## General Rule

**The invariant must be broken before the data it protects is destroyed.**

```yaml
WRONG:  destroy data → update guard flag
RIGHT:  update guard flag → destroy data
```

This applies to any boolean/flag that gates access to a data structure:

- `_is_loaded = False` before calling `collection.clear()`
- `_cache_valid = False` before invalidating a cache
- `_connection_ready = False` before closing a connection
- `status = "rebuilding"` before dropping and recreating a table

## In Systems With Locks

If the operation is behind a lock, the flag update and the data destruction should both happen inside the same lock acquisition:

```python
with _state_lock:
    _index_ready = False
    # ... destroy data ...
```

This prevents a race where another thread reads `_index_ready = True` between the flag update and the lock acquisition.

## Signal to watch for

Any pattern like:

```python
# do destructive work
# ... 20 lines of deletes/clears ...
_is_ready = False   # ← this line is too late
```

If you see a guard flag being set at the bottom of a destructive block, move it to the top.
