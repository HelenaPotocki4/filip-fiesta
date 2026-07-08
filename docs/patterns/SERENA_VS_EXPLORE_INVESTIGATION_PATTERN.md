# Serena vs Explore Agents: Investigation Strategy Pattern

**Category**: Tool Usage / Code Investigation
**Applies to**: Any project using Serena MCP + Copilot CLI with explore agents

## The Problem

Serena MCP tools (find_symbol, search_for_pattern, read_file, etc.) share a **single LSP session**.
All calls are **synchronous** — they execute one at a time, sequentially.

Explore agents (via the `task` tool) use grep/glob/view and run in **separate processes**.
Multiple explore agents can run **in parallel**.

Using Serena for multi-file investigations = slow sequential execution.
Using parallel explore agents = 3-5x faster for complex investigations.

## Decision Matrix

| Investigation Scope         | Recommended Tool                  | Reason                                                    |
| --------------------------- | --------------------------------- | --------------------------------------------------------- |
| **1-2 lookups** (same file) | Serena                            | Minimal overhead, precise                                 |
| **Single symbol reference** | Serena `find_referencing_symbols` | LSP-powered, accurate                                     |
| **Quick pattern check**     | Serena `search_for_pattern`       | Single call, fast                                         |
| **3+ lookups across files** | **Explore agents (parallel)**     | Each agent covers a file/area                             |
| **Call chain tracing**      | **Explore agents**                | Can grep + read multiple files simultaneously             |
| **Root cause analysis**     | **2-3 explore agents**            | Divide by area: production code, test code, posting chain |
| **Code editing**            | Serena `replace_content`          | Precise regex replacement                                 |
| **Symbol renaming**         | Serena `rename_symbol`            | LSP-powered refactoring                                   |

## Rule of Thumb

> **"1-2 lookups → Serena. 3+ lookups across files → explore agents in parallel."**

**AL/BC exception**: for AL/BC code, use Serena MCP for all symbol work — including 3+ lookups, call-chain tracing, and root cause analysis — see `.claude/rules/al_bc_serena.md` (Claude Code) / `.github/instructions/al-bc-serena.instructions.md` (Copilot).

## Pattern: Parallel Investigation with Explore Agents

```
# Divide investigation into 2-3 independent areas
task(agent_type='explore', prompt='Investigate Area A: [specific files + questions]')
task(agent_type='explore', prompt='Investigate Area B: [specific files + questions]')
task(agent_type='explore', prompt='Investigate Area C: [specific files + questions]')

# All three run simultaneously
# Total time ≈ max(A, B, C) instead of A + B + C
```

### Example: Debugging a Test Failure

```
# Agent 1: Understand the production code flow
task(agent_type='explore', prompt='Read ReturnPolicy.ValidateDuplicateReturns and trace what it does...')

# Agent 2: Understand the test setup
task(agent_type='explore', prompt='Read ReturnPolicyTest.CreateCreditMemoWithInvoiceRef and trace data flow...')

# Agent 3: Check field definitions and triggers
task(agent_type='explore', prompt='Read RetailLine table fields 42-45, check OnModify trigger...')
```

## When to Still Use Serena

1. **Editing code** — `replace_content` with regex is the best tool for surgical edits
1. **Symbol overview** — `get_symbols_overview` gives a quick file map
1. **Single lookup** — One `search_for_pattern` call is faster than spinning up an agent
1. **Rename refactoring** — `rename_symbol` handles cross-file renames
1. **Memory management** — Serena memories are project-persistent context

## Serena Parameter Quick Reference

| Tool                       | Key Parameter                        | Common Mistake                    |
| -------------------------- | ------------------------------------ | --------------------------------- |
| `find_symbol`              | `name_path_pattern`                  | Using `name_path` → error         |
| `find_referencing_symbols` | `name_path` + `relative_path` (file) | Passing directory → error         |
| `replace_symbol_body`      | `name_path`                          | Using `name_path_pattern` → error |
| `search_for_pattern`       | `substring_pattern`                  | Using `pattern` → error           |
| `replace_content`          | `needle` + `repl` + `mode`           | Forgetting `mode` → error         |

## Anti-Patterns

❌ **10 sequential Serena calls** to trace a call chain across 5 files
→ ✅ Launch 2-3 explore agents, each covering 1-2 files

❌ **Serena find_symbol returning []** then trying again with different names
→ ✅ Use `search_for_pattern` (more reliable for AL) or explore agent

❌ **Waiting for one Serena call** to decide what to search next
→ ✅ Anticipate needed info, batch into parallel explore agents

## Integration with Copilot CLI

Copilot CLI's `task(agent_type='explore')` is safe to parallelize:

- Multiple explore agents can run simultaneously
- Each is stateless — provide complete context in the prompt
- Results are returned when all complete (background mode + notifications)
- Use `mode='background'` to continue other work while agents investigate

Serena tools are available alongside explore agents:

- Use Serena for quick edits WHILE explore agents investigate
- Read explore agent results, then use Serena to make the fix
- Best of both worlds: parallel investigation + precise editing
