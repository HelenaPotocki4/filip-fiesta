# TM #73: Rules Files Lose Salience Mid-Session

**Doc Type**: Teachable Moment
**Tags**: Claude Code, Rules Files, Behavioral SOP, CLAUDE.md, Session Context, MCP Tools, search_knowledge
**Date Added**: 2026-06-16

## What Happened

`.claude/rules/mcp_tools.md` had an explicit rule to call `search_knowledge` before forming any
substantive response, yet the user repeatedly had to prompt Claude to use MCP tools mid-session.
When prompted, Claude used them immediately — it knew they existed and were useful, it just
didn't reach for them by default. The failure was demonstrated live: during a discussion about
when to use MCP tools, Claude answered from training data without running `search_knowledge` first.

## Root Cause

Rules files are read at session start and carry weight initially, but lose salience as the
conversation progresses — by mid-session the model's first instinct is to answer directly rather
than enter "should I use a tool?" mode. Rules files handle tool **routing** (which tool to use)
well, but not tool **triggering** (whether to use a tool at all), which needs a harder gate.

## Rule

Behavioral SOPs need a stub in `CLAUDE.md`, not just a rules file. `CLAUDE.md` is session-anchored
— read at start and kept active as context for the whole session — so a stub there acts as a
persistent gate, while the canonical detailed definition stays in `.claude/rules/`. The KB-first
loop was encoded with a canonical version in `mcp_tools.md`, a short session-start stub in
`CLAUDE.md`, and a Copilot-facing stub in `copilot-instructions.md`, placed before other
session-start context.

**Superseded**: This fix (CLAUDE.md stub + KB-First loop) was itself replaced by TM #81, which
uses a tool-agnostic description-based check anchored in `task_assessment.md` after the same
behavioral inertia recurred.

## Links

- Full article: `docs/articles/teachable-moments/TM_73_RULES_FILES_LOSE_SALIENCE_MID_SESSION.md`
