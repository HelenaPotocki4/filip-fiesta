# AL LSP MCP Server — Complete Reference

**Doc Type**: Dev Tools & MCP
**Tags**: AL LSP, MCP, Business Central, Language Server Protocol, Python Bridge, go-to-definition, find-references, hover, rename, type hierarchy, al launchlspserver, stdio
**Date Added**: 2026-06-14

______________________________________________________________________

The AL LSP MCP Server is a Python bridge that exposes `al launchlspserver` — Microsoft's
AL Language Server Protocol (LSP) server — as 11 MCP tools. It provides deep semantic
code intelligence that the `al-language-server` MCP cannot: go-to-definition, find-all-
references across projects, hover documentation, code completion, rename with cross-project
resolution, type hierarchy, and inlay hints.

______________________________________________________________________

## Why this server exists

`al launchlspserver` speaks LSP 3.17 (JSON-RPC with `Content-Length:` framing) over stdio
— a different protocol from MCP. Claude Code cannot register it directly in `.mcp.json`.
The bridge (`al-lsp-mcp-server/server.py`) solves this by:

1. Running as a standard MCP STDIO server (spawned by Claude Code on demand)
1. Spawning `al launchlspserver` as a child subprocess
1. Translating each MCP tool call into an LSP JSON-RPC request and returning the result

Transport: **stdio** — no background service or port needed. Claude Code spawns the bridge
process when the first `mcp__al-lsp__*` tool is called.

______________________________________________________________________

## How it differs from `al-language-server` MCP

| Feature                 | `al-language-server` MCP                          | `al-lsp` (this server)                 |
| ----------------------- | ------------------------------------------------- | -------------------------------------- |
| Command launched        | `al launchmcpserver`                              | `al launchlspserver` (bridged)         |
| Protocol                | Native MCP                                        | LSP bridged to MCP via Python          |
| Installation            | None — direct `.mcp.json` entry                   | `.\install.ps1` required               |
| Compilation/diagnostics | ✅ `al_compile`, `al_getdiagnostics`              | ❌                                     |
| Build / publish         | ✅ `al_build`, `al_publish`                       | ❌                                     |
| XLIFF translations      | ✅ `al_searchtranslations`, `al_writetranslation` | ❌                                     |
| Go-to-definition        | ❌                                                | ✅ `al_lsp_definition`                 |
| Find-all-references     | ❌                                                | ✅ `al_lsp_references` (cross-project) |
| Hover / type info       | ❌                                                | ✅ `al_lsp_hover`                      |
| Rename (workspace)      | ❌                                                | ✅ `al_lsp_rename`                     |
| Type hierarchy          | ❌                                                | ✅ `al_lsp_type_hierarchy`             |
| Code completion         | ❌                                                | ✅ `al_lsp_completion`                 |
| Inlay hints             | ❌                                                | ✅ `al_lsp_inlay_hints`                |
| CI/CD pipelines         | ✅ (via `alc.exe`)                                | ❌ (Python runtime required)           |

Use **both** in an AL session: `al-language-server` for compilation validation,
`al-lsp` for semantic navigation.

______________________________________________________________________

## Prerequisites

- **Python 3.10+** in PATH

- **`al` (ALTool) ≥ 18.0.x-beta** in PATH — `al launchlspserver` is **NOT present in v17 stable**;
  install or update with the `--prerelease` flag:

  ```powershell
  dotnet tool install --global Microsoft.Dynamics.BusinessCentral.Development.Tools --prerelease
  # or if already installed:
  dotnet tool update --global Microsoft.Dynamics.BusinessCentral.Development.Tools --prerelease
  ```

  > ⚠️ **Windows file lock**: exit Claude Code before running this command — the `al` binary
  > is held open by both MCP server processes (`al-language-server` and the `al-lsp` bridge)
  > for the entire session and cannot be replaced while Claude Code is running. Update silently
  > appears to succeed but the old binary remains on disk until all handles are released.

  Or set `AL_LSP_ALTOOL` env var to the full path if `al` is not on PATH.

- **AL Language extension** (ms-dynamics-smb.al) ≥ 17.0 in VS Code — provides the
  symbol packages that `al launchlspserver` loads at startup.

______________________________________________________________________

## One-time installation

```powershell
cd al-lsp-mcp-server
.\install.ps1
```

The installer:

1. Creates `.venv` with Python 3.10+
1. Installs `mcp[cli]>=1.6.0` via `pip install -e .`
1. Creates the `al-lsp-mcp.exe` entry-point script
1. Verifies FastMCP import succeeds
1. Checks that `al` is in PATH (warns if not found)

______________________________________________________________________

## Registration in `.mcp.json`

After running `install.ps1`, add to `.mcp.json` (`.mcp.json` is gitignored — edit per machine):

```json
"al-lsp": {
  "type": "stdio",
  "command": ".\\al-lsp-mcp-server\\.venv\\Scripts\\al-lsp-mcp.exe",
  "args": [],
  "disabled": false,
  "alwaysAllow": [],
  "env": {
    "AL_LSP_PROJECTS": "C:\\path\\to\\YourALProject",
    "AL_LSP_PACKAGE_CACHE": "",
    "AL_LSP_WORKSPACE_FILE": "",
    "AL_LSP_ALTOOL": "al",
    "AL_LSP_LOG_LEVEL": "Normal"
  }
}
```

Set `disabled: true` until `AL_LSP_PROJECTS` is configured. Restart Claude Code after
editing `.mcp.json`.

______________________________________________________________________

## Environment variables

| Variable                | Default    | Purpose                                                                     |
| ----------------------- | ---------- | --------------------------------------------------------------------------- |
| `AL_LSP_PROJECTS`       | `""`       | Semicolon-separated AL project folder paths                                 |
| `AL_LSP_PACKAGE_CACHE`  | `""`       | Folder with `.app` symbol packages (System.app, BaseApp.app)                |
| `AL_LSP_WORKSPACE_FILE` | `""`       | Path to `.code-workspace` file — its `folders` merge with `AL_LSP_PROJECTS` |
| `AL_LSP_ALTOOL`         | `"al"`     | Full binary path if `al` is not in PATH                                     |
| `AL_LSP_LOG_LEVEL`      | `"Normal"` | LSP verbosity: `Normal` / `Verbose` / `Warning`                             |

Multi-project: separate paths with `;`:

```json
"AL_LSP_PROJECTS": "C:\\App1;C:\\App2;C:\\BaseLib"
```

______________________________________________________________________

## Session startup

Load all 11 tool schemas at the start of any session that uses the AL LSP bridge:

```text
ToolSearch("select:mcp__al-lsp__al_lsp_definition,mcp__al-lsp__al_lsp_references,mcp__al-lsp__al_lsp_hover,mcp__al-lsp__al_lsp_completion,mcp__al-lsp__al_lsp_document_symbols,mcp__al-lsp__al_lsp_workspace_symbols,mcp__al-lsp__al_lsp_rename,mcp__al-lsp__al_lsp_type_hierarchy,mcp__al-lsp__al_lsp_inlay_hints,mcp__al-lsp__al_lsp_status,mcp__al-lsp__al_lsp_restart")
```

The LSP process starts automatically on the first tool call. No manual start needed.

**Example startup call** (replace with your project path and package cache location):

```python
al_lsp_restart(
  projects="C:\\path\\to\\YourALProject",
  package_cache_path="C:\\path\\to\\YourALProject\\.alpackages"
)
```

______________________________________________________________________

## Tool reference

### Navigation tools

| Tool                       | What it does                                                                       | Key parameters                                    |
| -------------------------- | ---------------------------------------------------------------------------------- | ------------------------------------------------- |
| `al_lsp_definition`        | Go-to-definition: locate where a symbol is declared                                | `uri`, `line`, `character`                        |
| `al_lsp_references`        | Find all call sites for a symbol, including cross-project via `internalsVisibleTo` | `uri`, `line`, `character`, `include_declaration` |
| `al_lsp_hover`             | Type info and doc comment for the symbol under the cursor                          | `uri`, `line`, `character`                        |
| `al_lsp_workspace_symbols` | Search symbols by name across the loaded workspace                                 | `query` (empty = all symbols)                     |
| `al_lsp_document_symbols`  | Hierarchical symbol tree for a single file                                         | `uri`                                             |

### Edit-assistance tools

| Tool                    | What it does                                                                                                                  | Key parameters                          |
| ----------------------- | ----------------------------------------------------------------------------------------------------------------------------- | --------------------------------------- |
| `al_lsp_completion`     | Code completion suggestions at cursor position                                                                                | `uri`, `line`, `character`              |
| `al_lsp_inlay_hints`    | Inline type annotations for a line range ⚠️ currently non-functional — AL LSP disables this provider; see Troubleshooting     | `uri`, `start_line`, `end_line`         |
| `al_lsp_rename`         | Rename a symbol across the whole workspace (returns preview, not applied)                                                     | `uri`, `line`, `character`, `new_name`  |
| `al_lsp_type_hierarchy` | Supertypes and subtypes for a type at cursor ⚠️ currently non-functional — AL LSP disables this provider; see Troubleshooting | `uri`, `line`, `character`, `direction` |

### Control tools

| Tool             | What it does                                                       | Key parameters                                     |
| ---------------- | ------------------------------------------------------------------ | -------------------------------------------------- |
| `al_lsp_status`  | Current status of the LSP subprocess                               | —                                                  |
| `al_lsp_restart` | Start or restart the LSP server, optionally with new project paths | `projects`, `package_cache_path`, `workspace_file` |

______________________________________________________________________

## Parameter reference

### `uri`

Accepts either format:

- Absolute Windows path: `C:\YourApp\src\Tables\Customer.al`
- `file://` URI: `file:///C:/YourApp/src/Tables/Customer.al`

The bridge normalises both.

### `line` / `character` / `start_line` / `end_line`

All values are **0-indexed**. VS Code displays 1-indexed line numbers — subtract 1 when
converting from VS Code's status bar.

### `al_lsp_rename` return value

Returns a **WorkspaceEdit** — a dict of `{uri: [TextEdit]}` pairs showing every file and
position that would change. The bridge does **not** apply the edits; show the diff to the
user before deciding to apply.

### `al_lsp_type_hierarchy` `direction`

- `"both"` (default) — returns both `supertypes` and `subtypes`
- `"supertypes"` — interfaces or base types this type implements/extends
- `"subtypes"` — types that implement or extend this type

______________________________________________________________________

## Common workflows

### 1. Trace a symbol through the codebase

```python
al_lsp_restart(projects="C:\\MyApp")
# 1. Find the declaration
al_lsp_definition(uri="C:\\MyApp\\src\\Tables\\SalesLine.al", line=42, character=12)
# → returns {locations: [{uri, range}]}

# 2. Find all usages from the declaration site
al_lsp_references(uri=<declaration_uri>, line=<line>, character=<col>)
# → all call/usage sites, including cross-project
```

### 2. Understand an interface hierarchy

```python
al_lsp_type_hierarchy(
  uri="C:\\MyApp\\src\\Codeunits\\PostingMgr.al",
  line=5, character=30,
  direction="supertypes"
)
# → which interfaces/base objects PostingMgr implements
```

### 3. Discover symbols in a file

```python
al_lsp_document_symbols(uri="C:\\MyApp\\src\\Pages\\CustomerList.al")
# → full tree: page, actions, fields, triggers, local procedures
```

### 4. Safe cross-project rename preview

```python
al_lsp_rename(
  uri="C:\\App1\\src\\Tables\\Item.al",
  line=10, character=5,
  new_name="NewFieldName"
)
# → WorkspaceEdit showing all affected files — review before applying
```

### 5. Check server health mid-session

```python
al_lsp_status()
# → {"status": "running", "pid": 12345, "initialized": true, "projects": [...]}
```

______________________________________________________________________

## What this server is NOT for

| Task                              | Use instead                                                               |
| --------------------------------- | ------------------------------------------------------------------------- |
| AL compilation and error checking | `al-language-server` MCP — `al_compile`, `al_getdiagnostics`              |
| XLIFF translation search/write    | `al-language-server` MCP — `al_searchtranslations`, `al_writetranslation` |
| Build and publish `.app` packages | `al-language-server` MCP — `al_build`, `al_publish`                       |
| Download symbol packages          | `al-language-server` MCP — `al_downloadsymbols`                           |
| CI/CD pipeline compilation        | `alc.exe` directly — no Python runtime in CI                              |
| AL patterns and best practices    | `search_knowledge` MCP                                                    |

______________________________________________________________________

## Troubleshooting — Startup and Configuration

| Symptom                                                  | Cause                                                        | Fix                                                                                     |
| -------------------------------------------------------- | ------------------------------------------------------------ | --------------------------------------------------------------------------------------- |
| `status: not_started` immediately after `al_lsp_restart` | `al` v17 stable — `launchlspserver` subcommand absent        | Exit Claude Code → `dotnet tool update --global ... --prerelease` → restart Claude Code |
| Update runs but LSP still crashes                        | Windows file lock — old binary not replaced                  | Confirm Claude Code was **fully exited** before running the update                      |
| `RuntimeError: No AL project configured`                 | `AL_LSP_PROJECTS` empty; no `al_lsp_restart` call            | Set the env var or call `al_lsp_restart(projects="C:\\...")`                            |
| `asyncio.TimeoutError` on first call                     | Workspace indexing > 60 s for large multi-project workspaces | Wait for `al_lsp_status()` to return `"initialized": true` before navigating            |
| `FileNotFoundError: [Errno 2] al`                        | `al` not in PATH                                             | Set `AL_LSP_ALTOOL` in the env block to the full path of ALTool                         |
| `status: stopped` with non-zero `returncode`             | LSP process crashed (license issue, bad project path)        | Verify `AL_LSP_PROJECTS` exists; call `al_lsp_restart()` to re-launch                   |

## Troubleshooting — Navigation and Features

| Symptom                                                            | Cause                                                                                                                                           | Fix                                                                                                                                              |
| ------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| Empty `locations` from `al_lsp_definition`                         | File outside workspace, or indexing still in progress                                                                                           | Confirm the file's project is in `AL_LSP_PROJECTS`; check `al_lsp_status()`                                                                      |
| Bridge spawns but LSP times out on initialize                      | Workspace too large for 60 s timeout on first start                                                                                             | Reduce the number of projects in `AL_LSP_PROJECTS`; or wait for `al_lsp_status()` to return `"initialized": true` before making navigation calls |
| `al_lsp_completion` returns empty immediately after restart        | AL LSP indexes symbols in background; completions unavailable until indexing finishes (~30–60 s)                                                | Call `al_lsp_status()` and wait for `"initialized": true`, then retry `al_lsp_completion`                                                        |
| `al_lsp_type_hierarchy` / `al_lsp_inlay_hints` always return empty | AL LSP advertises `typeHierarchyProvider: false` and `inlayHintProvider: false` — these features are disabled in the current AL Language Server | Use `al_lsp_references` + `al_lsp_hover` as alternatives; `al_lsp_document_symbols` for file structure                                           |

______________________________________________________________________

## Architecture notes

```text
Claude Code
    │   MCP stdio
    ▼
al-lsp-mcp-server/server.py   (FastMCP, asyncio)
    │   LSP JSON-RPC (Content-Length: N\r\n\r\n{...})
    ▼
al launchlspserver [AL project paths]   (Microsoft ALTool)
    │   symbol packages from .alpackages/
    ▼
AL workspace index   (in-process; survives for the session)
```

The bridge keeps a single `LSPClient` instance alive for the full Claude Code session.
On restart (`al_lsp_restart`), the old subprocess is shutdown-notified (`shutdown` +
`exit`), then a new one is spawned with the updated project list.

______________________________________________________________________

## Related

- `docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md` — compilation, diagnostics, XLIFF, build tools
- `docs/articles/tools/AL_MCP_LSP_IMPLEMENTATION_GUIDE.md` — two-MCP overview and routing table
- `docs/articles/tools/AL_MCP_LSP_IMPLEMENTATION_GUIDE.md §Critical Version Note` — v18.0.x-beta requirement and Windows file lock details
- **Bridge source**: `al-lsp-mcp-server/server.py`
- **Install script**: `al-lsp-mcp-server/install.ps1`
