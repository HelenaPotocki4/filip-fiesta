# TM #37: Sync SQLite Calls Inside async FastMCP Tools Block the Event Loop (June 4, 2026)

**Tags**: python, asyncio, fastmcp, sqlite, event-loop, concurrency, mcp-tools, to-thread
**Date**: 2026-06-04
**File**: `docs/articles/teachable-moments/TM_37_FASTMCP_SYNC_DB_BLOCKS_EVENT_LOOP.md`

______________________________________________________________________

**Impact**: All MCP tool calls returned "The execution of this tool, or a previous tool was interrupted." when ≥3 calls arrived simultaneously; zero results
**Cost**: ~1h — symptom was identical for all tools, root cause was the same pattern in 5 of 6 tools

## Problem

Six `async def` MCP tool functions each opened a SQLite connection and ran sync queries inside the async body:

```python
@mcp.tool()
async def get_pattern(topic: str) -> str:
    with _conn() as conn:               # sync — blocks the event loop thread
        rows = conn.execute(...)        # sync
        ...
    return result
```

FastMCP/Starlette/Uvicorn runs on a single asyncio event loop (one thread). When ≥3 tool coroutines are scheduled concurrently, the first one to run blocks the loop with its sync DB work. The MCP SDK times out the waiting requests and returns "The execution of this tool, or a previous tool was interrupted." No Python exception is raised server-side — the failure is invisible in logs because nothing catches it.

## Why It Was Hard to Spot

1. **1–2 parallel calls worked fine** — only ≥3 triggered interruptions
1. **No server-side error** — the timeout happens at the MCP transport layer before any Python exception; the tool's own `try/except` never fires
1. **`async def` looks correct** — the functions are properly declared async; the blocking happens inside the synchronous context manager

## Root Cause

`async def` makes a function a coroutine — it doesn't make its body asynchronous. Any synchronous I/O call inside an async function (`sqlite3.connect`, `cursor.execute`, `file.read`) runs on the event loop thread and blocks all other coroutines until it returns.

In a server context, all concurrent requests share the same asyncio event loop. A sync DB call that takes 20ms blocks every other waiting request for those 20ms. With 3+ concurrent callers and the MCP SDK's short timeout, at least one always times out.

## Fix

Wrap the synchronous DB work in `asyncio.to_thread()`. This dispatches the sync work to a thread pool worker, freeing the event loop to serve other requests:

```python
@mcp.tool()
async def get_pattern(topic: str) -> str:
    def _sync():
        with _conn() as conn:
            rows = conn.execute(...)
            # ... all sync logic ...
            return assembled_string      # return plain str, never sqlite3.Row
    return await asyncio.to_thread(_sync)
```

**Rule: `_sync` must return plain Python types** — never `sqlite3.Row` or `list[sqlite3.Row]`. Extract all Row fields to strings/ints inside `_sync` before the connection closes.

## Special Case: Function With `await` Inside `with _conn()`

If the tool function has `await` statements inside the `with _conn():` block (e.g. `await asyncio.wait_for(...)`), it **cannot** be moved into a sync `_sync()` function — calling `await` inside a sync function is a `RuntimeError`.

Use a semaphore instead to cap concurrent executions:

```python
_tool_sem: asyncio.Semaphore | None = None

def _get_tool_sem() -> asyncio.Semaphore:
    global _tool_sem
    if _tool_sem is None:
        _tool_sem = asyncio.Semaphore(2)   # can't create at module level (no event loop yet)
    return _tool_sem

@mcp.tool()
async def search_knowledge(query: str) -> str:
    async with _get_tool_sem():
        # existing body unchanged
        ...
```

The semaphore caps the function to 2 concurrent executions, preventing event-loop starvation without restructuring the interleaved async/sync code.

## Decision Rule

| Scenario                                             | Fix                          |
| ---------------------------------------------------- | ---------------------------- |
| `async def` tool with sync SQLite/file I/O only      | `asyncio.to_thread(_sync)`   |
| `async def` tool with `await` inside `with _conn():` | `asyncio.Semaphore(2)` guard |
| Click/event handler in sync context                  | No change — sync I/O is fine |

## Warning Signs

- MCP tool calls succeed for 1–2 parallel calls but all fail at 3+
- Error is "interrupted" (MCP SDK language, not a Python exception)
- No exception visible in server logs despite observable tool failure
- Tools are `async def` but use `sqlite3`, `open()`, or any other sync I/O inside

## DO / DON'T

- ✅ **DO** wrap sync I/O in `asyncio.to_thread()` inside all `async def` MCP tools
- ✅ **DO** return plain Python types from `_sync` closures — never `sqlite3.Row`
- ✅ **DO** add entry/exit/error logging to tool functions so failures appear in server logs
- ❌ **DON'T** assume `async def` makes a function non-blocking — it only makes it a coroutine
- ❌ **DON'T** put `await` inside a `def _sync()` closure passed to `asyncio.to_thread()`
- ❌ **DON'T** use `asyncio.Semaphore(N)` at module level — the event loop isn't running yet; initialize lazily
