# Delegation: Serena Tool Preference in Agent Prompts

**Doc Type**: Knowledge

**Applies to**: Any project using Serena MCP (Language Server Protocol via MCP)

## Problem

When delegating code tasks to sub-agents (via `task()` tool), agents default to basic tools (`grep`, `view`, `edit`) instead of the Serena MCP language server. This results in:

- Less precise code searches (text-based instead of symbol-aware)
- Riskier edits (string matching instead of AST-aware replacement)
- Missed context (no hover info, no reference tracking)

## Solution

Include an explicit **TOOL PREFERENCE** block in every delegation prompt that involves reading or modifying code.

### Template Block (Copy-Paste into Delegation Prompts)

```markdown
## TOOL PREFERENCE (MANDATORY)
Use Serena tools for ALL code operations:
- `serena-read_file` (not `view`) — for reading source files
- `serena-replace_content` (not `edit`) — for modifying source files  
- `serena-find_symbol` / `serena-search_for_pattern` (not `grep`) — for finding code
- `serena-get_symbols_overview` — for understanding file structure
- `serena-find_referencing_symbols` — for finding callers/references

Use grep/glob/view ONLY for:
- Documentation files (.md, .yml, .json)
- Broad text searches across non-code files
- Simple file existence checks
```

### Where to Place It

Put the Serena block **near the top** of the delegation prompt, before the task details. Agents process instructions top-down and are more likely to follow early instructions.

### Example Delegation

```python
task(
    agent_type='developer-agent',
    model='claude-haiku-4.5',
    prompt="""
## TOOL PREFERENCE (MANDATORY)
Use Serena tools for ALL code operations:
- serena-read_file (not view)
- serena-replace_content (not edit)
- serena-find_symbol / serena-search_for_pattern (not grep)

## YOUR TASK
Refactor ErrorInfo patterns in these files:
- Be-Terna Retail/src/Core/Tables/RetailSetupRetBET.Table.al
...
"""
)
```

## Why This Matters

| Aspect        | Without Serena         | With Serena                  |
| ------------- | ---------------------- | ---------------------------- |
| Search        | Text grep (noisy)      | Symbol-aware (precise)       |
| Edit          | String match (fragile) | Regex with context (robust)  |
| Navigation    | Manual file reading    | Symbol overview + references |
| Understanding | Read entire files      | Hover info + signatures      |

## Key Rules

1. **Agents are stateless** — they don't remember project conventions
1. **Instructions can't be added mid-flight** — must be in the original prompt
1. **Explicit > implicit** — name each Serena tool and what it replaces
1. **Spot-check compliance** — verify agents actually used Serena tools

## Related

- TM #40: Delegation Prompts Must Include Serena Tool Instructions
- Serena-First Rule in copilot-instructions.md
- MULTI_APP_BUILD_CHAIN_DELEGATION.md (another delegation pattern)
