# Knowledge MCP Server — Copilot CLI Configuration

**Category**: Workaround\
**Doc Type**: Knowledge
**Tags**: MCP, Copilot CLI, knowledge server, configuration\
**Created**: 2026-05-31

______________________________________________________________________

## Problem

The knowledge MCP server (port 9130) is configured in the project's `.mcp.json` but does **not** appear in GitHub Copilot CLI's available tools — even when the server is running and responding.

## Root Cause

Copilot CLI reads MCP server definitions from the **user-level** config file:

```text
~\.copilot\mcp-config.json
```

It does **not** read the project-level `.mcp.json` file (that file is used by Claude Code).

This affects **all** HTTP-type MCP servers. The `sequential-thinking` server works because it's defined with a `command` (stdio transport) in the user-level config.

## Solution

Add the knowledge server entry to `~\.copilot\mcp-config.json`:

```json
{
  "mcpServers": {
    "knowledge": {
      "type": "http",
      "url": "http://127.0.0.1:9130/mcp"
    }
  }
}
```

## Key Insight: Two Config Files

| File                         | Used By     | Transport Support |
| ---------------------------- | ----------- | ----------------- |
| `~\.copilot\mcp-config.json` | Copilot CLI | stdio ✅, http ✅ |
| `<project>\.mcp.json`        | Claude Code | stdio ✅, http ✅ |

Copilot CLI **does** support HTTP MCP servers — the server just needs to be registered in the correct config file.

## Verification

1. Start the knowledge server: `cd knowledge-mcp-server && .\start.ps1`
1. Confirm it responds: `curl http://127.0.0.1:9130/mcp`
1. In Copilot CLI, the `knowledge-*` tools should now appear in available tools

## Prerequisites

- Knowledge MCP server must be running (`start.ps1`)
- Server listens on `http://127.0.0.1:9130/mcp`
- Entry must be in user-level config, not project-level `.mcp.json`

## Related

- [SERENA_MCP_COPILOT_CLI_SETUP.md](tools/SERENA_MCP_COPILOT_CLI_SETUP.md) — Same pattern for Serena
- [KNOWLEDGE_MCP_SERVER.md](tools/KNOWLEDGE_MCP_SERVER.md) — Knowledge server general docs
