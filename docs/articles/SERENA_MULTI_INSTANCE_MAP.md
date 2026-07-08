# Serena Multi-Instance Map — Authoritative Port↔Project↔MCP-Key Reference

**Doc Type**: Knowledge

> **Template note**: This article maps one specific developer's machine. Replace the table and all `{{placeholder}}` values with your own instance map — ports, project names, and paths are machine-specific.

> **Single source of truth** for which Serena instance serves which project across this machine. When any other doc (CLAUDE.md, MCP_SERVERS_REGISTRY, DUAL_SERENA_PARALLEL_PROJECTS) disagrees with this file, **this file wins** — fix the others.

**Last updated**: {{DATE}}

______________________________________________________________________

## The mapping

| MCP key (in `.mcp.json`) | Port       | Serena `Active project` | On-disk project path    | Purpose                                   |
| ------------------------ | ---------- | ----------------------- | ----------------------- | ----------------------------------------- |
| `{{this-repo-key}}`      | {{PORT_1}} | `{{THIS_PROJECT}}`      | `{{PATH_TO_THIS_REPO}}` | **This repo.** Primary code intelligence. |
| `{{other-key-1}}`        | {{PORT_2}} | `{{OTHER_PROJECT_1}}`   | `{{PATH_1}}`            | {{Purpose of instance 1}}.                |
| `{{other-key-2}}`        | {{PORT_3}} | `{{OTHER_PROJECT_2}}`   | `{{PATH_2}}`            | {{Purpose of instance 2}}.                |

______________________________________________________________________

## Tool-call shape

Each MCP key in `.mcp.json` becomes a tool-call prefix: `mcp__<key>__<tool>`.

```text
mcp__{{this-repo-key}}__find_symbol(...)    # this repo
mcp__{{other-key-1}}__read_file(...)        # other project 1
mcp__{{other-key-2}}__search_for_pattern(...)  # other project 2
```

**Rule**: Pick the MCP key whose project matches the code you're inspecting. Never call `activate_project` to "switch" — each Serena instance is permanently bound to its project at startup. Switching would silently break whatever other Claude Code / Copilot session is using that instance.

______________________________________________________________________

## Why one Serena per project

- **No project switching.** Each Serena's LSP is warmed for its specific symbol graph; switching invalidates the cache and (for AL) costs ~25s of re-init.
- **Parallel sessions.** Two Claude Code windows can work on two repos simultaneously without contention.
- **Stable memories.** Serena memories are scoped to the active project. Switching projects on a shared instance would expose the wrong memory set.

The trade-off is one running `serena start-mcp-server` process per project (~150 MB RSS each). On a machine with N instances, memory usage is approximately N × 150 MB.

______________________________________________________________________

## Lifecycle

**Startup** (run once after reboot, or whenever any instance dies):

```powershell
& "{{PATH_TO_SERENA_STARTUP_SCRIPT}}"
```

The script is idempotent — already-running ports are skipped. After it finishes, wait ~20s for AL LSPs to initialize, then **restart Claude Code** so it re-reads `.mcp.json`.

**Verify all instances are up:**

```powershell
{{PORT_1}}, {{PORT_2}}, {{PORT_3}} | ForEach-Object {
    $up = netstat -an | Select-String ":$_ "
    "{0}  {1}" -f $_, $(if ($up) { '✅ LISTENING' } else { '❌ DOWN' })
}
```

**Verify routing from inside Claude Code:** call `mcp__<key>__get_current_config` for each key — the `Active project` field must match the table above.

______________________________________________________________________

## What goes where (when working in *this* repo)

| Task                                        | Use                         |
| ------------------------------------------- | --------------------------- |
| Symbol/file work in this repo               | `mcp__{{this-repo-key}}__*` |
| Cross-checking a pattern in another project | `mcp__{{other-key-1}}__*`   |
| Any other cross-project lookup              | `mcp__{{other-key-2}}__*`   |

**Do not** use `mcp__{{this-repo-key}}__*` to inspect code outside this repo — Serena will return "file not found" or stale cross-project memories.

______________________________________________________________________

## Maintenance

When you add/remove/rename a project in `{{PATH_TO_SERENA_STARTUP_SCRIPT}}`:

1. Update the mapping table at the top of this file.
1. Update `.mcp.json` in every repo that needs the changed instance.
1. Update CLAUDE.md's MCP table in this repo (and others — each repo's CLAUDE.md is independent).
1. Restart Claude Code in each affected session.

The startup script's per-instance comment lines must stay in sync with the `$instances` array — code-and-comment drift here has caused real routing mistakes in the past.

______________________________________________________________________

## Cross-references

- Startup script: `{{PATH_TO_SERENA_STARTUP_SCRIPT}}` (authoritative for port→project mapping)
- This repo's MCP config: `.mcp.json`
- CLAUDE.md MCP table: lives under "MCP Servers — Active for This Project"
- Generic dual-instance pattern: [`DUAL_SERENA_PARALLEL_PROJECTS.md`](tools/DUAL_SERENA_PARALLEL_PROJECTS.md)
- Approved-MCP registry: [`MCP_SERVERS_REGISTRY.md`](MCP_SERVERS_REGISTRY.md)
