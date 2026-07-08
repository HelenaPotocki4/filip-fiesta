"""AL LSP MCP Server — wraps 'al launchlspserver' and exposes LSP capabilities as MCP tools.

Transport: stdio (spawned by Claude Code directly — no background service needed).
Startup: al launchlspserver is spawned on first tool call and lives for the session.
Config:  AL_LSP_PROJECTS, AL_LSP_PACKAGE_CACHE, AL_LSP_WORKSPACE_FILE env vars,
         or pass overrides via al_lsp_restart().
"""

import asyncio
import json
import logging
import os
import pathlib
import sys
from typing import Any, Optional

from mcp.server.fastmcp import FastMCP

# ─── Configuration ───────────────────────────────────────────────────────────

_ALTOOL    = os.environ.get("AL_LSP_ALTOOL", "al")
_PROJECTS  = [p.strip() for p in os.environ.get("AL_LSP_PROJECTS", "").split(";") if p.strip()]
_PKG_CACHE = os.environ.get("AL_LSP_PACKAGE_CACHE", "")
_WS_FILE   = os.environ.get("AL_LSP_WORKSPACE_FILE", "")
_LOG_LEVEL = os.environ.get("AL_LSP_LOG_LEVEL", "Normal")

# ─── Logging (stderr only — stdout is the MCP JSON-RPC stream) ───────────────
# Root logger at WARNING to suppress mcp-library internals; al_lsp_mcp at DEBUG.

logging.basicConfig(
    level=logging.WARNING,
    stream=sys.stderr,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
_log = logging.getLogger("al_lsp_mcp")
_log.setLevel(logging.DEBUG)


# ─── LSP subprocess wrapper ──────────────────────────────────────────────────

class LSPClient:
    """Manages a single 'al launchlspserver' subprocess and speaks LSP 3.17 over its stdio."""

    def __init__(self) -> None:
        self._proc: Optional[asyncio.subprocess.Process] = None
        self._next_id = 0
        self._pending: dict[int, asyncio.Future] = {}
        self._reader: Optional[asyncio.Task] = None
        self._stderr_reader: Optional[asyncio.Task] = None  # B2: stored to prevent GC
        self.initialized = False

    # ── lifecycle ──────────────────────────────────────────────────────────

    async def start(self, projects: list[str], pkg_cache: str, ws_file: str) -> dict:
        """Spawn the LSP server and complete the LSP initialize / initialized handshake."""
        cmd = [_ALTOOL, "launchlspserver"] + projects
        if pkg_cache:
            cmd += ["--packagecachepath", pkg_cache]
        if ws_file:
            cmd += ["--workspacefile", ws_file]
        cmd += ["--loglevel", _LOG_LEVEL]

        _log.info("Spawning: %s", " ".join(cmd))
        self._proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        self._stderr_reader = asyncio.create_task(self._drain_stderr())
        self._reader = asyncio.create_task(self._read_loop())

        root_uri = pathlib.Path(projects[0]).resolve().as_uri() if projects else None
        result = await self._request("initialize", {
            "processId": os.getpid(),
            "rootUri": root_uri,
            "capabilities": {
                "textDocument": {
                    "definition":     {"linkSupport": True},
                    "references":     {},
                    "hover":          {"contentFormat": ["markdown", "plaintext"]},
                    "completion":     {"completionItem": {"documentationFormat": ["markdown"]}},
                    "documentSymbol": {"hierarchicalDocumentSymbolSupport": True},
                    "rename":         {"prepareSupport": True},
                    "typeHierarchy":  {},
                    "inlayHint":      {},
                },
                "workspace": {"symbol": {}},
            },
        })
        await self._notify("initialized", {})
        self.initialized = True
        _log.info("LSP initialized (pid=%d)", self._proc.pid)
        return result or {}

    async def stop(self) -> None:
        if self._proc and self._proc.returncode is None:
            try:
                await asyncio.wait_for(self._request("shutdown", None), timeout=5)
            except Exception:
                pass
            try:
                await self._notify("exit", None)
            except Exception:
                pass
            self._proc.terminate()
            try:
                await asyncio.wait_for(self._proc.wait(), timeout=3)
            except asyncio.TimeoutError:
                self._proc.kill()
        if self._reader:
            self._reader.cancel()
        if self._stderr_reader:
            self._stderr_reader.cancel()
        self.initialized = False

    def is_alive(self) -> bool:
        return self._proc is not None and self._proc.returncode is None

    # ── transport ──────────────────────────────────────────────────────────

    async def _read_loop(self) -> None:
        """Read LSP messages from the server's stdout and dispatch to waiting futures."""
        try:
            while True:
                headers: dict[str, str] = {}
                while True:
                    raw = await self._proc.stdout.readline()
                    if not raw:
                        _log.warning("LSP stdout closed")
                        self._fail_all(RuntimeError("LSP server closed stdout"))
                        return
                    line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
                    if not line:
                        break
                    k, _, v = line.partition(": ")
                    headers[k.lower()] = v.strip()

                length = int(headers.get("content-length", 0))
                if not length:
                    continue

                body = await self._proc.stdout.readexactly(length)
                msg = json.loads(body)

                req_id = msg.get("id")
                if req_id is not None and req_id in self._pending:
                    fut = self._pending.pop(req_id)
                    if not fut.done():
                        if "error" in msg:
                            fut.set_exception(RuntimeError(json.dumps(msg["error"])))
                        else:
                            fut.set_result(msg.get("result"))
                # Notifications (publishDiagnostics, logMessage, etc.) are silently dropped.
        except asyncio.CancelledError:
            self._fail_all(RuntimeError("LSP reader cancelled"))
        except Exception as exc:
            _log.exception("LSP reader error")
            self._fail_all(exc)

    async def _drain_stderr(self) -> None:
        try:
            async for line in self._proc.stderr:
                _log.debug("lsp: %s", line.decode("utf-8", errors="replace").rstrip())
        except Exception:
            pass

    def _fail_all(self, exc: Exception) -> None:
        for fut in self._pending.values():
            if not fut.done():
                fut.set_exception(exc)
        self._pending.clear()

    async def _request(self, method: str, params: Any) -> Any:
        self._next_id += 1
        req_id = self._next_id
        fut: asyncio.Future = asyncio.get_running_loop().create_future()
        self._pending[req_id] = fut
        msg: dict = {"jsonrpc": "2.0", "id": req_id, "method": method}
        if params is not None:
            msg["params"] = params
        try:
            await self._write(msg)
        except Exception:
            self._pending.pop(req_id, None)
            raise
        return await asyncio.wait_for(fut, timeout=60.0)

    async def _notify(self, method: str, params: Any) -> None:
        msg: dict = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        await self._write(msg)

    async def _write(self, msg: dict) -> None:
        body = json.dumps(msg).encode("utf-8")
        header = f"Content-Length: {len(body)}\r\n\r\n".encode("ascii")
        self._proc.stdin.write(header + body)
        await self._proc.stdin.drain()

    # ── LSP methods ────────────────────────────────────────────────────────

    async def definition(self, uri: str, line: int, ch: int) -> Any:
        return await self._request("textDocument/definition",
            {"textDocument": {"uri": uri}, "position": {"line": line, "character": ch}})

    async def references(self, uri: str, line: int, ch: int, include_decl: bool) -> Any:
        return await self._request("textDocument/references", {
            "textDocument": {"uri": uri},
            "position": {"line": line, "character": ch},
            "context": {"includeDeclaration": include_decl},
        })

    async def hover(self, uri: str, line: int, ch: int) -> Any:
        return await self._request("textDocument/hover",
            {"textDocument": {"uri": uri}, "position": {"line": line, "character": ch}})

    async def completion(self, uri: str, line: int, ch: int) -> Any:
        return await self._request("textDocument/completion",
            {"textDocument": {"uri": uri}, "position": {"line": line, "character": ch}})

    async def document_symbols(self, uri: str) -> Any:
        return await self._request("textDocument/documentSymbol",
            {"textDocument": {"uri": uri}})

    async def workspace_symbols(self, query: str) -> Any:
        return await self._request("workspace/symbol", {"query": query})

    async def rename(self, uri: str, line: int, ch: int, new_name: str) -> Any:
        return await self._request("textDocument/rename", {
            "textDocument": {"uri": uri},
            "position": {"line": line, "character": ch},
            "newName": new_name,
        })

    async def prepare_type_hierarchy(self, uri: str, line: int, ch: int) -> Any:
        return await self._request("textDocument/prepareTypeHierarchy",
            {"textDocument": {"uri": uri}, "position": {"line": line, "character": ch}})

    async def type_hierarchy_supertypes(self, item: dict) -> Any:
        return await self._request("typeHierarchy/supertypes", {"item": item})

    async def type_hierarchy_subtypes(self, item: dict) -> Any:
        return await self._request("typeHierarchy/subtypes", {"item": item})

    async def inlay_hints(self, uri: str, start_line: int, end_line: int) -> Any:
        return await self._request("textDocument/inlayHint", {
            "textDocument": {"uri": uri},
            "range": {
                "start": {"line": start_line, "character": 0},
                "end":   {"line": end_line,   "character": 0},
            },
        })


# ─── Singleton LSP client ─────────────────────────────────────────────────────

_lsp: Optional[LSPClient] = None
_lsp_lock: Optional[asyncio.Lock] = None


def _lock() -> asyncio.Lock:
    global _lsp_lock
    if _lsp_lock is None:
        _lsp_lock = asyncio.Lock()
    return _lsp_lock


async def _get_lsp() -> LSPClient:
    """Return the running LSP client, starting a fresh one if needed."""
    global _lsp
    if not _PROJECTS and not _WS_FILE:
        raise RuntimeError(
            "No AL project configured. Call al_lsp_restart(projects='C:\\\\path\\\\to\\\\project') "
            "or set AL_LSP_PROJECTS in the al-lsp env block in .mcp.json."
        )
    async with _lock():
        if _lsp is None or not _lsp.is_alive():
            _lsp = LSPClient()
            await _lsp.start(projects=_PROJECTS, pkg_cache=_PKG_CACHE, ws_file=_WS_FILE)
    return _lsp


def _to_uri(path: str) -> str:
    """Accept a file path or file:// URI and return a canonical file:// URI."""
    if path.startswith("file://"):
        return path
    return pathlib.Path(path).resolve().as_uri()


# ─── MCP server (stdio transport) ────────────────────────────────────────────

mcp = FastMCP("al-lsp")


@mcp.tool()
async def al_lsp_definition(uri: str, line: int, character: int) -> dict:
    """Go to definition for the AL symbol at the given cursor position.

    uri: absolute file path or file:// URI of the AL source file.
    line: 0-indexed line number.
    character: 0-indexed column number.

    Returns {'locations': [...]} — each location has 'uri' and 'range'
    ({start, end} with line/character). Empty list = no definition found."""
    lsp = await _get_lsp()
    result = await lsp.definition(_to_uri(uri), line, character)
    locs = result if isinstance(result, list) else ([result] if result else [])
    return {"locations": locs}


@mcp.tool()
async def al_lsp_references(
    uri: str, line: int, character: int, include_declaration: bool = True
) -> dict:
    """Find all references to the AL symbol at the given cursor position.

    Resolves cross-project references via internalsVisibleTo and
    propagateDependencies — more accurate than al_symbolsearch for call-site
    discovery.

    uri: absolute file path or file:// URI.
    line / character: 0-indexed.
    include_declaration: include the declaration site (default true).

    Returns {'locations': [...]} — each location has 'uri' and 'range'."""
    lsp = await _get_lsp()
    result = await lsp.references(_to_uri(uri), line, character, include_declaration)
    return {"locations": result or []}


@mcp.tool()
async def al_lsp_hover(uri: str, line: int, character: int) -> dict:
    """Get type information and documentation for the AL symbol under the cursor.

    uri: absolute file path or file:// URI.
    line / character: 0-indexed.

    Returns the LSP Hover object — typically {'contents': ..., 'range': ...}.
    'contents' is a MarkupContent ({kind, value}) or a string."""
    lsp = await _get_lsp()
    result = await lsp.hover(_to_uri(uri), line, character)
    return result or {"contents": None}


@mcp.tool()
async def al_lsp_completion(uri: str, line: int, character: int) -> dict:
    """Get code completion suggestions at the given cursor position.

    uri: absolute file path or file:// URI.
    line / character: 0-indexed.

    Returns {'items': [...]} — each item has 'label', 'kind', 'detail', and
    optionally 'documentation'."""
    lsp = await _get_lsp()
    result = await lsp.completion(_to_uri(uri), line, character)
    if isinstance(result, dict):
        items = result.get("items", [])
    else:
        items = result or []
    return {"items": items}


@mcp.tool()
async def al_lsp_document_symbols(uri: str) -> dict:
    """Get the hierarchical symbol tree for an AL source file.

    Returns all named AL objects, procedures, fields, and triggers defined in
    the file, structured as a tree.

    uri: absolute file path or file:// URI.

    Returns {'symbols': [...]} — DocumentSymbol objects with 'name', 'kind',
    'range', 'selectionRange', and nested 'children'."""
    lsp = await _get_lsp()
    result = await lsp.document_symbols(_to_uri(uri))
    return {"symbols": result or []}


@mcp.tool()
async def al_lsp_workspace_symbols(query: str) -> dict:
    """Search for AL symbols by name across the entire loaded workspace.

    query: symbol name or partial name. Empty string returns all symbols.

    Returns {'symbols': [...]} — SymbolInformation with 'name', 'kind',
    'location' (uri + range), and optionally 'containerName'."""
    lsp = await _get_lsp()
    result = await lsp.workspace_symbols(query)
    return {"symbols": result or []}


@mcp.tool()
async def al_lsp_rename(
    uri: str, line: int, character: int, new_name: str
) -> dict:
    """Rename an AL symbol at the cursor position across the entire workspace.

    Resolves all references — including cross-project ones via
    internalsVisibleTo and propagateDependencies.

    uri: absolute file path or file:// URI.
    line / character: 0-indexed.
    new_name: the replacement identifier.

    Returns a WorkspaceEdit — apply its 'changes' (uri → TextEdit[]) to
    complete the rename."""
    lsp = await _get_lsp()
    result = await lsp.rename(_to_uri(uri), line, character, new_name)
    return result or {}


@mcp.tool()
async def al_lsp_type_hierarchy(
    uri: str, line: int, character: int, direction: str = "both"
) -> dict:
    """Get the type hierarchy for the AL type at the cursor position.

    uri: absolute file path or file:// URI.
    line / character: 0-indexed.
    direction: 'supertypes' | 'subtypes' | 'both' (default 'both').

    Returns {'supertypes': [...], 'subtypes': [...]} — TypeHierarchyItem lists."""
    lsp = await _get_lsp()
    items = await lsp.prepare_type_hierarchy(_to_uri(uri), line, character)
    if not items:
        return {"supertypes": [], "subtypes": []}
    item = items[0]
    out: dict = {"supertypes": [], "subtypes": []}
    if direction in ("supertypes", "both"):
        out["supertypes"] = await lsp.type_hierarchy_supertypes(item) or []
    if direction in ("subtypes", "both"):
        out["subtypes"] = await lsp.type_hierarchy_subtypes(item) or []
    return out


@mcp.tool()
async def al_lsp_inlay_hints(uri: str, start_line: int, end_line: int) -> dict:
    """Get inlay hints (inline type annotations) for a range of lines in an AL file.

    uri: absolute file path or file:// URI.
    start_line / end_line: 0-indexed (inclusive start, exclusive end).

    Returns {'hints': [...]} — InlayHint objects with 'position', 'label', 'kind'."""
    lsp = await _get_lsp()
    result = await lsp.inlay_hints(_to_uri(uri), start_line, end_line)
    return {"hints": result or []}


@mcp.tool()
async def al_lsp_status() -> dict:
    """Return the current status of the AL LSP server subprocess.

    Returns a status dict:
      status: 'not_started' | 'running' | 'stopped'
      pid, initialized, projects, altool — when running."""
    # Intentionally reads _lsp without the lock — diagnostic tool, approximate is fine.
    global _lsp
    if _lsp is None:
        return {"status": "not_started"}
    if not _lsp.is_alive():
        rc = _lsp._proc.returncode if _lsp._proc else None
        return {"status": "stopped", "returncode": rc}
    return {
        "status": "running",
        "pid": _lsp._proc.pid,
        "initialized": _lsp.initialized,
        "projects": _PROJECTS,
        "altool": _ALTOOL,
    }


@mcp.tool()
async def al_lsp_restart(
    projects: str = "",
    package_cache_path: str = "",
    workspace_file: str = "",
) -> dict:
    """Start or restart the AL LSP server, optionally with new project settings.

    If called without arguments, uses the current env-var configuration
    (AL_LSP_PROJECTS, AL_LSP_PACKAGE_CACHE, AL_LSP_WORKSPACE_FILE).
    Supplied arguments override those values for the session.

    projects: semicolon-separated AL project folder paths.
    package_cache_path: folder containing .app symbol packages
                        (System.app, BaseApp.app, etc.).
    workspace_file: path to a .code-workspace file whose 'folders' merge with
                    the explicit project list.

    Returns the new server pid and the LSP server's reported capabilities."""
    global _lsp, _PKG_CACHE, _WS_FILE
    if not projects and not workspace_file and not _PROJECTS and not _WS_FILE:
        raise RuntimeError(
            "No AL project configured. Pass projects='C:\\\\path\\\\to\\\\project' "
            "or set AL_LSP_PROJECTS in the al-lsp env block in .mcp.json."
        )
    async with _lock():
        if _lsp is not None:
            await _lsp.stop()
            _lsp = None

        if projects:
            _PROJECTS[:] = [p.strip() for p in projects.split(";") if p.strip()]
        if package_cache_path:
            _PKG_CACHE = package_cache_path
        if workspace_file:
            _WS_FILE = workspace_file

        _lsp = LSPClient()
        result = await _lsp.start(projects=_PROJECTS, pkg_cache=_PKG_CACHE, ws_file=_WS_FILE)

    return {
        "status": "started",
        "pid": _lsp._proc.pid,
        "projects": _PROJECTS,
        "capabilities": result.get("capabilities", {}),
    }


# ─── Entry point ─────────────────────────────────────────────────────────────

def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
