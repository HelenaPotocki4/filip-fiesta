# TM #75: Behavioral Default vs Specific Rules

**Doc Type**: Teachable Moment
**Tags**: Claude Code, Rules Files, Behavioral SOP, CLAUDE.md, MCP Tools, Agents, Default Work Mode
**Date Added**: 2026-06-16

## What Happened

The project had specific rules for using MCP tools (the KB-first loop) and specific conditions
for delegating to agents (✅ DELEGATE WHEN / ❌ DO IT YOURSELF WHEN). Despite these, the assistant
defaulted to inline work — Grep, Read, direct file access, writing code — and only used MCP tools
or agents when the user explicitly said "use MCP and agents."

## Root Cause

Two failure modes: the rules said "when using tools, do this" rather than "use tools first,
always" (no general gate), and the delegation section listed conditions for delegating
(✅ DELEGATE WHEN), framing delegation as a special case instead of the default (opt-in framing).
Specific rules govern behavior once the model has already decided to use a tool — they don't
create the decision to reach for a tool in the first place.

## Rule

Add a top-level "Default Work Mode" statement, separate from any step-by-step SOP, establishing a
three-tier hierarchy: MCP tools first, agents second, inline manual work (Grep/Read/Glob/writing
code) last. This belongs in `CLAUDE.md` as a standalone section so it reads as an operating
principle at session start. Delegation framing was flipped from "delegate when X holds" to "do it
yourself only when" narrow exceptions apply — default is delegation, exception is inline.

**Superseded**: This framing-inversion fix was itself replaced by TM #81 after the same
behavioral inertia recurred; TM #81 uses a tool-agnostic description-based check instead.

## Links

- Full article: `docs/articles/teachable-moments/TM_75_BEHAVIORAL_DEFAULT_VS_SPECIFIC_RULES.md`
