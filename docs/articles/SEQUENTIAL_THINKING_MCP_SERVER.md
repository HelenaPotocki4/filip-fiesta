# Sequential Thinking MCP Server

**Doc Type**: Knowledge

**Source**: [modelcontextprotocol/servers — sequentialthinking](https://github.com/modelcontextprotocol/servers/tree/main/src/sequentialthinking)\
**Date Captured**: 2026-05-24\
**Package**: `@modelcontextprotocol/server-sequential-thinking`\
**Applies To**: Claude Desktop, VS Code (GitHub Copilot), Copilot CLI, Codex CLI, any MCP-aware host

______________________________________________________________________

## ⚡ Quick Summary

The Sequential Thinking MCP server exposes a single tool — `sequential_thinking` — that lets an AI model work through complex problems in **explicit, numbered thought steps**, with support for **revisions** and **branching**. Instead of returning a one-shot answer, the model calls the tool repeatedly, one step at a time, allowing it to course-correct as understanding deepens.

______________________________________________________________________

## What It Is

An MCP server implementation that provides a tool for **dynamic and reflective problem-solving** through a structured thinking process.

### Key capabilities

| Capability              | Description                                                                            |
| ----------------------- | -------------------------------------------------------------------------------------- |
| Step-by-step breakdown  | Decomposes complex problems into numbered, manageable thought steps                    |
| Revisions               | A later thought can explicitly revise an earlier one (`isRevision` + `revisesThought`) |
| Branching               | Reasoning can fork from any previous step (`branchFromThought` + `branchId`)           |
| Dynamic scope           | Total expected thoughts can increase mid-run (`needsMoreThoughts`)                     |
| Hypothesis verification | Generate and verify solution candidates across steps                                   |

______________________________________________________________________

## The `sequential_thinking` Tool

### Input fields

| Field               | Type    | Required | Description                                          |
| ------------------- | ------- | -------- | ---------------------------------------------------- |
| `thought`           | string  | ✅       | The text of the current thinking step                |
| `nextThoughtNeeded` | boolean | ✅       | Whether another step is required after this one      |
| `thoughtNumber`     | integer | ✅       | Index of the current thought (1-based)               |
| `totalThoughts`     | integer | ✅       | Estimated total steps needed (can be revised upward) |
| `isRevision`        | boolean | optional | Marks this step as a revision of a previous one      |
| `revisesThought`    | integer | optional | Index of the thought being reconsidered              |
| `branchFromThought` | integer | optional | Thought index where this branch forks off            |
| `branchId`          | string  | optional | Identifier for the new reasoning branch              |
| `needsMoreThoughts` | boolean | optional | Signals that `totalThoughts` should be extended      |

______________________________________________________________________

## When to Use It

Best suited for problems where a single-pass answer is insufficient:

- Breaking down complex problems into ordered steps
- Planning and design tasks with room for revision
- Analysis that may need course correction mid-way
- Problems where the full scope is not clear at the start
- Tasks that require maintaining context across many steps
- Filtering out irrelevant information progressively

### Example prompts that benefit from this tool

```text
Plan a database migration from PostgreSQL 14 to 16, list risks,
and revise the plan if downtime exceeds 5 minutes.
```

```text
Debug why this deployment only fails in production and show your reasoning step by step.
```

```text
Compare three architecture options for a file sync engine and branch
if one assumption turns out to be wrong.
```

> **Note**: You do not call `sequential_thinking` by hand. Connect the server to your MCP host, then ask the model to think through a problem step by step. The host decides when to invoke the tool.

______________________________________________________________________

## How to Tell It Is Working

If your host or inspector shows tool activity, you should see repeated calls to `sequential_thinking` with fields such as `thought`, `thoughtNumber`, `totalThoughts`, and `nextThoughtNeeded`. When reasoning changes course you may also see `isRevision`, `revisesThought`, `branchFromThought`, or `branchId`.

### Quick manual verification

1. Restart / reload the MCP host to reconnect to the server.
1. Confirm `sequential_thinking` appears in the host's MCP tool list or inspector.
1. Ask the host to solve a non-trivial problem step by step.
1. Verify the host invokes the tool **multiple times** rather than returning a one-shot answer.

______________________________________________________________________

## Configuration

### VS Code (GitHub Copilot) — NPX

**Method 1: User-level** (recommended — not committed to git)\
`Ctrl+Shift+P` → `MCP: Open User Configuration`

```json
{
  "servers": {
    "sequential-thinking": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-sequential-thinking"]
    }
  }
}
```

**Windows only** — wrap with `cmd /c`:

```json
{
  "servers": {
    "sequential-thinking": {
      "command": "cmd",
      "args": ["/c", "npx", "-y", "@modelcontextprotocol/server-sequential-thinking"]
    }
  }
}
```

**Method 2: Workspace-level** — `.vscode/mcp.json` (do NOT commit — add to `.gitignore`)\
Same JSON structure as above.

### VS Code — Docker

```json
{
  "servers": {
    "sequential-thinking": {
      "command": "docker",
      "args": ["run", "--rm", "-i", "mcp/sequentialthinking"]
    }
  }
}
```

### Copilot CLI — `~/.copilot/mcp-config.json`

```json
{
  "mcpServers": {
    "sequential-thinking": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-sequential-thinking"]
    }
  }
}
```

After editing, run `/mcp reload` inside Copilot CLI.

### Claude Desktop — `claude_desktop_config.json`

```json
{
  "mcpServers": {
    "sequential-thinking": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-sequential-thinking"]
    }
  }
}
```

### Codex CLI

```bash
codex mcp add sequential-thinking npx -y @modelcontextprotocol/server-sequential-thinking
```

### Docker build (self-hosted)

```bash
docker build -t mcp/sequentialthinking -f src/sequentialthinking/Dockerfile .
```

### Disable thought logging

Set environment variable `DISABLE_THOUGHT_LOGGING=true` to suppress per-step log output.

______________________________________________________________________

## Relation to This Project

This server complements the existing AI tooling stack:

| Tool                        | Role                                                                     |
| --------------------------- | ------------------------------------------------------------------------ |
| **Serena MCP**              | Deep code intelligence — symbol navigation, file editing, project memory |
| **GitHub MCP**              | Repository operations — branches, PRs, files, issues                     |
| **Sequential Thinking MCP** | Structured reasoning — multi-step problem solving, revision, branching   |

Use Sequential Thinking when a task requires careful planning or analysis that benefits from explicit, auditable reasoning steps (e.g., architecture decisions, migration plans, complex debugging).

______________________________________________________________________

## Related Knowledge

- [GitHub Copilot Customization — MCP Servers section](tools/COPILOT_CUSTOMIZATION_CHEAT_SHEET.md)
- [Serena MCP Setup Guide](tools/SERENA_MCP_COPILOT_CLI_SETUP.md)
- [GitHub Copilot Chat — Quick Reference](tools/COPILOT_CHAT_CHEAT_SHEET.md)
- [Official VS Code MCP docs](https://code.visualstudio.com/docs/copilot/customization/mcp-servers)
- [modelcontextprotocol/servers source](https://github.com/modelcontextprotocol/servers/tree/main/src/sequentialthinking)
