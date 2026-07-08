# MCP Tool Selection — When and How
# This file is Claude Code only. Copilot agents do not read .claude/rules/.
# Copilot coverage is in copilot-instructions.md §3a and the agent files.

## Task Routing

For task-start tool selection (which specialized tool to use), see `.claude/rules/task_assessment.md §Trigger 1`.

## KB Lookup Guardrail

Max **3 KB lookups per response** total. Every attempted lookup counts — including
zero-result lookups. If the limit is reached, stop searching and respond with what is
available. Do not search the same query twice in one response — skip and use the prior result.

## Available MCPs

| MCP | Purpose |
|-----|---------|
| `knowledge` | KB lookup (patterns, workarounds, teachable moments, HOW_TO guides) — endpoint is machine-specific; see `docs/instructions/AI_INIT.md §Knowledge MCP Server Endpoints` |
| `sequential-thinking` | Structured reasoning before any multi-step plan |
| `serena` | Code navigation — find_symbol, get_symbols_overview; verify active project first (see §Serena below) |
| `al-language-server` | AL/BC projects only — compile, build, diagnostics, XLIFF |
| `al-lsp` | AL/BC projects only — go-to-definition, references, hover, rename |

## Getting tool guidance

Full routing guidance, ToolSearch load lines, prerequisites, and troubleshooting for
each MCP are in its KB article. Retrieve them with:

```
search_knowledge("mcp name")
```

For example: `search_knowledge("AL LSP MCP")` returns `AL_LSP_MCP_SERVER.md` which
contains the full 11-tool ToolSearch load line and routing table.

Direct links to KB articles:
- `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` — Knowledge MCP (5 tools)
- `docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md` — AL Language Server MCP (15 tools)
- `docs/articles/tools/AL_LSP_MCP_SERVER.md` — AL LSP MCP bridge (11 tools)

## Serena — Active Project

Serena is project-scoped. Before using any Serena tool (`find_symbol`, `get_symbols_overview`,
`execute_shell_command`, etc.), verify the active project matches the current working directory:

```
get_current_config   →  check "Active project:" line
```

If it does not match, call `activate_project` with the correct project name before proceeding.
Wrong active project → Serena returns results from the wrong codebase with no error.

Serena MCP tool names are machine-specific (`mcp__serena-<project-name>__*`) — do not
hardcode the full prefix in rules, prompts, or documentation. Reference tools by their
logical name only (e.g. `find_symbol`, `execute_shell_command`).

## Fallback — Knowledge MCP offline

If the Knowledge MCP server is offline, open the KB article directly — each article
contains its own ToolSearch load line:

1. `docs/CONTENT_MAP.md` → navigate to the MCP article link
2. Open the article (Read tool) → copy the ToolSearch load line from the article
3. `docs/articles/INDEX.md` — full flat catalog
4. Grep/Glob for specific filenames
