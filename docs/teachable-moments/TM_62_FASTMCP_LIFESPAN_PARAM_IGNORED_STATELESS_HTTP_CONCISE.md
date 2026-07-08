# TM #62: FastMCP `lifespan=` Constructor Parameter Is Ignored for HTTP Startup with `stateless_http=True`

**Tags**: Python, FastMCP, lifespan, asyncio, daemon thread, stateless_http, startup, background worker\
**Date**: 2026-06-03\
**Severity**: High — startup hooks silently never fire; no error or warning

______________________________________________________________________

## Problem

Passing a custom `lifespan=` to `FastMCP()` with `stateless_http=True` appears to register a startup hook, but the hook never runs.

```python
@asynccontextmanager
async def _mcp_lifespan(app):
    _EMBED_TASK = asyncio.create_task(_embedding_worker())  # ← never executes
    yield
    _EMBED_TASK.cancel()

mcp = FastMCP("my-server", stateless_http=True, lifespan=_mcp_lifespan)  # silently ignored
mcp.run()
```

The worker was never started. UI showed "worker stopped". No exception, no log line, no indication the lifespan was skipped.

______________________________________________________________________

## Root Cause

`FastMCP.streamable_http_app()` — the method called by `mcp.run()` when `stateless_http=True` — hardcodes its Starlette lifespan:

```python
# Inside FastMCP source (mcp[cli] >= 1.6.0)
def streamable_http_app(self) -> Starlette:
    return Starlette(
        lifespan=lambda app: self.session_manager.run(),  # ← hardcoded
        ...
    )
```

The `lifespan=` parameter passed to `FastMCP()` is forwarded to the internal `MCPServer` constructor — it fires **per MCP client session** (when a client connects via SSE), not at HTTP server startup. There is no way to hook into HTTP startup via the FastMCP constructor with `stateless_http=True`.

______________________________________________________________________

## Fix

Start background workers as daemon threads in `main()`, before `mcp.run()`:

```python
_EMBED_THREAD: threading.Thread | None = None

def _embedding_worker() -> None:
    """Sync worker — runs in a daemon thread, not an asyncio task."""
    _embed_schema_ready.wait(120)   # wait for DB init
    while True:
        did_work = _fetch_and_embed_one()
        if not did_work:
            time.sleep(2.0)

def main() -> None:
    global _EMBED_THREAD
    # Start background threads BEFORE mcp.run() — lifespan= is unreliable
    _EMBED_THREAD = threading.Thread(target=_embedding_worker, daemon=True, name="embed-worker")
    _EMBED_THREAD.start()
    mcp.run()
```

Check worker health via the thread handle, not Task state:

```python
"worker_active": _EMBED_THREAD is not None and _EMBED_THREAD.is_alive(),
```

______________________________________________________________________

## Decision Rule

| Scenario                                                  | Approach                                                              |
| --------------------------------------------------------- | --------------------------------------------------------------------- |
| Need HTTP-startup hook with FastMCP `stateless_http=True` | Daemon thread in `main()` before `mcp.run()`                          |
| Need HTTP-startup hook with standard ASGI Starlette app   | `@asynccontextmanager lifespan=` works normally                       |
| FastMCP with `stateless_http=False` (SSE transport)       | `lifespan=` MAY work — fires per MCP client session, not HTTP startup |

______________________________________________________________________

## Warning Signs

- Background task appears to be registered but never starts
- UI shows "worker stopped" immediately after server launch
- No exception or error in logs
- `asyncio.create_task()` is never called (confirmed by adding a log line inside the lifespan)

______________________________________________________________________

## Related

- `ASYNCIO_BACKGROUND_WORKER_ATOMIC_PATTERN.md` — updated to use daemon thread approach
- `FASTMCP_BACKGROUND_INDEX_STARTUP_PATTERN.md` — existing daemon thread pattern for index init
- `knowledge-mcp-server/server.py` — `_embedding_worker`, `_EMBED_THREAD`, `main()`
