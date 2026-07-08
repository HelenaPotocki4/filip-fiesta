# Agnostic: Serena MCP + Copilot CLI Setup (Windows)

**Doc Type**: Knowledge
**Tags**: Serena, MCP, Copilot CLI, Setup, Windows, Configuration, Code Intelligence, Streamable HTTP

**Reusable for any project using Copilot CLI + Serena MCP server.**

> **Scope**: Quick-reference for Copilot CLI + Serena on Windows. For server/remote deployment and auto-start on boot, see [Serena Server Deployment Guide](SERENA_SERVER_DEPLOYMENT_GUIDE.md).

______________________________________________________________________

## What Is Serena?

Serena is an AI coding assistant MCP server providing:

- Symbolic code navigation (find_symbol, get_symbols_overview, find_referencing_symbols)
- File editing tools (replace_content, replace_symbol_body, insert_after_symbol)
- Project memory (write_memory, read_memory)
- Semantic search (search_for_pattern)

______________________________________________________________________

## Installation

### 1. Install `uv`

```cmd
winget install --id=astral-sh.uv -e
```

### 2. Clone Serena Locally

```cmd
git clone --branch v1.5.3 --depth 1 https://github.com/oraios/serena C:\serena
```

> Pin to a release tag (e.g. `v1.5.3`) — update only after reviewing the [release notes](https://github.com/oraios/serena/releases). Alternatively, run directly from PyPI: `uvx --python 3.13 serena start-mcp-server ...`

### 3. Scaffold Project Config (first time only)

```cmd
uv run --directory C:\serena serena init
```

> Creates `.serena/project.yml` in the current project if missing. Check `serena --version` to confirm the installed version.

### 4. Start HTTP MCP Server

```cmd
uv run --directory C:\serena serena start-mcp-server --transport streamable-http --port 9121 --context agent --project "C:\path\to\your\project"
```

> ⚠️ **Do NOT use `--project-from-cwd`** with `uv --directory C:\serena`. The `--directory` flag changes the working directory to `C:\serena`, so `--project-from-cwd` would load Serena's own source code instead of your project. Always use `--project "<path>"` explicitly.

Server is now at: `http://localhost:9121/mcp`

______________________________________________________________________

## Copilot CLI Config

**File**: `~\.copilot\mcp-config.json`

```json
{
  "mcpServers": {
    "serena": {
      "type": "http",
      "url": "http://localhost:9121/mcp"
    }
  }
}
```

Run `/mcp reload` in Copilot CLI after saving.

______________________________________________________________________

## Auto-Start Script (PowerShell)

Use this at every session start to ensure Serena is available:

```powershell
function Start-SerenaIfNeeded {
    # Skip in CI/GitHub Actions — Serena is a local dev tool only
    if ($env:CI -or $env:GITHUB_ACTIONS) {
        Write-Host "⏭️  CI environment — skipping Serena startup"
        return
    }

    $port = 9121
    $serenaDir = "C:\serena"
    $uvPath = "$env:USERPROFILE\.local\bin\uv.exe"

    if (-not (netstat -an | Select-String ":$port ")) {
        if (-not (Test-Path $serenaDir)) {
            Write-Host "📦 Installing Serena..."
            git clone --branch v1.5.3 --depth 1 https://github.com/oraios/serena $serenaDir
        }
        $repo = (git rev-parse --show-toplevel).Replace('/', '\')
        Write-Host "🚀 Starting Serena HTTP MCP on port $port..."
        Start-Process -FilePath $uvPath `
            -ArgumentList "--directory $serenaDir run serena start-mcp-server --transport streamable-http --port $port --context agent --project `"$repo`"" `
            -WindowStyle Hidden
        Start-Sleep -Seconds 3
        Write-Host "✅ Serena started — run /mcp reload in Copilot CLI"
    } else {
        Write-Host "✅ Serena already running on port $port"
    }
}

Start-SerenaIfNeeded
```

______________________________________________________________________

## Transport: Streamable HTTP (MCP 2024-11-05 spec)

Serena's HTTP server uses **Streamable HTTP transport**:

| Method | Endpoint | Purpose                                                              |
| ------ | -------- | -------------------------------------------------------------------- |
| `POST` | `/mcp`   | Client → Server (with `Accept: application/json, text/event-stream`) |
| `GET`  | `/mcp`   | Server → Client SSE stream (with session ID after initialize)        |

**Initialize flow**:

1. `POST /mcp` with `initialize` → server returns `mcp-session-id` header
1. `GET /mcp` with `Mcp-Session-Id: <id>` → opens SSE stream for server-pushed events
1. Subsequent `POST /mcp` with session ID → normal requests

**Test handshake**:

```powershell
$body = '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}'
curl -X POST http://localhost:9121/mcp `
    -H "Content-Type: application/json" `
    -H "Accept: application/json, text/event-stream" `
    -d $body
# Expected: 200 with event: message / data: {...serverInfo...}
```

______________________________________________________________________

## Common Issues

| Symptom                                        | Cause                                               | Fix                                                 |
| ---------------------------------------------- | --------------------------------------------------- | --------------------------------------------------- |
| Serena loads wrong project (e.g., `C:\serena`) | `--project-from-cwd` + `uv --directory` changes CWD | Use `--project "<path>"` explicitly                 |
| "connecting..." forever                        | Wrong `type` (e.g., `"sse"`)                        | Use `"type": "http"`                                |
| `406 Not Acceptable` on GET                    | No session ID                                       | Normal until after initialize                       |
| `400 Bad Request` on GET                       | Wrong Accept header                                 | CLI handles automatically                           |
| Connection closed (stdio)                      | Copilot CLI leading `\n`                            | Switch to HTTP mode — eliminates this               |
| `uv` not found                                 | PATH not inherited                                  | Use full path: `$env:USERPROFILE\.local\bin\uv.exe` |

______________________________________________________________________

## Stdio Mode (Legacy — Not Recommended)

If HTTP is not available, use the Python wrapper approach documented in:
`docs/teachable-moments/TM_23_SERENA_MCP_COPILOT_CLI_NEWLINE_BUG_CONCISE.md`

**Reason HTTP is preferred**: No wrapper needed, no leading-`\n` bug, simpler config.

______________________________________________________________________

## Related

- **Server deployment & auto-start**: [Serena Server Deployment Guide](SERENA_SERVER_DEPLOYMENT_GUIDE.md)
- **TM #23**: Copilot CLI leading newline bug (stdio workaround)
- **Serena docs**: https://oraios.github.io/serena/02-usage/030_clients.html
- **MCP config**: `~\.copilot\mcp-config.json`
