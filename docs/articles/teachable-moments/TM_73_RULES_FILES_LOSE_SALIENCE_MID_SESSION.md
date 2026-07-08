# TM #73 — Rules Files Lose Salience Mid-Session

**Doc Type**: Teachable Moment
**Tags**: Claude Code, Rules Files, Behavioral SOP, CLAUDE.md, Session Context, MCP Tools, search_knowledge
**Date Added**: 2026-06-16

______________________________________________________________________

## What Happened

The project has `.claude/rules/mcp_tools.md` with an explicit rule: "Search before you think — call `search_knowledge` before forming any substantive response." Despite this, the user had to repeatedly prompt Claude to use the MCP tools mid-session. When prompted, Claude agreed immediately and used them — confirming it knew the tools existed and were useful. It just didn't reach for them by default.

The failure was demonstrated live: during a discussion *about* when to use MCP tools, Claude answered from training data without running `search_knowledge` first.

______________________________________________________________________

## Root Cause

Rules files (`.claude/rules/`) are read at session start and carry some weight, but they lose salience as the conversation progresses. By mid-session the model's first instinct is to start answering directly — it never enters "should I use a tool?" mode. The rule exists but acts as a reminder, not a gate.

Two distinct failure modes:

| Failure             | What was wrong                                                                 |
| ------------------- | ------------------------------------------------------------------------------ |
| **Tool triggering** | The model didn't decide to use any tool at all — it went straight to answering |
| **Tool routing**    | If using a tool, which one? Tool descriptions handle this well                 |

Rules files help with routing (which tool) but not reliably with triggering (whether to use tools at all). Triggering needs a harder gate.

______________________________________________________________________

## Fix

**Behavioral SOPs need a stub in CLAUDE.md, not just a rules file.**

CLAUDE.md is session-anchored — it is read at the start and stays active as context for the entire session. A stub there acts as a persistent gate. The canonical detailed definition lives in `.claude/rules/` (where it belongs), but the triggering instruction must be visible in CLAUDE.md.

The KB-first response loop was encoded as:

- **Canonical** (full 6-step definition with all criteria): `.claude/rules/mcp_tools.md §KB-First Response Loop`
- **Session-start stub** (short, always-visible): `CLAUDE.md §Knowledge-First Response Protocol`
- **Copilot-facing stub**: `.github/copilot-instructions.md §3a`

The stub in CLAUDE.md was placed *before* `## Core Conventions` so it is visible at session start before any other context competes for attention.

______________________________________________________________________

## The KB-First Loop (Encoded Pattern)

```text
Question
  → search_knowledge (always first; offline → §Fallback in mcp_tools.md)
  → fall back to training data / web search if KB empty or result is doubtful
  → sequentialthinking if complex
      → sub-question? → search_knowledge again → fallback → back to sequential
  → delegate to agent if parallelism / specialist needed
  → respond

Response-wide guardrail: max 3 KB lookups total (including step 1).
Every attempted lookup counts. Do not repeat the same query.
```

______________________________________________________________________

## Distinction: Rules vs Metadata

| Mechanism                      | What it handles                          | Reliability                         |
| ------------------------------ | ---------------------------------------- | ----------------------------------- |
| Tool descriptions (docstrings) | Which tool to call once in tool-use mode | Good                                |
| `.claude/rules/` files         | Routing guidance, detailed policy        | Medium — loses salience mid-session |
| `CLAUDE.md` section            | Behavioral gate / SOP                    | High — session-anchored             |

**Rule of thumb**: use `.claude/rules/` for detailed routing and criteria. Use `CLAUDE.md` for any rule that must fire as the *first action* on a class of inputs.

______________________________________________________________________

## Related

- `docs/articles/COMPACTION_STOP_SIGNAL_LOSS.md` — similar pattern: session conversational state (pause/stop) does not survive compaction; must be written to disk
- `docs/articles/STOP_INSTRUCTION_HANDLING.md` — stop signals also require file-based persistence
- `.claude/rules/mcp_tools.md §KB-First Response Loop` — the implemented SOP
- `CLAUDE.md §Knowledge-First Response Protocol` — the session-start stub

______________________________________________________________________

## Source

Observed: 2026-06-16 discussion session.
PR: #286 — KB-first response SOP.

______________________________________________________________________

## Superseded by TM #81

The fix described here (CLAUDE.md stub + mcp_tools.md §KB-First Response Loop) was itself superseded in June 2026 by **TM #81**. The same behavioral inertia problem recurred despite the stub being in place. TM #81 replaced the specific-tool-name approach with a tool-agnostic description-based check anchored in `task_assessment.md`. The KB-First loop and CLAUDE.md SOP section have been removed. This TM remains as a historical record of what was tried.
