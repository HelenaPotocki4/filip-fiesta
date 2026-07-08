# TM #87 — KB Lookup and Code Navigation Are Complementary, Not Competing

**Doc Type**: Teachable Moment
**Tags**: task assessment, KB lookup, code navigation, behavioral gate, tool selection, implementation planning, tool categories, MCP tools, description-based routing
**Date Added**: 2026-06-27

______________________________________________________________________

## What Happened

During plan mode for a Knowledge MCP server deep-dive, Explore agents were launched to
investigate the codebase. No KB lookup was performed. The KB had directly relevant articles
covering the exact patterns being planned (retrieval architecture, tool registration patterns,
search architecture overview).

The user had to explicitly prompt KB lookup. Only after that prompt did the relevant articles
surface — and they shaped the plan in concrete ways (e.g., confirming the chunk-level dedup
problem, identifying the established tool description pattern, clarifying the `_rrf_fuse`
signature).

______________________________________________________________________

## Root Cause

`task_assessment.md §Trigger 1` says: "try the matching tool first."

This framing implies **exclusivity** — scan the available tools, find the one that best fits,
use it. When a task looks like code investigation, code navigation tools win and KB lookup is
never selected. The gate fires, the check runs, but only one category of tools surfaces.

The failure: KB lookup and code navigation tools are **not alternatives** — they serve entirely
different questions for the same task.

| Category        | Question it answers                                | Examples                                                                   |
| --------------- | -------------------------------------------------- | -------------------------------------------------------------------------- |
| Code navigation | "Where is X in the code? What calls what?"         | Tools described as: find symbols, navigate references, inspect definitions |
| KB lookup       | "What patterns/pitfalls exist for work like this?" | Tools described as: search articles, retrieve patterns, find knowledge     |

An implementation or design task always has both questions. Picking code navigation tools
answered the "where is it?" question but left the "what do we know about this?" question
unasked.

______________________________________________________________________

## Why "Try the Matching Tool First" Is Insufficient Here

The instruction works well when the task has one natural category. It breaks when two
**orthogonal** tool categories both apply to a single task.

For implementation/design work:

- Code navigation: understand what exists and how it's structured
- KB lookup: surface prior patterns, pitfalls, and solutions before writing new code

These are parallel questions, not competing ones. The gate needs to fire for both — not stop
after the first match.

______________________________________________________________________

## Fix

**In the pre-task assessment gate**: after selecting code navigation tools for code
investigation tasks, explicitly ask: "are there also tools whose descriptions mention searching
or retrieving articles, patterns, or knowledge?" If yes, those apply to a different aspect of
the same task and should also be consulted.

The routing signal is the **tool description**, not a hardcoded name. Any tool described as
"search articles," "retrieve patterns," or "look up knowledge base entries" is a KB-category
tool. Its presence in the available tools list means KB lookup applies to this task.

Both categories run. Neither substitutes for the other.

______________________________________________________________________

## Rule Updated

`.claude/rules/task_assessment.md §Trigger 1` updated with:

> **For implementation and design tasks**: multiple tool categories may apply simultaneously.
> Tools described as "search or retrieve patterns, articles, or knowledge" answer a different
> question than tools described as "find or navigate code symbols, references, or definitions."
> Both categories should be consulted. Running one category does not substitute for the other.
> Read all descriptions — apply any that address a distinct aspect of the task.

______________________________________________________________________

## Why Tool Descriptions Are the Right Signal

This TM does not hardcode tool names. The reason: tool names change, new tools are added, and
the specific name of the KB lookup tool in any given session may differ. What doesn't change is
that KB tools describe themselves in terms of "articles," "patterns," "knowledge," and
"searching the knowledge base."

Reading the description at the moment of tool selection is more reliable than a rule that
names a specific tool. The description IS the routing signal. See TM #81 for the full
rationale behind description-based routing.

______________________________________________________________________

## Related

- `TM_81_MCP_TOOL_DESCRIPTION_ROUTING.md` — description-based routing replaces named-tool rules
- `TM_79_PRE_TASK_ASSESSMENT_GATE.md` — original pre-task gate (superseded by TM #81 revision)
- `.claude/rules/task_assessment.md §Trigger 1` — the active gate with the updated addendum

______________________________________________________________________

## Source

June 2026 — Knowledge MCP deep-dive planning session. KB lookup skipped during plan mode;
user had to prompt. Template version: v2.36.0.

______________________________________________________________________

## Links

- 🔗 Concise: `docs/teachable-moments/TM_87_KB_LOOKUP_COMPLEMENTS_CODE_NAVIGATION_CONCISE.md`
