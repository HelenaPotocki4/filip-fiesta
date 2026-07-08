# MCP Workflow: Operational Guardrails & Configuration

**Date Captured**: 2026-05-24\
**Applies To**: All approved-environment MCP server stacks — VS Code (GitHub Copilot), Copilot CLI, Claude Desktop, Codex CLI, GitHub Codespaces, GitHub Actions\
**Constraint Set**: Approved environments only · Free license · Zero 3rd-party data transfer

### Approved Execution Environments

| Environment                            | Acceptable | Reason                                                       |
| -------------------------------------- | ---------- | ------------------------------------------------------------ |
| Your own machine (local)               | ✅         | You control it entirely                                      |
| GitHub Codespaces                      | ✅         | GitHub-managed infrastructure you operate                    |
| GitHub Actions runners                 | ✅         | GitHub-managed infrastructure you operate                    |
| Third-party cloud APIs (e.g., Upstash) | ❌         | Infrastructure you do not control; data leaves your boundary |

______________________________________________________________________

## ⚡ Quick Summary

This article documents the **execution hierarchy, token efficiency rules, and security guardrails** for operating a 4-server local MCP stack. All four servers in this approved stack run 100% on-machine. No private code, queries, or metadata are transmitted to any external service.

______________________________________________________________________

## Approved Stack — Environment Compatibility

All four servers run in every approved environment with no external network dependencies:

| Server                  | Package                                                  | Local              | Codespaces                  | Actions                            | License    |
| ----------------------- | -------------------------------------------------------- | ------------------ | --------------------------- | ---------------------------------- | ---------- |
| **Serena**              | `oraios/serena` (uv/pip)                                 | ✅                 | ✅ devcontainer HTTP server | ✅ background service step         | MIT        |
| **Code Index MCP**      | `code-index-mcp` (uvx/pip)                               | ✅                 | ✅                          | ✅ Python 3.10+                    | MIT        |
| **Sequential Thinking** | `@modelcontextprotocol/server-sequential-thinking` (npx) | ✅                 | ✅                          | ✅ Node.js 18+                     | MIT        |
| **Playwright MCP**      | `@playwright/mcp` (npx)                                  | ✅ headed/headless | ✅ headless                 | ✅ headless + `playwright install` | Apache 2.0 |

> ⚠️ **Context7 (Upstash) is NOT included.** It routes all documentation queries to `https://mcp.context7.com/mcp` — a private cloud backend. This violates the no-3rd-party-data-transfer constraint. See [Exclusion rationale](#excluded-server-context7) below.

______________________________________________________________________

## Approved `mcp-config.json`

**Global** (`~/.copilot/mcp-config.json`) or **project-level** (`.mcp.json` at repo root — add to `.gitignore` if it contains paths):

```json
{
  "mcpServers": {
    "serena": {
      "type": "http",
      "url": "http://localhost:9121/mcp"
    },
    "code-index": {
      "command": "uvx",
      "args": ["code-index-mcp", "--project-path", "/absolute/path/to/repo"]
    },
    "sequential-thinking": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-sequential-thinking"]
    },
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp@latest", "--headless", "--allowed-origins", "http://localhost:3000;http://localhost:8080"]
    }
  }
}
```

> **Notes**:
>
> - Replace `/absolute/path/to/repo` with your actual project path for `code-index`.
> - The `--allowed-origins` flag on Playwright locks the browser to localhost only — prevents accidental external requests during automated testing.
> - Serena must already be running (`uv run serena --transport streamable-http --port 9121`) before the config is loaded.

### GitHub Actions — Playwright headless setup step

Add this to your workflow before steps that use Playwright MCP:

```yaml
- name: Install Playwright browsers
  run: npx playwright install --with-deps chromium
```

### GitHub Codespaces — `devcontainer.json` prerequisites

```json
{
  "features": {
    "ghcr.io/devcontainers/features/node:1": { "version": "20" },
    "ghcr.io/devcontainers/features/python:1": { "version": "3.12" }
  },
  "postCreateCommand": "pip install uv && uv tool install code-index-mcp"
}
```

Serena start command for Codespaces (add to `postStartCommand` or run manually):

```bash
uv run serena --transport streamable-http --port 9121 &
```

______________________________________________________________________

## Execution Hierarchy (Stage-Based Protocol)

Execute tools in this **exact order** based on the development lifecycle stage. Do not skip stages.

### Stage 1 — Code Discovery & Exploration

**Tools**: Code Index MCP (or Serena)\
**Trigger**: Beginning of any task, before reading any files.

```
Priority order:
1. Serena  → symbol lookup, call-hierarchy navigation, definition jump
2. Code Index MCP → broad multi-language search, glob patterns, fuzzy search
3. Only then → read specific targeted files
```

**Rules**:

- ❌ Do NOT run `cat` on entire directories or read full files >500 lines without a structural query first.
- ❌ Do NOT pass entire dependency/build trees like `node_modules/`, `.git/`, `dist/`, `.venv/`, `bin/`, or `obj/` to any search or indexing tool.
- ✅ Restrict indexing and search operations to `src/` or the active development path only.
- ✅ Use `get_file_summary` (Code Index) or Serena's symbol search to extract only the relevant function/class before loading the full file.
- ✅ For **AL Language (Business Central)**, use **Serena MCP** for **all symbol-level work**; AL has no tree-sitter grammar here, so Code Index should be treated as `.al` text/regex search only.
- ✅ Exception: targeted lookups inside a specific installed package path (for example `node_modules/<pkg>/`) are allowed when researching third-party library APIs.
  - “Targeted” means the query names one specific package path rather than using a package-level wildcard.
  - Targeted example: `node_modules/axios/**/*.d.ts`
  - Not targeted: `node_modules/**/*.d.ts`
  - Never index or search the whole dependency tree.

**Why**: Loading whole files into context for exploration is the #1 source of context window exhaustion. Structural queries return metadata at 5–50× lower token cost than raw file reads.

______________________________________________________________________

### Stage 2 — External Library Research

**Tools**: ~~Context7~~ (excluded) → **Use local alternatives below**\
**Trigger**: When a third-party library call fails or you need current API signatures.

Since Context7 is excluded under the no-3rd-party constraint, use these local-only alternatives:

| Need                            | Local alternative                                                                                                         |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| Current API signatures          | Read the installed package source directly via Code Index MCP (`find_files` → `get_file_summary` on the package's `src/`) |
| README / CHANGELOG of a package | `find_files` for `README.md`, `CHANGELOG.md` inside the package directory                                                 |
| Type definitions                | `search_code_advanced` for `.d.ts` files in `node_modules/<pkg>/` (TypeScript) or the package's stub files                |
| Python docstrings               | Serena symbol lookup directly on the installed package                                                                    |

> **Exception**: If your organization explicitly allows querying external APIs for open-source library docs (and the project has no sensitive code), you may re-enable Context7 for that specific query scope. Document this exception in the project's `docs/` guidelines.

______________________________________________________________________

### Stage 3 — Logical Planning

**Tools**: Sequential Thinking\
**Trigger**: Before modifying any file on disk.

**Required steps**:

1. Call `sequential_thinking` to build a numbered execution roadmap.
1. Identify and list all files that will change.
1. Enumerate potential breaking points (signature changes, import side-effects, schema migrations).
1. Verify dependencies in the correct order (utilities before consumers).
1. Only proceed to Stage 4 once the plan has no unresolved branch points.

**Token efficiency note**: Sequential Thinking operates purely in the reasoning layer — it adds zero raw file content to the context window.

______________________________________________________________________

### Stage 4 — Code Change Execution

**Tools**: Serena (primary editing tool)\
**Trigger**: After Stage 3 plan is complete.

**Rules**:

- ✅ Apply changes file-by-file in the dependency order established in Stage 3.
- ✅ After each file change, refresh the Code Index (call `refresh_index`) if the change adds or renames symbols.
- ❌ Do not batch-write multiple unrelated files in one step — this skips the intermediate verification opportunity.

______________________________________________________________________

### Stage 5 — Runtime Validation

**Tools**: Playwright MCP\
**Trigger**: After all file changes are applied.

**Standard verification sequence**:

```
1. Navigate to http://localhost:<port>
2. Take accessibility snapshot — confirm page loads without errors
3. Interact with the changed feature (click, fill, submit)
4. Check console log output for errors/warnings
5. Confirm expected UI state / redirect / data
```

**Rules**:

- ✅ Use `--headless` for CI-style automated checks; drop `--headless` for visual debugging.
- ✅ Use `--allowed-origins` to restrict browser to localhost only.
- ✅ Capture console errors at `--console-level error` minimum.
- ❌ Do not skip this stage for UI-facing changes, even "minor" ones.

______________________________________________________________________

## Token Optimization Guardrails

### File size limits

| Scenario           | Rule                                                                                                            |
| ------------------ | --------------------------------------------------------------------------------------------------------------- |
| File ≤ 100 lines   | Read directly if already identified as the target                                                               |
| File 100–500 lines | Use `get_file_summary` first; only load the specific function block needed                                      |
| File > 500 lines   | **Never load entirely.** Use Code Index MCP search + Serena symbol navigation to extract only the target symbol |

### Directory exclusion list

**Always exclude these from all search, indexing, and file-read operations**:

```
node_modules/
.git/
dist/
build/
.venv/
venv/
env/
__pycache__/
.mypy_cache/
.pytest_cache/
bin/
obj/
.next/
out/
coverage/
.turbo/
```

Configure Code Index MCP to respect these automatically:

```
The project's .gitignore is respected by default. Verify with get_settings_info.
```

______________________________________________________________________

## Security & Privacy Guardrails

| Rule                                                     | Applies when                                                   |
| -------------------------------------------------------- | -------------------------------------------------------------- |
| Never send private code to any external API              | Always                                                         |
| Use `--allowed-origins` on Playwright                    | Always — prevents browser from reaching external services      |
| Use `--isolated` on Playwright                           | For repeatable automated runs — prevents session state leakage |
| Do not index `.env`, `*.pem`, `*.key`, `secrets.*` files | Always — exclude these file patterns from Code Index MCP       |
| Skip Context7 entirely                                   | When working with proprietary or sensitive code                |
| Do not commit `.mcp.json` with absolute paths            | Use `.gitignore` — paths are machine-specific                  |

______________________________________________________________________

## Excluded Server: Context7

| Attribute                             | Value                                                                                                                                              |
| ------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| Package                               | `@upstash/context7-mcp`                                                                                                                            |
| Execution                             | Hybrid — local/Codespaces wrapper + cloud API at `https://mcp.context7.com/mcp`                                                                    |
| Disqualifying reason                  | All doc queries route to **Upstash's private cloud backend** — this is not your machine, not GitHub infrastructure, not infrastructure you control |
| Confirmed by docs                     | *"The supporting components — API backend, parsing engine, and crawling engine — are private and not part of this repository."* — Context7 README  |
| Can you run it on Codespaces/Actions? | The **wrapper** can run there, but it still phones home to `mcp.context7.com`. The backend is not self-hostable.                                   |
| Privacy risk                          | Library names, query strings, and version requests leave your infrastructure boundary                                                              |
| Local alternative                     | Read installed package source directly via Code Index MCP or Serena                                                                                |
| Re-enable condition                   | Only if the project explicitly permits external API queries for open-source library docs AND no proprietary code is involved in the session        |

______________________________________________________________________

## Complete 5-Stage Workflow Diagram

```
Task received
     │
     ▼
┌─────────────────────────────────────────────┐
│ Stage 1: Discovery                          │
│ Serena → symbol lookup                      │
│ Code Index MCP → broad search / glob        │
│ → identify exactly which files/symbols      │
└─────────────────────┬───────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────┐
│ Stage 2: Library Research (local only)      │
│ Code Index MCP → search installed packages  │
│ Serena → read type stubs / docstrings       │
│ NO external API calls                       │
└─────────────────────┬───────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────┐
│ Stage 3: Logical Planning                   │
│ Sequential Thinking → numbered plan         │
│ → files to change, breaking points,         │
│   dependency order                          │
└─────────────────────┬───────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────┐
│ Stage 4: Code Change                        │
│ Serena → apply edits file-by-file           │
│ Code Index MCP → refresh_index after edits  │
└─────────────────────┬───────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────┐
│ Stage 5: Runtime Validation                 │
│ Playwright MCP → navigate localhost         │
│ → snapshot, interact, check console logs    │
│ → confirm zero regressions                  │
└─────────────────────────────────────────────┘
```

______________________________________________________________________

## Related Knowledge

- [Serena MCP Setup Guide](../articles/tools/SERENA_MCP_COPILOT_CLI_SETUP.md)
- [Sequential Thinking MCP Server](SEQUENTIAL_THINKING_MCP_SERVER.md)
- [Code Index MCP Server](CODE_INDEX_MCP_SERVER.md)
- [Playwright MCP Server](PLAYWRIGHT_MCP_SERVER.md)
- [Copilot Customization Cheat Sheet](COPILOT_CUSTOMIZATION_CHEAT_SHEET.md)
