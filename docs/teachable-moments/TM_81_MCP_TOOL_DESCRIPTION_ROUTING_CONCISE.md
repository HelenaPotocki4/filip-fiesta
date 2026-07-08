# TM #81: MCP Tool Selection — Description-Based Routing Replaces Named-Tool Rules (June 2026)

**Doc Type**: Teachable Moment
**Tags**: MCP tools, task assessment, behavioral gate, tool routing, behavioral inertia, search_knowledge, Serena, sequential thinking
**Date Added**: 2026-06-25

## What Happened

From June 16-25, 2026, the "use MCP tools first" rule was restructured three times (TM #73: moved to CLAUDE.md for salience; TM #75: inverted the framing to "tools first"; TM #79: added an enforcement gate) — each fix failed. The gate itself was skipped in a P4 XML pass: 23 files edited via Explore/developer agents, zero KB lookups, zero Serena calls. The user diagnosed it directly: "I see you using grep on code change even if there is Serena for that... It is like you start a job and do not even check if there is anything to help you."

## Root Cause

All three prior fixes assumed better-placed or better-framed text would change behavior. The real failure was behavioral inertia: built-in tools (Grep, Read, Glob) are always loaded with zero friction, while specialized tools (Serena, search_knowledge, sequentialthinking) are deferred and require a conscious choice to load via ToolSearch. The first tool call happens before any rule is consulted, and a broad "trivial" exception let most tasks skip the gate anyway.

## Fix

Replaced the specific-tool-name approach in `.claude/rules/task_assessment.md §Trigger 1` with a tool-agnostic check: scan available tool descriptions at task start, identify any tool designed for the operation, try it first, and use `sequentialthinking` for complex/multi-step work before planning. The trivial exception was narrowed to single-line/typo changes or one-sentence factual answers only. Tool descriptions are self-maintaining and self-updating (a new MCP routes correctly without a rule update), unlike named-tool rules which drift out of date.

## Links

- Full article: `docs/articles/teachable-moments/TM_81_MCP_TOOL_DESCRIPTION_ROUTING.md`
