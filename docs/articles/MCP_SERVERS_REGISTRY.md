# MCP Servers Registry

**Doc Type**: Knowledge

Approved MCP servers (zero/low risk only). Any server not on this list is **NOT approved for deployment**.

> **Template note**: Replace the "Active Servers" table below with your project's actual MCP server list. See `SERENA_MULTI_INSTANCE_MAP.md` for the canonical port↔project mapping.

## Active Servers (Already Deployed)

| Server                     | Tool Prefix             | Risk    | Notes                                                          |
| -------------------------- | ----------------------- | ------- | -------------------------------------------------------------- |
| **Sequential Thinking**    | `sequential-thinking-*` | 🟢 Zero | Pure reasoning, no FS/network. Always active.                  |
| **Serena — {{this-repo}}** | `mcp__{{key}}__*`       | 🟢 Zero | Port {{SERENA_PORT}}. Primary code intelligence for this repo. |
| **GitHub MCP**             | `github-mcp-server-*`   | 🟢 Low  | Built into Copilot CLI. OAuth, read-only mode.                 |

> **Authoritative routing**: `docs/articles/SERENA_MULTI_INSTANCE_MAP.md`.

## Approved for Deployment

| Server       | Deployment                              | Risk    | Purpose                                      |
| ------------ | --------------------------------------- | ------- | -------------------------------------------- |
| **Time MCP** | `npx @modelcontextprotocol/server-time` | 🟢 Zero | Time/timezone conversion. No FS, no network. |

### Activating Time MCP

Add to Copilot CLI MCP config (`~/.copilot/mcp-settings.json` or equivalent):

```json
{
  "mcpServers": {
    "time": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-time"]
    }
  }
}
```

Requires Node.js ≥ 18.

## Phase 2 (Development Inspection Tool)

| Tool              | Type                                  | Risk    | Purpose                                                                         |
| ----------------- | ------------------------------------- | ------- | ------------------------------------------------------------------------------- |
| **MCP Inspector** | `npx @modelcontextprotocol/inspector` | 🟢 Zero | Official MCP debug UI: see tool calls, inspect requests/responses, test servers |

**Usage:** Run once per debug session (NOT a persistent server in `mcp.json`):

```bash
npx @modelcontextprotocol/inspector
# Opens web UI at http://localhost:6274
# Then connect to any server you want to inspect (e.g. serena on localhost:9121)
```

**What it shows:** Every tool call made, request/response payloads, server status. Useful for debugging which MCP tools fire and why.

**NOT needed in `mcp.json`** — it's a standalone debug launcher.

______________________________________________________________________

### Rejected Phase 2 Options

| Tool           | Reason Rejected                                                                                                                                       |
| -------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| **MCP Router** | ❌ BLOCKED — requires closed-beta invite/activation code from existing user. Not publicly available. Violates "infrastructure we fully control" rule. |
| **MCPProxy**   | ❌ NOT A REAL TOOL — does not exist as a specific package. Was listed in error.                                                                       |

## Phase 3 (Future — Custom BC MCP)

Build our own BC diagnostic tools (AL compiler, object registry, error catalog).
Framework: `FastAPI-to-MCP` (Python) or `mxcp` — both local, no third-party dependency.

______________________________________________________________________

## REMOVED — Risk Flags

| Server              | Reason                                                   |
| ------------------- | -------------------------------------------------------- |
| **Fetch**           | SSRF — can fetch internal/localhost URLs                 |
| **Filesystem**      | No read-only mode; LLM can delete files                  |
| **Git**             | `--repository` flag not enforced (issue #604, unpatched) |
| **SQLite**          | Archived Apr 2025 — no security patches                  |
| **Puppeteer**       | Deprecated; allows arbitrary JS in browser               |
| **Playwright**      | SSRF surface (same as Puppeteer)                         |
| **MSSQL community** | Unvetted community code, no security audit               |
| **GitLab**          | Archived, unmaintained                                   |
| **Redis**           | Archived; only relevant with existing Redis infra        |

**Do NOT deploy removed servers without a new risk review.**

______________________________________________________________________

## Verification

To check which MCP servers are currently active in Copilot CLI:

```text
/mcp
```

To verify GitHub MCP is in read-only mode, check environment or config for `GITHUB_READ_ONLY=true`.

______________________________________________________________________

*Last updated: 2026-05*
