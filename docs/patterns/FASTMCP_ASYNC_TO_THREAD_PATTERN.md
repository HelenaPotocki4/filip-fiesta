# FastMCP: Calling Blocking Libraries from Async Routes

**Category**: ⭐ Best Practices\
**Tags**: FastMCP, Python, asyncio, Ollama, Threading, Starlette\
**Date Added**: 2026-06-02

______________________________________________________________________

## Problem

FastMCP routes are `async def` coroutines running on the asyncio event loop. Calling a synchronous blocking library (e.g. `ollama.Client.generate()`, `shutil.copytree()`, `fastembed`) directly from the coroutine blocks the entire event loop — no other requests are served until the call returns.

______________________________________________________________________

## Solution: asyncio.to_thread + wait_for Timeout

Run the blocking call in a thread pool executor using `asyncio.to_thread()` and wrap it with a hard timeout using `asyncio.wait_for()`:

```python
async def _expand_query(query: str) -> list[str]:
    if not _QUERY_EXPANSION_ENABLED:   # short-circuit before thread dispatch
        return []
    try:
        return await asyncio.wait_for(
            asyncio.to_thread(_expand_query_sync, query),
            timeout=2.0,
        )
    except Exception:
        return []

def _expand_query_sync(query: str) -> list[str]:
    """Synchronous worker — safe to call blocking libraries here."""
    try:
        import ollama
        resp = ollama.Client(host=_OLLAMA_HOST).generate(
            model=_OLLAMA_MODEL, prompt=prompt
        )
        return parse_variants(resp.response)
    except Exception as exc:
        _logger.debug(f"_expand_query_sync: {exc}")
        return []
```

______________________________________________________________________

## Rules

### 1. Always use `asyncio.to_thread`, never `get_event_loop().run_in_executor()`

```python
# ✅ Correct — works on Python 3.9+
await asyncio.to_thread(blocking_fn, arg)

# ❌ Wrong — DeprecationWarning on 3.10, RuntimeError on 3.12 inside a coroutine
loop = asyncio.get_event_loop()
await loop.run_in_executor(None, blocking_fn, arg)
```

`asyncio.to_thread` uses `asyncio.get_running_loop()` internally, which is always safe from a running coroutine.

### 2. Short-circuit before the thread dispatch when guarded by a flag

```python
async def _expand_query(query: str) -> list[str]:
    if not _QUERY_EXPANSION_ENABLED:   # ← guard here, not in the sync worker
        return []
    ...
```

If the feature is disabled (the common case), avoid paying thread pool dispatch overhead. The sync worker may also have the same guard as a safety net, but the async wrapper is the first gate.

### 3. Always set a timeout for external service calls

External calls (Ollama, HTTP APIs) can hang indefinitely. Wrap with `asyncio.wait_for(timeout=N)`. When the timeout fires, the *awaiting coroutine* is cancelled and the caller gets the fallback value — but the background thread runs to completion (threads cannot be cancelled). This is acceptable for short-lived calls.

```python
try:
    return await asyncio.wait_for(
        asyncio.to_thread(blocking_fn, arg),
        timeout=2.0,
    )
except Exception:   # catches TimeoutError and any other exception
    return fallback_value
```

### 4. NDJSON streaming uses a different pattern

For long-running operations that stream incremental output (e.g. model pull, file copy progress), `asyncio.to_thread` + timeout is wrong — the operation intentionally takes a long time. Use the `asyncio.Queue` + `loop.call_soon_threadsafe` bridge instead:

```python
aqueue: asyncio.Queue = asyncio.Queue()
loop = asyncio.get_running_loop()

def _worker():
    try:
        for chunk in streaming_operation():
            loop.call_soon_threadsafe(aqueue.put_nowait, chunk)
    finally:
        loop.call_soon_threadsafe(aqueue.put_nowait, None)  # sentinel

asyncio.get_running_loop().run_in_executor(None, _worker)

# Async consumer
while True:
    item = await aqueue.get()
    if item is None:
        break
    yield item
```

______________________________________________________________________

## When to Use Each Pattern

| Use case                                  | Pattern                                                       |
| ----------------------------------------- | ------------------------------------------------------------- |
| Short blocking call, result needed (\<5s) | `asyncio.to_thread` + `wait_for(timeout)`                     |
| Long operation with incremental progress  | `asyncio.Queue` + `call_soon_threadsafe`                      |
| CPU-bound computation                     | `asyncio.to_thread` (or `ProcessPoolExecutor` for heavy work) |
| Already-async library                     | `await` directly — no thread needed                           |

______________________________________________________________________

## Examples in This Codebase

| Location                                      | Blocking call                 | Pattern used                                         |
| --------------------------------------------- | ----------------------------- | ---------------------------------------------------- |
| `_route_suggest`                              | `ollama.Client.generate()`    | `asyncio.to_thread`                                  |
| `_expand_query`                               | `ollama.Client.generate()`    | `asyncio.to_thread` + 2s timeout                     |
| `_route_ollama_pull`                          | streaming model download      | `asyncio.Queue` + `call_soon_threadsafe`             |
| `_route_ollama_copy_to_shared`                | `shutil.copytree` + file walk | `asyncio.Queue` + `call_soon_threadsafe`             |
| `_semantic_search` (called from sync context) | `embed_one()`                 | called from executor thread (already off event loop) |

______________________________________________________________________

## Related

- `TM_59_ASYNCIO_GET_EVENT_LOOP_DEPRECATED_CONCISE.md` — the deprecation trap
- `PYTHON_ASYNC_CONCURRENCY_GUIDE.md` — broader asyncio patterns
- `FASTMCP_DASHBOARD_SESSION_AUTH_PATTERN.md` — FastMCP route auth
