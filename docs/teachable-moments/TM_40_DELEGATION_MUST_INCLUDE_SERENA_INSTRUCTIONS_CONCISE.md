# TM #40: Delegation Prompts Must Include Serena Tool Instructions

**Date**: 2026-03-22
**Impact**: Medium (agents use inferior tools, slower, less precise edits)
**Category**: Delegation / Tooling

______________________________________________________________________

## Problem

Delegated agents (developer-agent, haiku, etc.) default to `grep`, `view`, and `edit` for code operations — ignoring the Serena MCP language server that provides symbol-aware search, precise replacements, and structured code navigation.

## Root Cause

Agent delegation prompts didn't include tool preference instructions. Agents have no memory of project conventions — they use whatever tools they know best by default.

## Solution

Every delegation prompt that involves **code reading or editing** must include an explicit Serena tool preference block:

```
## TOOL PREFERENCE (MANDATORY)
Use Serena tools for ALL code operations:
- serena-read_file (not view) — for reading AL source files
- serena-replace_content (not edit) — for modifying AL source files
- serena-find_symbol / serena-search_for_pattern (not grep) — for finding code
- serena-get_symbols_overview — for understanding file structure
- serena-find_referencing_symbols — for finding callers/references

Use grep/glob/view ONLY for:
- Documentation files (.md, .yml, .json)
- Broad text searches across non-code files
- Simple file existence checks
```

## DO's and DON'Ts

**✅ DO:**

- Include Serena block in EVERY delegation prompt that touches code
- Place it near the top of the prompt (agents read top first)
- Be explicit about which Serena tool replaces which default tool
- Test that agents actually use Serena (spot-check their tool calls)

**❌ DON'T:**

- Assume agents know about Serena (they don't — stateless)
- Add Serena instructions after agents are already running (too late)
- Skip the block for "simple" delegations (agents still default to grep)
- Assume agents will figure it out from project configuration

## Pattern

```
❌ WRONG: Delegate task → Agent uses grep+edit → Imprecise edits
✅ CORRECT: Delegate task WITH Serena block → Agent uses Serena → Precise, symbol-aware edits
```

## Cost

- Agents without Serena: slower searches, less precise replacements, potential edit conflicts
- Agents with Serena: symbol-aware navigation, regex-powered replacements, structured understanding
