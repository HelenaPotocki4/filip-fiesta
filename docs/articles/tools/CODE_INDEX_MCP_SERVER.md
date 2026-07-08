# Code Index MCP Server

**Doc Type**: Knowledge
**Tags**: Code Index, MCP, Semantic Search, Python, code-index-mcp, PyPI, Repository Indexing, uvx

**Source**: [johnhuang316/code-index-mcp on GitHub](https://github.com/johnhuang316/code-index-mcp)\
**Date Captured**: 2026-05-24\
**Package**: `code-index-mcp` (PyPI)\
**Execution Profile**: 100% Local — runs via `uvx` or `pip`\
**Privacy**: ✅ Complete — code never leaves the local machine\
**License**: MIT (free)\
**No 3rd-party data transfer**: ✅ Uses only local tools (tree-sitter, ripgrep/ugrep/ag/grep)

______________________________________________________________________

## ⚠️ Session Initialization Protocol (REQUIRED)

**`set_project_path` state does NOT persist between Copilot CLI sessions.** Every new session starts uninitialized. Call these two tools before anything else:

```text
1. code-index-set_project_path(<absolute-path-to-repo>)
2. code-index-build_deep_index()
```

Why `build_deep_index` matters:

| After `set_project_path` only | After `+ build_deep_index`                       |
| ----------------------------- | ------------------------------------------------ |
| File paths indexed            | + Full AST parse: classes, methods, call graphs  |
| `search_code_advanced` works  | + `get_symbol_body`, `get_file_summary` unlocked |
| Shallow grep-style search     | + Semantic symbol-level queries                  |
| ~instant                      | + ~30-60 s first run, cached thereafter          |

> If you see a `needs_deep_index` response from any tool — run `build_deep_index` now.

After code changes: call `refresh_index` (or let the file watcher handle it).

**Known quirk on Windows paths with spaces** (e.g., `Be-Terna Retail`):\
`find_files("**/*.al")` may return empty. Use `search_code_advanced(pattern="...", file_pattern="*.al")` instead — confirmed working with 300+ matches.

**See TM #55**: `docs/teachable-moments/TM_55_MCP_TOOLS_NOT_INITIALIZED_CONCISE.md`

______________________________________________________________________

## ⚡ Quick Summary

Code Index MCP bridges the gap between AI models and complex codebases. It builds a **local, persistent symbol index** using tree-sitter AST parsing, then exposes search, analysis, and navigation tools over MCP. The AI never needs to read full file contents to understand the project — it queries the pre-built index instead.

**Synergy with Serena**: Serena does deep LSP-backed symbol navigation and file editing; Code Index MCP adds fast fuzzy/regex search, file-watcher auto-refresh, and broad multi-language coverage (50+ file types) beyond Serena's core languages. They complement rather than duplicate each other.

______________________________________________________________________

## Key Capabilities

| Capability              | Description                                                |
| ----------------------- | ---------------------------------------------------------- |
| Tree-sitter AST parsing | Native syntax parsing for 10 core languages                |
| 50+ file type coverage  | Fallback strategy for all other languages                  |
| Advanced search         | Literal, regex, and fuzzy search via ugrep/ripgrep/ag/grep |
| Deep symbol index       | Classes, methods, imports, complexity metrics              |
| File watcher            | Auto-refreshes index on file changes (cross-platform)      |
| Persistent caching      | Lightning-fast subsequent access after first index build   |

### Languages with full Tree-sitter AST

Python · JavaScript · TypeScript · Java · Kotlin · C# · Go · Rust · Objective-C · Zig

### Also covered (fallback strategy — text/regex only, no AST)

C/C++ · Ruby · PHP · Shell · Swift · Scala · Vue · Svelte · React · HTML · CSS · SQL · JSON · YAML · XML · Markdown · 40+ more

> ⚠️ **AL Language (Business Central)**: AL is NOT in either list. `search_code_advanced` works (text/regex across `.al` files), but `get_symbol_body`, `get_file_summary` symbol extraction, and call-graph traversal do **not** work — they require tree-sitter AST. For AL symbol-level work, always use **Serena MCP** (LSP-backed, AL-aware).

______________________________________________________________________

## Available Tools

### Project Management

| Tool                | Description                                                      |
| ------------------- | ---------------------------------------------------------------- |
| `set_project_path`  | Initialize indexing for a project directory                      |
| `refresh_index`     | Rebuild the shallow file index after file changes                |
| `build_deep_index`  | Generate the full symbol index (required for `get_file_summary`) |
| `get_settings_info` | View current project configuration and status                    |

> Run `build_deep_index` once after `set_project_path` to unlock symbol-level analysis. The default shallow index powers quick file discovery.

### Search & Discovery

| Tool                   | Description                                                                                      |
| ---------------------- | ------------------------------------------------------------------------------------------------ |
| `search_code_advanced` | Literal (default), regex (`regex=True`), or fuzzy search with file pattern filter and pagination |
| `find_files`           | Locate files using glob patterns (e.g., `**/*.py`)                                               |
| `get_file_summary`     | File structure, functions, imports, and complexity (requires deep index)                         |

### Monitoring

| Tool                      | Description                                                       |
| ------------------------- | ----------------------------------------------------------------- |
| `get_file_watcher_status` | Check file watcher status                                         |
| `configure_file_watcher`  | Enable/disable auto-refresh; configure debounce and observer type |

### System & Maintenance

| Tool                    | Description                             |
| ----------------------- | --------------------------------------- |
| `create_temp_directory` | Set up index storage directory          |
| `check_temp_directory`  | Verify storage location and permissions |
| `clear_settings`        | Reset all cached data and config        |
| `refresh_search_tools`  | Re-detect available search tools        |

______________________________________________________________________

## Configuration

### Prerequisites

Python 3.10+ and [`uv`](https://github.com/astral-sh/uv):

```cmd
winget install --id=astral-sh.uv -e
```

### VS Code / Copilot CLI — recommended (uvx, no manual install)

**VS Code** — `.vscode/mcp.json` (do NOT commit — add to `.gitignore`):

```json
{
  "servers": {
    "code-index": {
      "command": "uvx",
      "args": ["code-index-mcp"]
    }
  }
}
```

To pre-initialize the server for a specific repo, append `--project-path`:

```json
{
  "servers": {
    "code-index": {
      "command": "uvx",
      "args": ["code-index-mcp", "--project-path", "/absolute/path/to/your/repo"]
    }
  }
}
```

**Copilot CLI** — `~/.copilot/mcp-config.json`:

```json
{
  "mcpServers": {
    "code-index": {
      "command": "uvx",
      "args": ["code-index-mcp"]
    }
  }
}
```

Run `/mcp reload` inside Copilot CLI after editing.

### Windows — Codex CLI (`~/.codex/config.toml`)

```toml
[mcp_servers.code-index]
type = "stdio"
command = "uvx"
args = ["code-index-mcp"]
env = {
  HOME = "C:\\Users\\<you>",
  APPDATA = "C:\\Users\\<you>\\AppData\\Roaming",
  LOCALAPPDATA = "C:\\Users\\<you>\\AppData\\Local",
  SystemRoot = "C:\\Windows"
}
```

> The `env` block is required on Windows because `uvx` needs standard profile directories. Linux/macOS can omit it.

### Alternative: pip install

```bash
pip install code-index-mcp
```

```json
{
  "mcpServers": {
    "code-index": {
      "command": "code-index-mcp",
      "args": []
    }
  }
}
```

### Local development / contributing

```bash
git clone https://github.com/johnhuang316/code-index-mcp.git
cd code-index-mcp
uv sync
```

Config for local dev:

```json
{
  "mcpServers": {
    "code-index": {
      "command": "uv",
      "args": ["run", "code-index-mcp"]
    }
  }
}
```

Debug with MCP Inspector:

```bash
npx @modelcontextprotocol/inspector uv run code-index-mcp
```

______________________________________________________________________

## Typical Workflow

```text
1. Set the project path to /path/to/repo
2. [optional] Build deep index          ← enables symbol-level analysis
3. Find all TypeScript files in src/components
4. Search for "authentication" functions
5. Get a summary of src/api/userService.ts
```

After code changes: call `refresh_index` (or let the file watcher do it automatically).

______________________________________________________________________

## Relation to Other Tools in This Project

| Tool                        | Role                                                                          |
| --------------------------- | ----------------------------------------------------------------------------- |
| **Serena MCP**              | LSP-backed symbol navigation, file editing, project memory — deep refactoring |
| **Code Index MCP**          | Fast broad search, multi-language coverage, shallow + deep symbol index       |
| **Sequential Thinking MCP** | Structured step-by-step reasoning around the data these tools provide         |
| **Playwright MCP**          | Local browser automation for end-to-end verification after code changes       |

**When to prefer Code Index MCP over Serena search**:

- Searching across 50+ file types not covered by Serena's core LSP
- Fuzzy / regex search across the whole repo without loading full files
- Quickly checking which files match a glob before diving in with Serena

______________________________________________________________________

## Troubleshooting

| Symptom                            | Fix                                                                            |
| ---------------------------------- | ------------------------------------------------------------------------------ |
| Auto-refresh not working           | `pip install watchdog`; or call `refresh_index` manually                       |
| `needs_deep_index` response        | Run `build_deep_index` first                                                   |
| macOS kqueue file descriptor limit | `ulimit -n 10240`; or switch to `"auto"` observer via `configure_file_watcher` |
| Windows `uvx` fails                | Add `env` block with `HOME`, `APPDATA`, `LOCALAPPDATA`, `SystemRoot`           |

______________________________________________________________________

## Related Knowledge

- Serena inter-project memory sync (no article yet)
- [Sequential Thinking MCP Server](../SEQUENTIAL_THINKING_MCP_SERVER.md)
- [Playwright MCP Server](../PLAYWRIGHT_MCP_SERVER.md)
- [GitHub source](https://github.com/johnhuang316/code-index-mcp)
