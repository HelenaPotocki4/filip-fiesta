# TM #97: Session Summary Description Does Not Bypass the Pre-Task MCP Gate

**Doc Type**: Teachable Moment
**Tags**: AI Agent Behaviour, MCP, Pre-Task Gate, search_knowledge, Serena, Rule Violation, Workflow Discipline
**Date Added**: 2026-06-28

______________________________________________________________________

## Overview

A task described in the session summary is **not** a fully-specified task. The pre-task MCP
scan gate fires for all non-trivial tasks — including those carried over from a prior session.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Agents skip `search_knowledge` and Serena tool checks when a task is already described in
`SESSION_LOG.md` or a session summary, treating the description as a substitute for the
pre-task assessment gate.

### When Does This Problem Occur?

- User says "continue with NI-X" or "resume [task from summary]"
- Agent recognises the task from context and goes straight to file reads (grep/glob/view)
- No `search_knowledge` call is made; no Serena symbol lookup is made

### Impact

- Known KB patterns are missed — the agent may re-solve a solved problem
- Serena's semantic navigation is bypassed in favour of slower text search
- Rule violation accumulates silently across sessions

______________________________________________________________________

## Solution — Correct Sequence When Resuming a Described Task

### The Rule (Exact)

> A task described in the session summary is not fully specified with exact code.
> The pre-task assessment gate still fires. No exception applies.

The only valid exceptions from `task_assessment.md` are:

- Single-line / typo changes
- Tasks the user has provided with **exact code** inline

"Continue with NI-4" is neither. It triggers the gate.

### Correct Sequence

1. **`search_knowledge`** — query the KB for patterns relevant to the task domain
1. **Serena `find_symbol` / `get_symbols_overview`** — navigate to the files that need changing
1. **Serena `get_diagnostics_for_file`** — check for pre-existing issues before editing
1. Then read/edit files

### What "Fully Specified with Exact Code" Means

✅ User pastes the exact function body to write\
✅ User provides a one-line diff\
❌ Session summary says "add `force=True` parameter to service method"\
❌ Spec says "add Force-Close Shift button to RegisterMonitorScreen"

______________________________________________________________________

## Examples

### Example 1: Violation (what was done)

```text
User: "continue with NI-4"
Agent: git branch --show-current   ← WRONG — file read before MCP scan
Agent: grep for register_command_service.py
Agent: view register_monitor_screen.py
```

Gate never fired. `search_knowledge` never called. Serena never used.

### Example 2: Correct Flow

```text
User: "continue with NI-4"
Agent: search_knowledge("force close register cashier session admin")
Agent: serena find_symbol queue_close_register
Agent: serena get_symbols_overview register_monitor_screen.py
Agent: [now reads/edits files based on semantic understanding]
```

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- ✅ Any time the user says "continue", "resume", "start NI-X", "implement [described task]"
- ✅ Any task referenced by name in SESSION_LOG.md, a checkpoint, or a compaction summary
- ✅ Any task the agent "already knows about" from prior context

### When NOT to Apply This Knowledge

- ❌ Literal one-line typo fix where the user shows the exact line

______________________________________________________________________

## Source

2026-06-28 — GitHub Copilot agent resumed "NI-4" from session summary without running MCP
pre-task scan; went directly to grep/view. Agent wrote this article as part of the violation
response before resuming the task.

Companion rules:

- `.claude/rules/task_assessment.md` — pre-task assessment gate
- `.github/instructions/pre-task-assessment.instructions.md` — Copilot mirror

## Why

Agents skip `search_knowledge` and Serena tool checks when a task is already described in
`SESSION_LOG.md` or a session summary
