# TM #87 — KB Lookup and Code Navigation Are Complementary, Not Competing (Concise)

**Doc Type**: Teachable Moment
**Tags**: task assessment, KB lookup, code navigation, behavioral gate, tool selection, implementation planning, MCP tools
**Date Added**: 2026-06-27

## What Happened

During plan mode for a codebase deep-dive, only code navigation tools (Explore agents) were used.
No KB lookup ran. The KB had directly relevant articles covering the exact patterns being planned —
they surfaced only after the user explicitly prompted a lookup.

## Root Cause

`task_assessment.md §Trigger 1` said "try the matching tool first" — implying exclusivity. When
the task looked like code investigation, code navigation won and KB lookup was never selected.
The two categories are **not alternatives**; they answer different questions for the same task.

| Category | Question answered |
|---|---|
| Code navigation | Where is X? What calls what? |
| KB lookup | What patterns/pitfalls exist for work like this? |

## Fix

For implementation and design tasks, both categories apply simultaneously. After selecting code
navigation tools, explicitly ask: "are there also tools described as searching articles, patterns,
or knowledge?" If yes — run those too. Neither substitutes for the other.

`task_assessment.md §Trigger 1` updated with this addendum.

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_87_KB_LOOKUP_COMPLEMENTS_CODE_NAVIGATION.md`
- 🔗 Related: `docs/articles/teachable-moments/TM_81_MCP_TOOL_DESCRIPTION_ROUTING.md` — description-based routing
