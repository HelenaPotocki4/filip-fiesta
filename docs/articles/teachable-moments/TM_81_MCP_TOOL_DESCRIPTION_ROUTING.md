# TM #81 — MCP Tool Selection: Description-Based Routing Replaces Named-Tool Rules

**Doc Type**: Teachable Moment
**Tags**: MCP tools, task assessment, behavioral gate, tool routing, tool description, behavioral inertia, search_knowledge, Serena, sequential thinking
**Date Added**: 2026-06-25

______________________________________________________________________

## What Happened (The Pattern)

From June 16 to June 25, 2026, the MCP-first behavioral rule was documented and restructured three times. Each iteration diagnosed the problem correctly, added a structural fix, and still failed:

| TM     | Fix attempted                                                    | Result                                                                                             |
| ------ | ---------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| TM #73 | Moved KB-First loop to CLAUDE.md for higher salience             | Failed — faded mid-session                                                                         |
| TM #75 | Inverted framing: "tools first" not "tools when conditions hold" | Failed — same session, skipped immediately                                                         |
| TM #79 | Added enforcement gate (task_assessment.md) at task start        | Failed — gate itself was skipped; P4 XML pass: 23 files edited, zero KB lookups, zero Serena calls |

User feedback: "I think we need to do a complete revision. I see you using grep on code change even if there is Serena for that. It is like you start a job and do not even check if there is anything to help you."

______________________________________________________________________

## Root Cause

**Behavioral inertia, not rule placement.**

Every fix assumed: "if the instruction is in the right place with the right framing, it will be followed." That assumption was wrong.

The actual failure was earlier — before any rule was read. When a task starts, the model reaches for whatever tool is immediately available and familiar. Built-in tools (Grep, Read, Glob) have zero friction: always loaded, no ToolSearch required, always work. Specialized tools (Serena, search_knowledge, sequentialthinking) require a conscious deliberate choice: they appear as deferred tools, need ToolSearch to load, and require knowing what they're for.

The moment the task starts, the brain is already in "do the work" mode. Rules that say "check X before starting" assume there's a moment of deliberation. There isn't — the first tool call is already happening.

Two structural asymmetries made this hard to fix:

| Dimension    | Built-in tools         | Specialized tools                      |
| ------------ | ---------------------- | -------------------------------------- |
| Availability | Always loaded          | Deferred — need ToolSearch             |
| Friction     | Zero — just call them  | Some — must consciously choose to load |
| Trigger      | Natural first instinct | Requires conscious override            |
| Rule needed  | None                   | Must actively resist default           |

The rules tried to create a conscious override through text. Text doesn't override instinct.

______________________________________________________________________

## Why the Previous Fixes Didn't Work

**TM #73 (CLAUDE.md stub)**: The stub appeared at session start and had high salience then. But the failure wasn't at session start — it was mid-task, where CLAUDE.md content had already faded. Moving the instruction to a higher-salience location doesn't help when the actual failure point is the instinctive first tool call, not forgetting the rule.

**TM #75 (framing inversion)**: Changed "use tools when X holds" to "always use tools first." Still a text instruction. The instinct-to-act still arrived before the rule was consulted.

**TM #79 (enforcement gate)**: Added a pre-task check with specific steps: `search_knowledge` → check agent roster → check Serena. The gate fired only if the model decided to run it. With a broad "trivial" exception (< 5 min, self-contained, high confidence, no unknowns), most tasks qualified as trivial and skipped the gate. The gate existed but never intercepted the default path.

**The common failure**: All three assumed better-placed text = changed behavior. None intercepted the actual moment: the first tool selection.

______________________________________________________________________

## The User's Diagnosis

"MCP tools have description metadata that should help."

This pointed to the solution. Every MCP tool has a description that explains exactly what it does. `find_symbol` says it finds a symbol by name across the codebase. `search_knowledge` says it searches KB documents. `sequentialthinking` says it structures multi-step reasoning.

Those descriptions ARE the routing table. No external rule needed. If the model reads the description of available tools before starting work, it knows exactly which one to use — and the routing is automatically correct for any tool, including ones added after the rule was written.

______________________________________________________________________

## The Fix

**Tool-agnostic description-based check**, replacing the specific-tool-name approach.

New `task_assessment.md §Trigger 1`:

1. Scan available specialized tools (deferred tools list in system context)
1. Read their descriptions — identify if any tool is designed for this operation
1. Try the matching tool first; fall back to inline tools only if nothing fits or it doesn't help
1. For complex or multi-step work: use `sequentialthinking` before forming a plan

**Trivial exception tightened**: previously "< 5 min AND self-contained AND high confidence AND no unknowns" — easy to invoke, skipped the gate constantly. Now: single-line/typo changes or direct one-sentence factual answers only. Everything else hits the gate.

**What was removed**:

- `mcp_tools.md §KB-First Response Loop` — the 6-step named-tool loop
- `CLAUDE.md §Knowledge-First Response Protocol` — the session-start stub

**What was kept**:

- `mcp_tools.md §KB Lookup Guardrail` — max 3 KB lookups per response (abuse prevention, not routing)
- `mcp_tools.md §Serena — Active Project` — specific check for wrong-project Serena results
- `mcp_tools.md §Fallback` — offline path when KB server is unreachable

______________________________________________________________________

## Why This Is Different

**Tool-agnostic**: Old approach named `search_knowledge`, `sequentialthinking`, Serena by name. Add a new MCP → update the rule. New approach reads descriptions — any tool self-describes when to use it.

**Self-updating**: A new MCP with a clear description automatically routes correctly. The rule doesn't need updating.

**Anchored to a concrete action**: "Read descriptions" is a specific step that can be done or not done — easier to observe and enforce than "prefer MCP tools." The deferred tools list in the system context is the menu; the descriptions are the labels.

**Narrower exception**: The gate now fires on nearly everything. The only skip condition is truly trivial work.

______________________________________________________________________

## The Distinction: Rules vs Descriptions

| Mechanism              | What it handles                       | Reliability                              |
| ---------------------- | ------------------------------------- | ---------------------------------------- |
| Tool descriptions      | Which tool to call — self-describing  | Excellent — tool author controls it      |
| `.claude/rules/` files | Routing policy — maintained by humans | Medium — manual, can fall out of date    |
| CLAUDE.md sections     | Behavioral gate — session-anchored    | Fades mid-session; three attempts failed |

The insight: tool descriptions are more reliable than rules because they're maintained by the tool author, always up-to-date, and are read exactly at the moment of tool selection.

______________________________________________________________________

## Files Changed

| File                                                       | Change                                                                                            |
| ---------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| `.claude/rules/task_assessment.md`                         | Trigger 1 rewritten: agnostic check; trivial exception narrowed                                   |
| `.claude/rules/mcp_tools.md`                               | KB-First loop removed; guardrail + Serena check + fallback kept                                   |
| `CLAUDE.md`                                                | Default Work Mode simplified; KB-First SOP section removed                                        |
| `.github/copilot-instructions.md`                          | §3a KB-First loop replaced; §2 delegation simplified; dead anchor fixed; Template Version updated |
| `.github/instructions/pre-task-assessment.instructions.md` | Trigger 1 mirrored                                                                                |
| `.claude/AI_INIT.md`                                       | Prominent callout + verification updated                                                          |
| `.claude/AI_UPDATE.md`                                     | Prominent callout + migration checklist + verification updated                                    |
| `docs/instructions/AI_INIT.md`                             | Mirrored                                                                                          |
| `docs/instructions/AI_UPDATE.md`                           | Mirrored                                                                                          |
| `docs/articles/al/AL_CODE_REVIEW_7_ANGLE_METHODOLOGY.md`   | Dead cross-reference updated                                                                      |
| `TM_73_*.md`                                               | Superseded-by note added                                                                          |
| `TM_74_*.md`                                               | Superseded-by note added                                                                          |

______________________________________________________________________

## Verification

Expected behavior after this change:

- Before code navigation → scan tools → Serena (`find_symbol`) if available
- Before knowledge question → scan tools → `search_knowledge` if available
- Before complex planning → scan tools → `sequentialthinking`
- New MCP added → its description automatically routes it correctly
- Trivial exception: only single-line/typo changes skip the gate

Regression test: start a session, ask "find where X is defined." Should reach for Serena, not Grep.

______________________________________________________________________

## Related

- `TM_73_RULES_FILES_LOSE_SALIENCE_MID_SESSION.md` — first attempt (superseded)
- `TM_75_BEHAVIORAL_DEFAULT_VS_SPECIFIC_RULES.md` — second attempt (superseded)
- `TM_79_PRE_TASK_ASSESSMENT_GATE.md` — third attempt (superseded, gate retained but rewritten)
- `TM_74_AI_UPDATE_MID_SESSION_TIMING.md` — related context (still valid for new sessions)
- `.claude/rules/task_assessment.md §Trigger 1` — the active gate

______________________________________________________________________

## Source

User discussion session — 2026-06-25. PR: feat/mcp-tool-description-routing-v2.24.0.
Template version: v2.24.0.
