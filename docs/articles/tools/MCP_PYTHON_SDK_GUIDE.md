# MCP Python SDK — Implementation Guide

**Doc Type**: Knowledge
**Tags**: MCP, Python SDK, FastMCP, Tool Server, Context, Lifespan, Transport, stdio, Streamable HTTP, OAuth, Structured Output, Testing, Python
**Date Added**: 2026-06-16

______________________________________________________________________

## Overview

The `mcp` Python package is the official SDK for building MCP servers and clients. It ships two
surfaces: **FastMCP** (high-level, decorator-based) for most servers, and a low-level `Server`
class for direct protocol control. This article covers FastMCP — the recommended path for
building local tool servers like the Knowledge MCP.

**Current stable**: v1.27.2 (2026-05-29). **v2.0.0a1** is in alpha (breaking changes — see
[Version pinning](#version-pinning)).

```bash
pip install mcp
# or, to pin within v1.x:
pip install "mcp>=1.25,<2"
```

______________________________________________________________________

## FastMCP vs. Low-Level Server

| Surface                | When to use                                                                                                                                     |
| ---------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| **FastMCP**            | Default. Decorator API, auto JSON Schema, Pydantic return validation, lifespan hooks, custom HTTP routes. Works with `mcp run` / `mcp dev` CLI. |
| **Low-level `Server`** | Direct JSON-RPC control, non-standard protocol behavior, or when the FastMCP abstraction is genuinely in the way. Does NOT work with `mcp run`. |

FastMCP wraps the low-level server. You can access `ctx.session` (the underlying `ServerSession`)
from any FastMCP tool handler when you need protocol-level access.

______________________________________________________________________

## Declaring Tools, Resources, and Prompts

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("my-server")

@mcp.tool()
def search(query: str) -> str:
    """Search the knowledge base."""
    return do_search(query)

@mcp.resource("knowledge://{doc_id}")
def get_doc(doc_id: str) -> str:
    """Read a document by ID."""
    return fetch_doc(doc_id)

@mcp.prompt()
def summarize_prompt(topic: str) -> str:
    return f"Summarize everything you know about: {topic}"
```

- `@mcp.tool()` — executable functions with side effects; schema auto-generated from type hints
- `@mcp.resource("uri://{param}")` — read-only data endpoints; URI `{param}` patterns become template resources
- `@mcp.prompt()` — reusable LLM interaction templates

______________________________________________________________________

## Context Object — `ctx: Context`

Add `ctx: Context` as a parameter to any tool or resource handler. The SDK injects it automatically.

```python
from mcp.server.fastmcp import FastMCP, Context

mcp = FastMCP("my-server")

@mcp.tool()
async def search(query: str, ctx: Context) -> str:
    await ctx.info(f"Searching for: {query}")
    await ctx.report_progress(0, 1)
    result = do_search(query)
    await ctx.report_progress(1, 1)
    return result
```

### What `ctx` provides

| Attribute / Method                          | What it does                                         |
| ------------------------------------------- | ---------------------------------------------------- |
| `await ctx.debug(msg)`                      | Log to host log panel at debug level                 |
| `await ctx.info(msg)`                       | Log to host log panel at info level                  |
| `await ctx.warning(msg)`                    | Log to host log panel at warning level               |
| `await ctx.error(msg)`                      | Log to host log panel at error level                 |
| `await ctx.report_progress(current, total)` | Streaming progress bar in client UI                  |
| `await ctx.read_resource(uri)`              | Read another resource from within a tool             |
| `await ctx.elicit(message, schema)` [¹]     | Request structured user input during a tool call     |
| `ctx.request_id`                            | Unique ID of the current request                     |
| `ctx.client_id`                             | Identifier of the connected client                   |
| `ctx.request_context.lifespan_context`      | Typed shared state from the lifespan function        |
| `ctx.session`                               | Underlying `ServerSession` for protocol-level access |

[¹] `elicit` parameter names — confirm against your installed version (`help(ctx.elicit)`).

> **Prefer `ctx.info()` over `print()` or logging to stderr.** Log messages sent via `ctx` appear
> in the host's log panel (e.g., Claude Code's MCP log view) rather than polluting stdout/stderr.

______________________________________________________________________

## Lifespan Hooks — Shared State Across Tool Calls

Use the lifespan context manager to open shared resources once at server startup rather than
per-tool-call. This is the correct pattern for SQLite connections, HTTP clients, caches, etc.

```python
from contextlib import asynccontextmanager
from dataclasses import dataclass
import sqlite3
from mcp.server.fastmcp import FastMCP, Context

@dataclass
class AppContext:
    db: sqlite3.Connection

@asynccontextmanager
async def app_lifespan(server: FastMCP):
    db = sqlite3.connect("knowledge.db")
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode = WAL")
    try:
        yield AppContext(db=db)
    finally:
        db.close()

mcp = FastMCP("knowledge-server", lifespan=app_lifespan)

@mcp.tool()
def search(query: str, ctx: Context) -> str:
    db = ctx.request_context.lifespan_context.db
    rows = db.execute("SELECT * FROM documents WHERE content MATCH ?", [query]).fetchall()
    return "\n".join(r["title"] for r in rows)
```

`ctx.request_context.lifespan_context` is typed — if `app_lifespan` yields `AppContext`, type
checkers see through it correctly. The `AppContext` instance is shared across all concurrent
tool calls for the lifetime of the server process.

______________________________________________________________________

## Transport Options

```python
if __name__ == "__main__":
    mcp.run(transport="stdio")           # local — Claude Code, Claude Desktop
    # mcp.run(transport="streamable-http")  # remote — production, multi-client
    # mcp.run(transport="sse")            # legacy HTTP streaming — maintained for compat
```

| Transport           | Use case                                    | Notes                                                     |
| ------------------- | ------------------------------------------- | --------------------------------------------------------- |
| **stdio**           | Local process — Claude Code, Claude Desktop | Default; single client per process; zero network overhead |
| **Streamable HTTP** | Production / remote servers                 | Stateless or stateful; mounts on Starlette/ASGI           |
| **SSE**             | Legacy HTTP streaming                       | Maintained for backward compatibility                     |

For local KB servers consumed by Claude Code: **stdio is correct**. Use Streamable HTTP only
when the server must be accessible from multiple clients or over a network.

### Registering in Claude Code (stdio)

```json
{
  "mcpServers": {
    "my-server": {
      "command": "python",
      "args": ["server.py"],
      "cwd": "C:\\path\\to\\server"
    }
  }
}
```

### Mounting in an existing ASGI app (Streamable HTTP)

```python
from starlette.applications import Starlette
from starlette.routing import Mount

app = Starlette(routes=[Mount("/mcp", app=mcp.streamable_http_app())])
```

______________________________________________________________________

## Structured Output

Annotate a tool's return type with a Pydantic model, TypedDict, dataclass, or `dict[str, T]`
and enable `structured_output=True` — the SDK validates and serializes the return automatically:

```python
from pydantic import BaseModel

class SearchResult(BaseModel):
    title: str
    score: float
    snippet: str

@mcp.tool(structured_output=True)
def search(query: str) -> list[SearchResult]:
    return [SearchResult(title="...", score=0.9, snippet="...")]
```

Hosts that do not support structured output still receive the unstructured result for backward
compatibility.

______________________________________________________________________

## Custom HTTP Routes

Add non-MCP HTTP endpoints (health check, metrics, OAuth callbacks) to the same process:

```python
from starlette.requests import Request
from starlette.responses import JSONResponse

@mcp.custom_route("/health", methods=["GET"])
async def health(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok"})
```

Only available when running with Streamable HTTP or SSE transport. Not applicable for stdio.

______________________________________________________________________

## Dynamic Tool Registration

Register or remove tools at runtime. The server automatically notifies connected clients.

**Decorator registration** (implicit — no `add_tool` call needed):

```python
def register_tool(name: str) -> None:
    @mcp.tool(name=name)
    def dynamic_tool(input: str) -> str:
        return f"{name}: {input}"

register_tool("tool-a")
```

**Explicit `add_tool` / `remove_tool`** (pass the bare function, not a decorated result):

```python
def tool_a(input: str) -> str:
    return f"tool-a: {input}"

mcp.add_tool(tool_a)

# Later:
mcp.remove_tool("tool_a")
```

`warn_on_duplicate_tools=True` (default) — warns if a tool name is registered twice.

______________________________________________________________________

## Testing

### Direct function testing (simplest)

Tool handler functions are plain Python callables. For synchronous handlers, call them directly
in pytest without any MCP infrastructure:

```python
from myserver import mcp   # your FastMCP instance

def test_greet():
    # retrieve the registered tool function and call it directly
    tool = next(t for t in mcp._tool_manager.list_tools() if t.name == "greet")
    result = tool.fn(name="World")
    assert result == "Hello, World!"
```

### In-memory transport (full protocol round-trip)

The SDK ships an in-process transport in `mcp.client._memory`. It pairs a client and server
without a subprocess or port. The exact import path is in a private submodule — verify it
matches your installed version before relying on it in CI:

```python
import asyncio
import pytest
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("test-server")

@mcp.tool()
def greet(name: str) -> str:
    return f"Hello, {name}!"

@pytest.mark.asyncio
async def test_greet_via_protocol():
    # Import path is private — verify against your mcp version
    from mcp.client._memory import create_client_server_memory_streams
    from mcp.client.session import ClientSession

    async with create_client_server_memory_streams() as (client_streams, server_streams):
        async with asyncio.TaskGroup() as tg:
            tg.create_task(mcp._mcp_server.run(*server_streams, mcp._mcp_server.create_initialization_options()))
            async with ClientSession(*client_streams) as session:
                await session.initialize()
                result = await session.call_tool("greet", {"name": "World"})
                assert result.content[0].text == "Hello, World!"
```

> The in-memory approach avoids spawning a subprocess and port conflicts in CI, but the private
> import (`_memory`) may move between SDK versions. Pin your `mcp` dependency tightly when using it.

______________________________________________________________________

## Sampling — Asking the Host LLM for Inference

From a tool handler, request the connected client (Claude) to run an inference:

```python
from mcp.types import SamplingMessage, TextContent

@mcp.tool()
async def summarize(text: str, ctx: Context) -> str:
    result = await ctx.session.create_message(
        messages=[
            SamplingMessage(
                role="user",
                content=TextContent(type="text", text=f"Summarize this:\n\n{text}")
            )
        ],
        max_tokens=200
    )
    # result.content is TextContent | ImageContent — guard before accessing .text
    if not isinstance(result.content, TextContent):
        raise ValueError(f"Unexpected sampling response type: {type(result.content)}")
    return result.content.text
```

The host decides whether to approve the request. Use sparingly — not all hosts support sampling,
and it introduces latency and cost that the calling user may not expect.

______________________________________________________________________

## Authentication (OAuth 2.1)

The SDK implements OAuth 2.1 server-side via `mcp.server.auth`. Required only when exposing
the server over HTTP to remote callers.

```python
# Verify class names against your installed version:
# python -c "import mcp.server.auth; print(dir(mcp.server.auth))"
from mcp.server.auth import TokenVerifier, AuthSettings

class MyTokenVerifier(TokenVerifier):
    async def verify_token(self, token: str):
        # validate bearer token, return principal or raise
        ...

mcp = FastMCP(
    "my-server",
    auth=AuthSettings(token_verifier=MyTokenVerifier())
)
```

From v1.27.2, `AccessToken` carries `subject` and `claims`, and sessions are bound to the
authenticated principal.

**For local stdio servers: auth is not needed.** The stdio transport has no network surface —
there is no HTTP request to authenticate.

______________________________________________________________________

## Version Pinning

```toml
# pyproject.toml
[project]
dependencies = [
    "mcp>=1.25,<2"
]
```

**Why**: v2.0.0a1 (alpha, 2026-06-11) ships a breaking `Dispatcher` pipeline that replaces
`ServerSession`. Any code using `ctx.session` directly will require updates. The v1.x branch
is in maintenance mode (critical fixes only). Stable v2 target: **2026-07-27**.

The GitHub `main` branch tracks v2 — for v1 source, check out the `v1.x` branch or reference
a pinned tag.

______________________________________________________________________

## Common Patterns

### Pattern 1 — SQLite server with shared connection

```python
@asynccontextmanager
async def lifespan(server: FastMCP):
    db = sqlite3.connect("data.db")
    db.execute("PRAGMA journal_mode = WAL")
    db.execute("PRAGMA busy_timeout = 5000")
    try:
        yield {"db": db}   # yields a dict — access via ["key"], not .attribute
    finally:
        db.close()

mcp = FastMCP("db-server", lifespan=lifespan)

@mcp.tool()
def query(sql: str, ctx: Context) -> list[dict]:
    db = ctx.request_context.lifespan_context["db"]
    return [dict(r) for r in db.execute(sql).fetchall()]
```

### Pattern 2 — Tool with progress reporting

```python
from pathlib import Path

@mcp.tool()
async def index_files(directory: str, ctx: Context) -> str:
    files = list(Path(directory).glob("**/*.md"))
    for i, path in enumerate(files):
        await ctx.report_progress(i, len(files))
        await ctx.info(f"Indexing {path.name}")
        index_file(path)
    return f"Indexed {len(files)} files"
```

### Pattern 3 — Minimal runnable server

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("hello")

@mcp.tool()
def greet(name: str) -> str:
    """Return a greeting."""
    return f"Hello, {name}!"

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

______________________________________________________________________

## References

- GitHub: github.com/modelcontextprotocol/python-sdk
- PyPI: pypi.org/project/mcp
- MCP Specification: modelcontextprotocol.io
