# FastMCP Tool Concurrency Pattern

**Tags**: python, fastmcp, asyncio, concurrency, sqlite, to-thread, mcp-tools, event-loop
**Type**: pattern

______________________________________________________________________

## Context

FastMCP (and Starlette/Uvicorn beneath it) runs on a single asyncio event loop by default. All `async def` MCP tool functions share that loop. Any synchronous I/O inside an async function — SQLite queries, file reads, network calls — blocks the entire loop for the duration of the call.

Under low concurrency (≤2 parallel calls) this is invisible. Under higher concurrency (≥3 parallel tool calls from a Claude Code session), waiting requests time out and the MCP SDK returns "The execution of this tool, or a previous tool was interrupted."

See also: [TM #37](teachable-moments/TM_37_FASTMCP_SYNC_DB_BLOCKS_EVENT_LOOP.md)

______________________________________________________________________

## Pattern A: asyncio.to_thread() for Tools with Pure Sync DB Work

Use this for most MCP tools that open a SQLite connection and run queries.

```python
@mcp.tool()
async def get_pattern(topic: str) -> str:
    """..."""
    if not _index_ready:
        return _NOT_READY_MSG
    # fast validation stays here (no I/O)
    _log_tool("get_pattern", {"topic": topic})

    def _sync():
        with _conn() as conn:
            row = conn.execute("SELECT ...", (topic,)).fetchone()
            if not row:
                return "Not found."
            # Extract all fields to plain types before the connection closes
            title   = row["title"]
            content = row["content"]
        # _record_hits opens its own connection — safe to call after _sync closes theirs
        _record_hits([row_filepath], topic, "mcp_get_pattern")
        return f"# {title}\n\n{content}"

    try:
        r = await asyncio.to_thread(_sync)
        _log_tool_done("get_pattern")
        return r
    except Exception as e:
        _log_tool_err("get_pattern", e)
        raise
```

**Rules:**

- Validation (no I/O) stays in the async body — keep it fast
- All `with _conn():` logic moves inside `_sync`
- `_sync` returns fully assembled plain Python types (`str`, `list[dict]`, etc.) — **never** `sqlite3.Row` or a list of Rows
- `asyncio.to_thread()` dispatches `_sync` to a thread pool worker, freeing the event loop

______________________________________________________________________

## Pattern B: Semaphore for Tools with await Inside with \_conn()

If the tool has `await` statements inside the `with _conn():` block (e.g. waiting on an async Ollama call), moving the block into a sync `_sync()` function is impossible — `await` is a syntax error in a sync function.

Use a lazily-initialized semaphore to limit concurrent executions instead:

```python
_tool_sem: asyncio.Semaphore | None = None

def _get_tool_sem() -> asyncio.Semaphore:
    global _tool_sem
    if _tool_sem is None:
        _tool_sem = asyncio.Semaphore(2)  # initialize lazily (no event loop at module load time)
    return _tool_sem

@mcp.tool()
async def search_knowledge(query: str) -> str:
    """..."""
    _log_tool("search_knowledge", {"query": query})
    async with _get_tool_sem():
        # existing body unchanged — the semaphore caps to 2 concurrent executions
        ...
        _log_tool_done("search_knowledge")
        return result
```

**Why 2?** With at most 2 concurrent executions, the event loop is never starved long enough for the MCP SDK to time out the third caller. Choose a value ≤ the SDK's effective concurrency limit.

______________________________________________________________________

## Pattern C: Logging Helpers

Add these near the top of the file to make tool call tracing visible in the server's log buffer:

```python
def _log_tool(name: str, params: dict | None = None) -> None:
    _logger.debug(f"[tool] {name} called" + (f" {params}" if params else ""))

def _log_tool_done(name: str) -> None:
    _logger.debug(f"[tool] {name} done")

def _log_tool_err(name: str, exc: Exception) -> None:
    _logger.error(f"[tool] {name} error: {type(exc).__name__}: {exc}")
```

These surface in GET `/logs` (requires auth). Without them, tool failures are invisible — the MCP SDK returns "interrupted" but no Python exception is caught server-side.

______________________________________________________________________

## Choosing Pattern A vs B

| Condition                                                          | Pattern                                                 |
| ------------------------------------------------------------------ | ------------------------------------------------------- |
| All I/O inside the tool is sync (`sqlite3`, `open()`, `requests`)  | **A** — `asyncio.to_thread()`                           |
| Tool has `await` inside `with conn:` block                         | **B** — semaphore                                       |
| Tool already uses `asyncio.to_thread()` for some I/O (e.g. Ollama) | **B** — semaphore (simpler than splitting the function) |

______________________________________________________________________

## Common Pitfalls

### Returning sqlite3.Row from \_sync

```python
def _sync():
    with _conn() as conn:
        row = conn.execute("SELECT ...").fetchone()
    return row  # WRONG — Row may be invalid after connection closes in some implementations
```

Fix: extract fields inside `_sync` before closing the connection:

```python
def _sync():
    with _conn() as conn:
        row = conn.execute("SELECT ...").fetchone()
        if not row:
            return None
        return {"title": row["title"], "content": row["content"]}
```

### Creating asyncio.Semaphore at Module Level

```python
_tool_sem = asyncio.Semaphore(2)  # WRONG — no event loop running at import time
```

Fix: initialize lazily when first called from within a running event loop:

```python
_tool_sem: asyncio.Semaphore | None = None
def _get_tool_sem() -> asyncio.Semaphore:
    global _tool_sem
    if _tool_sem is None:
        _tool_sem = asyncio.Semaphore(2)
    return _tool_sem
```

### Putting await inside \_sync

```python
def _sync():
    result = await some_async_call()  # SyntaxError — _sync is a regular function
```

Fix: use Pattern B (semaphore) instead of Pattern A for this tool.
