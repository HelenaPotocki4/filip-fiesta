# TM #36: Parallel Work While Background Agents Run

**Date**: 2026-03-21
**Category**: Efficiency / Workflow
**Impact**: ~5-10 min saved per delegation cycle

______________________________________________________________________

## Problem

When delegating large tasks to background agents (developer-agent, code-review), the coordinator waits idle for 5-10+ minutes until the agent completes. This wastes time that could be spent on smaller parallel tasks.

## Root Cause

Default mental model: "delegate → wait → review results → continue." No awareness that manual work can proceed concurrently with background agents.

## Solution

Launch agents with `mode="background"`, then immediately start manual work. You'll be automatically notified when agents complete — no polling needed.

**Pattern**:

```
1. Delegate large task → background agent starts
2. Identify smaller independent tasks (fixes, specs, reviews)
3. Implement those yourself while agent runs
4. Agent completes → notification arrives → read results
5. Both workstreams done in ~same elapsed time as one
```

**Example from this session**:

- Background: `tier2-impl-retry` (developer-agent) implementing 3 features (~7 min)
- Background: `codebase-review` (code-review) analyzing codebase (~6 min)
- Manual: Implemented BC27 quality fixes (LockTable, DataClassification, SetLoadFields)
- Result: All 3 workstreams completed in ~7 min total instead of ~20 min sequential

## Rules

✅ **DO**:

- Launch background agents for large/independent work
- Immediately start smaller tasks yourself
- Use `list_agents` to check what's still running
- Use `read_agent` only after completion notification
- Choose tasks that don't conflict (different files/branches)

❌ **DON'T**:

- Wait idle for background agents
- Edit the same files an agent is working on
- Poll agents repeatedly (you get auto-notified)
- Forget to check agent results when notified

## Applicability

**Agnostic** — applies to any project using Copilot CLI background agents.

See: `.github/Agnostic Instructions/PARALLEL_MANUAL_WORK_WITH_BACKGROUND_AGENTS.md`
