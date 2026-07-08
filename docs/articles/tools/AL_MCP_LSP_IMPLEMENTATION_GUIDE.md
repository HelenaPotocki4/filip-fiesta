# AL MCP & LSP Implementation Guide

**Doc Type**: Dev Tools & MCP
**Tags**: AL LSP, AL Language Server, MCP, Business Central, al launchlspserver, al launchmcpserver, Python bridge, dotnet tool, v18 beta, file lock, two-MCP
**Category**: Dev Tools & MCP
**Language**: AL
**Date Added**: 2026-06-23
**Status**: Active

______________________________________________________________________

Two separate MCP servers provide AL code intelligence in every AL session. This article
covers how they fit together, the critical v18 beta version requirement, the Windows file
lock constraint, and a routing table for choosing the right MCP per task.

For full setup details see the individual tool references:

- `docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md` — compilation, diagnostics, XLIFF
- `docs/articles/tools/AL_LSP_MCP_SERVER.md` — go-to-def, references, hover, rename

______________________________________________________________________

## Architecture Overview

```text
Claude Code
    │
    ├── mcp__al-language-server__*   (native MCP — Microsoft AL extension)
    │       al launchmcpserver
    │       Compile · diagnostics · symbol search · build · XLIFF
    │
    └── mcp__al-lsp__*               (Python bridge → LSP)
            al-lsp-mcp-server/server.py
            al launchlspserver
            Go-to-def · find-refs · hover · rename · type hierarchy
```

The two servers are **independent processes** started by different mechanisms:

- `al-language-server`: Claude Code spawns `al launchmcpserver` directly (native MCP, no extra install)
- `al-lsp`: Claude Code spawns a Python bridge (`server.py`), which in turn spawns `al launchlspserver`

______________________________________________________________________

## Critical Version Note — `launchlspserver` Requires v18.0.x-beta

`al launchlspserver` **does not exist in the v17.0.x stable `al` tool**. Attempting to use
the AL LSP MCP with v17 installed causes the LSP subprocess to crash immediately on startup:

```text
status: not_started    (after al_lsp_restart — bridge spawns, then crashes)
```

The root cause: the bridge (`server.py`) calls `al launchlspserver` as its child subprocess.
When `al` v17 receives the `launchlspserver` argument, it returns a non-zero exit code with
"unknown command" — the bridge catches the process death as a crash and reports `not_started`.

**Fix**: update to v18.0.x-beta:

```powershell
dotnet tool update --global Microsoft.Dynamics.BusinessCentral.Development.Tools --prerelease
```

As of 2026-05-28, the latest beta is `18.0.37.11445-beta`.

______________________________________________________________________

## File Lock — Why You Must Exit Claude Code Before Updating `al`

When Claude Code is running, the `al` binary is held open by both MCP server processes:

- `al-language-server` (running `al launchmcpserver`)
- `al-lsp` bridge startup attempt (even if it crashes)

On Windows, a locked binary cannot be replaced by `dotnet tool update`. The update appears
to succeed silently but the old binary remains on disk until all handles are closed.

**Correct update procedure:**

```text
1. Exit Claude Code completely (releases all file handles)
2. Run: dotnet tool update --global ... --prerelease
3. Verify: al --version  (should show 18.0.x)
4. Restart Claude Code
5. On first al_lsp_restart() call, the new binary is used
```

______________________________________________________________________

## Why the Version Requirement Is Non-Obvious

Two factors make this a hard-to-diagnose failure:

| Factor                                                                  | Why it misleads                                                                                                                        |
| ----------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| AL extension prerequisites say "AL ext ≥ 17.0" — no mention of v18 beta | Root cause is not obvious; crashes are attributed to Python bridge config, PATH issues, or env vars                                    |
| Binary file lock prevents in-session updates                            | Even after the root cause is identified, the fix requires exiting Claude Code first — the update cannot be applied in the same session |

See `AL_LSP_MCP_SERVER.md §Prerequisites` for the current version requirement.

______________________________________________________________________

## The Two-MCP Routing Table

Use **both** MCPs in every AL coding session:

| Question                           | Use                                        |
| ---------------------------------- | ------------------------------------------ |
| "Are there compilation errors?"    | `al-language-server` → `al_getdiagnostics` |
| "What symbols exist?"              | `al-language-server` → `al_symbolsearch`   |
| "Where is this procedure defined?" | `al-lsp` → `al_lsp_definition`             |
| "Who calls this procedure?"        | `al-lsp` → `al_lsp_references`             |
| "What type is this variable?"      | `al-lsp` → `al_lsp_hover`                  |
| "What implements this interface?"  | `al-lsp` → `al_lsp_type_hierarchy`         |
| "What are the AL best practices?"  | Knowledge MCP → `search_knowledge`         |
| "Navigate and edit the source"     | Serena MCP → `find_symbol`                 |

______________________________________________________________________

## Troubleshooting Quick Reference

| Symptom                                                    | Cause                                     | Fix                                                            |
| ---------------------------------------------------------- | ----------------------------------------- | -------------------------------------------------------------- |
| `al_lsp_restart` returns `status: not_started` immediately | `al` v17 — `launchlspserver` absent       | Exit Claude Code → `dotnet tool update --prerelease` → restart |
| Update appears to succeed but LSP still crashes            | File lock — old binary not replaced       | Confirm Claude Code was fully exited before running update     |
| `al_lsp_workspace_symbols` returns empty after restart     | LSP still indexing (~30 s)                | Call `al_lsp_status()` and wait for `"initialized": true`      |
| `al_getdiagnostics` returns stale errors after file edit   | AL Language Server caches on last compile | Re-run `al_compile` → then `al_getdiagnostics`                 |

______________________________________________________________________

**Related articles**: `docs/articles/tools/AL_LSP_MCP_SERVER.md` · `docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md`
**Version requirement**: `al launchlspserver` requires v18.0.x-beta (not v17 stable) — see `AL_LSP_MCP_SERVER.md §Prerequisites`
