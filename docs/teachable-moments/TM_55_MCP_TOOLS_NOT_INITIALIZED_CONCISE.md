# TM #55: MCP Tools Not Initialized at Session Start (May 25, 2026) [Preventive]

**Problem**: `code-index` MCP server requires `set_project_path` before ANY tool call. In new sessions this step is silently skipped — all code-index searches return "not configured" errors or empty results. Time is wasted tracing the wrong root cause instead of the missing init call.

**Root Cause**: `code-index-set_project_path` state does **NOT** persist between CLI sessions — every new session starts uninitialized. No startup protocol mandated this step.

**Additional gap**: `sequential-thinking-sequentialthinking` was available but never invoked for multi-step architecture decisions and root cause analysis, defeating its purpose.

______________________________________________________________________

## Rule (Two tools, one startup protocol)

At session start — immediately after Serena init — ALWAYS call in order:

```
1. code-index-set_project_path(<git-root>)   ← required before any other code-index call
2. code-index-build_deep_index()              ← enables symbol-level search (get_symbol_body, get_file_summary)
```

And use `sequential-thinking-sequentialthinking` proactively for:

- Multi-step architecture decisions
- Complex root cause analysis requiring >3 reasoning steps
- Planning that spans multiple sessions

______________________________________________________________________

## What `build_deep_index` adds

| Mode                    | What you get                                                        | Unlocks                                                |
| ----------------------- | ------------------------------------------------------------------- | ------------------------------------------------------ |
| `set_project_path` only | File paths, shallow index                                           | `search_code_advanced`, `find_files`                   |
| + `build_deep_index`    | Full AST parse per file — classes, methods, call graphs, complexity | `get_symbol_body`, `get_file_summary`, semantic search |

Deep index is cached — first run takes ~30-60 s; subsequent sessions reuse it.

______________________________________________________________________

## Known Quirk

`find_files("**/*.al")` may return empty when the path contains spaces (e.g., `Be-Terna Retail`). Use `search_code_advanced(pattern="...", file_pattern="*.al")` instead — confirmed working.

______________________________________________________________________

## Prevention

- Added to `MANDATORY_READ_BEFORE_STARTING.md` Step 5 startup checks
- Guardrail added to `copilot-instructions.md` Serena-First Rule section
- Full guide: `.github/Agnostic Instructions/CODE_INDEX_MCP_SERVER.md`
- Sequential Thinking guide: `.github/Agnostic Instructions/SEQUENTIAL_THINKING_MCP_SERVER.md`
