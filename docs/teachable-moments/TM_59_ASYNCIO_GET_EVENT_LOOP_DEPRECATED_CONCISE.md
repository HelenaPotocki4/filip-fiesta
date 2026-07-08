# TM-59: asyncio.get_event_loop() Raises RuntimeError in Python 3.12 Coroutines

**Category**: Python / Async\
**Severity**: 🔴 Critical (silent DeprecationWarning on 3.10, RuntimeError on 3.12)\
**Date Added**: 2026-06-02

______________________________________________________________________

## What Happened

A spec for a FastMCP route included this pattern to run a blocking Ollama call from an async handler:

```python
async def _expand_query(query: str) -> list[str]:
    loop = asyncio.get_event_loop()
    return await asyncio.wait_for(
        loop.run_in_executor(None, _expand_query_sync, query),
        timeout=2.0,
    )
```

A reviewer agent flagged this before implementation. On Python 3.12, calling `asyncio.get_event_loop()` from inside a running coroutine raises `RuntimeError: There is no current event loop in thread 'MainThread'`. On Python 3.10–3.11 it emits a `DeprecationWarning` but still works — masking the problem until upgrade.

______________________________________________________________________

## Correct Pattern

Use `asyncio.to_thread()` (Python 3.9+). It is designed for exactly this use case and is the established pattern throughout the codebase:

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

`asyncio.to_thread(fn, *args)` internally uses `loop.run_in_executor` via `asyncio.get_running_loop()` (not `get_event_loop()`), which is safe from any coroutine context.

______________________________________________________________________

## Rule

> In any `async def` function, **never call `asyncio.get_event_loop()`**. Use `asyncio.get_running_loop()` if you need the loop object, or `asyncio.to_thread()` if you need to run blocking code.

| Situation                                   | Correct call                                                      |
| ------------------------------------------- | ----------------------------------------------------------------- |
| Run blocking code in thread pool            | `await asyncio.to_thread(fn, *args)`                              |
| Need the running loop object                | `asyncio.get_running_loop()`                                      |
| Schedule from non-async thread back to loop | `loop.call_soon_threadsafe(...)` (pass loop reference explicitly) |

______________________________________________________________________

## Why This Was Caught Pre-Implementation

This was found by running a **reviewer agent on the spec document** before writing any code. The reviewer compared the proposed pattern against existing codebase usage (`_route_suggest` already uses `asyncio.to_thread`) and flagged the divergence. Zero implementation effort was wasted.

See \[[PRE_PLAN_REVIEWER_PATTERN]\] for the spec/plan reviewer workflow.
