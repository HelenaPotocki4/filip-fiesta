# FastMCP Background Index Startup Pattern

**Category**: Pattern
**Date Added**: 2026-06-01
**Status**: Active
**Tags**: FastMCP, MCP Server, Python, Threading, Startup, Indexing, Background, UI, Ready State

______________________________________________________________________

## Overview

When an MCP server requires expensive initialization (index build, embedding generation) before it can serve requests, starting the HTTP server first and running initialization in a background thread gives users immediate UI access while the server becomes query-ready in the background.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

FastMCP servers that build a search index on startup block the HTTP listener until initialization completes. On first run this can take several minutes, during which the dashboard UI and MCP endpoint are completely unreachable.

### When Does This Problem Occur?

Any MCP server that runs a synchronous, potentially slow operation in `main()` before calling `mcp.run()`:

- Building a full-text or vector search index
- Downloading and caching an embedding model
- Warming a large cache from disk

### Impact

Users cannot open the dashboard, check server status, or make MCP tool calls until initialization finishes — even though the HTTP server could be running the whole time.

______________________________________________________________________

## Solution

### Approach

1. Move the initialization work into a background daemon thread that holds `_index_lock`
1. Call `mcp.run()` immediately after starting the thread
1. Gate MCP tool handlers behind an `_index_ready` flag
1. Expose `ready` state in the `/stats` endpoint so the dashboard can show build progress

### Implementation

```python
# Module-level state
_index_ready: bool = False
_index_lock = threading.Lock()   # also held by watchdog rebuilds
_NOT_READY_MSG = "Index is still building — please wait a moment and try again."

def main() -> None:
    # ... arg parsing, config ...

    def _run_initial_index() -> None:
        global _index_ready, _error_count
        with _index_lock:           # blocks watchdog rebuilds during initial build
            try:
                build_index(...)
                _ensure_analytics_tables()
                # unload model, schedule TTL, etc.
            except Exception as exc:
                _error_count += 1
                _logger.error(f"Initial index failed: {exc}")
            finally:
                _index_ready = True   # set even on error — tools return a useful error, not hang

    threading.Thread(target=_run_initial_index, daemon=True, name="initial-index").start()

    # HTTP server starts immediately — /ui and /stats are available now
    mcp.run(transport="streamable-http")
```

**Guard each MCP tool:**

```python
@mcp.tool()
async def search_knowledge(query: str) -> str:
    if not _index_ready:
        return _NOT_READY_MSG
    # ... rest of handler ...
```

**Guard REST search endpoint:**

```python
@mcp.custom_route("/search", methods=["GET"])
async def _route_search(request: Request) -> JSONResponse:
    if not _index_ready:
        return JSONResponse({"error": _NOT_READY_MSG}, status_code=503)
    # ...
```

**Expose in `/stats`:**

```python
"index": {
    "building": _index_lock.locked(),
    "ready": _index_ready,
    ...
}
```

### Key Points

- **Always use `finally: _index_ready = True`** — if the build fails, tools should return a clear error message rather than block forever.
- **Hold `_index_lock` during the initial build** — the watchdog file-change handler uses the same lock with `acquire(blocking=False)`. If a file changes during initial build, the watchdog queues via `_index_pending` and rebuilds after the initial build releases the lock.
- **Daemon thread** — `daemon=True` ensures the thread doesn't keep the process alive if the main thread exits (e.g., on Ctrl+C before indexing completes).
- **`start.ps1` effect** — `start.ps1` polls for the port to open (`Get-NetTCPConnection -LocalPort $port -State Listen`). With background indexing, the port opens almost immediately and `[OK]` is printed while the index is still building in the background. This is correct behaviour.

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- ✅ **Use when**: Server has expensive startup work (>5 seconds) that doesn't need to complete before the HTTP layer is useful
- ✅ **Use when**: A dashboard/UI exists that users want immediate access to
- ✅ **Use when**: Multiple initialization phases exist that can be decoupled from HTTP readiness

### When NOT to Apply This Knowledge

- ❌ **Don't use when**: Every endpoint requires the index to function (no point showing an empty UI)
- ❌ **Don't use when**: Initialization is fast (\<1 second) — the complexity isn't worth it

______________________________________________________________________

## Related Knowledge

- `CLAUDE_CODE_STATUSLINE_WINDOWS_PATTERN.md` — related server-side configuration on Windows
- `knowledge-mcp-server/server.py` — reference implementation of this pattern

______________________________________________________________________

## Version History

| Date       | Version | Changes                                                   | Author      |
| ---------- | ------- | --------------------------------------------------------- | ----------- |
| 2026-06-01 | 1.0     | Initial creation from knowledge-mcp-server implementation | Filip Morić |
