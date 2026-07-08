# TM #75 — Behavioral Default vs Specific Rules

**Doc Type**: Teachable Moment
**Tags**: Claude Code, Rules Files, Behavioral SOP, CLAUDE.md, MCP Tools, Agents, Default Work Mode
**Date Added**: 2026-06-16

______________________________________________________________________

## What Happened

The project had specific rules for using MCP tools (KB-first loop in `mcp_tools.md`) and specific conditions for delegating to agents (✅ DELEGATE WHEN / ❌ DO IT YOURSELF WHEN). Despite these rules, the assistant defaulted to inline work — Grep, Read, direct file access, writing code — and only used MCP tools or agents when the user explicitly said "use MCP and agents."

The rules described *how* to use tools once in tool-use mode. Neither file stated the general behavioral default: reach for a tool or agent before doing work yourself.

______________________________________________________________________

## Root Cause

Two distinct failure modes, both present:

| Failure             | What was wrong                                                                                                                                 |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| **No general gate** | The rules said "when using tools, do this" — not "use tools first, always"                                                                     |
| **Opt-in framing**  | The delegation section listed conditions for delegation (✅ DELEGATE WHEN), making delegation feel like a special case rather than the default |

Specific rules tell the model what to do once it has decided to use a tool. They don't create the decision to reach for a tool in the first place. A general behavioral default does.

______________________________________________________________________

## Fix

Add a top-level "Default Work Mode" statement — separate from any specific SOP — that establishes the three-tier hierarchy:

1. MCP tools first (`search_knowledge`, `sequentialthinking`, AL MCP)
1. Agents second (isolation, parallelism, specialist capability)
1. Inline manual work last (Grep, Read, Glob, writing code directly)

This statement belongs in `CLAUDE.md` as a standalone section (not embedded inside a step-by-step loop), so it is visible at session start as an operating principle, not a sub-rule.

The delegation framing in copilot-instructions.md was flipped: instead of "delegate when X conditions hold," it now reads "do it yourself only when" (four narrow exceptions). Default is delegation; exception is inline.

______________________________________________________________________

## The Distinction

| Type                   | Example                                       | Fires when                                     |
| ---------------------- | --------------------------------------------- | ---------------------------------------------- |
| **Specific rule**      | "Use `search_knowledge` before answering"     | Model is already in tool-use mode              |
| **Behavioral default** | "Reach for a tool before doing work yourself" | Model is deciding whether to use a tool at all |

The KB-first loop (TM #73 fix) and this meta-rule (TM #75 fix) address different layers:

- TM #73: WHERE to put a rule so it survives mid-session (CLAUDE.md stub, not just rules file)
- TM #75: WHAT KIND of rule is needed (behavioral default, not just a step-by-step process)

Both are necessary. Neither substitutes for the other.

______________________________________________________________________

## Implementation

**`CLAUDE.md`** — new `## Default Work Mode` section (before KB-SOP):

```markdown
**Use MCP tools first, then delegate to an agent, then do it yourself.**
Inline manual work — Grep, Read, Glob, writing code directly — is the last resort, not the default.
```

**`.claude/rules/mcp_tools.md`** — preamble + step 5 updated:

```markdown
**Default: MCP tools are primary. Inline tools (Grep, Read, Glob) are the fallback, not the starting point.**
```

**`.github/copilot-instructions.md`** — delegation framing flipped from opt-in to default-first.

PR: #292 — template v2.18.0.

______________________________________________________________________

## Related

- `docs/articles/teachable-moments/TM_73_RULES_FILES_LOSE_SALIENCE_MID_SESSION.md` — where to put rules (CLAUDE.md vs rules files)
- `CLAUDE.md §Default Work Mode` — the implemented fix (simplified in v2.24.0)
- `.claude/rules/task_assessment.md §Trigger 1` — the active gate (replaced `mcp_tools.md §KB-First Response Loop`)

______________________________________________________________________

## Source

Observed: 2026-06-16 discussion session.
PR: #292 — Default Work Mode meta-rule (template v2.18.0).

______________________________________________________________________

## Superseded by TM #81

The fix described here (inverting the framing from "tools when conditions hold" to "tools first always") was itself superseded in June 2026 by **TM #81**. The same behavioral inertia recurred. TM #81 replaced the framing-based approach with a tool-agnostic description-based check: at task start, scan available tool descriptions and try the matching one. `CLAUDE.md §Default Work Mode` and `mcp_tools.md §KB-First Response Loop` were both removed. This TM remains as a historical record of what was tried.
