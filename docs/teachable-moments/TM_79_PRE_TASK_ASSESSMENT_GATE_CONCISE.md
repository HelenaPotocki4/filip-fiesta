# TM #79: Pre-Task Assessment Gate — Enforcement Must Fire at Task Start, Not Just Be Documented (June 2026)

**Doc Type**: Teachable Moment
**Tags**: task assessment, enforcement gate, MCP-first, pre-task check, mid-task escalation
**Date Added**: 2026-06-24

## What Happened

The "MCP tools first, agents second, inline work last" default was documented in CLAUDE.md, `.claude/rules/mcp_tools.md`, and `.github/copilot-instructions.md`, yet was repeatedly violated. In one P4 XML documentation pass, 3 Explore agents and 3 developer agents edited 23 AL files with zero Serena calls and zero KB lookups — the entire MCP-first protocol was skipped even though it was written down in three places.

## Root Cause

A documented behavioral default ("use MCP tools first") only fires once the agent is already in tool-use mode — it never creates the actual moment of decision at task start. There was also no mid-task trigger: tasks assessed as "quick" could grow in complexity with nothing forcing a reassessment.

## Fix

Added a two-trigger enforcement gate: Trigger 1 (pre-task check) — before any non-trivial task, check `search_knowledge`, the agent roster, and Serena (for AL code) before falling back to inline tools. Trigger 2 (mid-task escalation) — if a "quick" task hits unexpected complexity, stop and re-run the pre-task check. Implemented in `.claude/rules/task_assessment.md` and mirrored to `.github/instructions/pre-task-assessment.instructions.md` for symmetry across Claude Code and Copilot. Note: Trigger 1's specific-tool-name approach was later superseded by TM #81's description-based routing; Trigger 2 was retained unchanged.

## Links

- Full article: `docs/articles/teachable-moments/TM_79_PRE_TASK_ASSESSMENT_GATE.md`
