# AI Agent MCP Behavioral Enforcement Patterns

**Category**: Pattern
**Doc Type**: Pattern
**Date Added**: 2026-07-02\
**Status**: Active\
**Tags**: MCP, behavioral-inertia, task-assessment, CLAUDE.md, hooks, Claude-Code, enforcement, salience, description-routing

______________________________________________________________________

## When to Use

Apply when setting up or extending a Claude Code / GitHub Copilot template project and needing to ensure AI agents actually use MCP tools (search_knowledge, Serena, sequential-thinking) rather than defaulting to inline tools (Grep/Read/Glob). Use this as the design decision reference for MCP enforcement strategy — which enforcement layers to add, in what order, and when Layer C (hooks) is warranted.

______________________________________________________________________

## Overview

AI agents exhibit behavioral inertia toward inline tools even when superior MCP tools are configured and available. This is not a missing-rule problem — text-instruction fixes alone have a documented failure history (TMs #73, #75, #79, #81). The solution is a layered enforcement architecture: a description-based routing gate (Layer A), strategic placement in always-loaded files (Layer B), and mechanical hook enforcement (Layer C, reserved for persistent bypass).

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Inline tools (Grep, Read, Glob) have zero friction. MCP tools require a deliberate, conscious choice that agents consistently fail to make. Even when an MCP tool would produce better results — semantic search over FTS5, LSP-accurate symbol resolution over text search, structured reasoning over ad-hoc tool calls — agents default to inline tools because they are immediately available and require no routing decision.

### When Does This Problem Occur?

- At task start: agent reaches for Grep/Read before scanning available MCP tools
- Mid-session: rules files fade from active context; behavioral gates stop firing
- On new team members: agents starting fresh sessions have no prior-session behavioral conditioning
- Across audiences: Claude Code agents and GitHub Copilot agents both exhibit this pattern but are configured separately

### Impact

- search_knowledge is never called despite containing the exact pattern the agent needs
- Serena is skipped; Grep misses AL event subscriptions bound by string keys
- sequential-thinking is unused; multi-step plans lack structured reasoning
- Three rounds of text-instruction fixes (TMs #73, #75, #79) all failed before the root cause was identified

### Root Cause

Rules files that name specific tools create a routing table that works at session start but loses salience mid-session. The fix cannot be "add more rules" — it must change the behavioral default and make the MCP choice the lowest-friction path.

______________________________________________________________________

## Solution

### Layer A — Description-Based Routing Gate (implemented v2.24.0)

**Rule file**: `.claude/rules/task_assessment.md §Trigger 1`

At task start, the agent scans the deferred tools list, reads the descriptions of available tools, and tries the best-fit tool before reaching for inline tools. Tool descriptions are the routing table — new MCPs self-register automatically when their descriptions are present.

**How it works:**

1. Scan the deferred tools list in system context (or use ToolSearch if not visible)
1. Read descriptions — identify any tool designed for this type of operation
1. Try the matching tool first; fall back to inline tools only if no specialized tool fits
1. For complex or multi-step work, use `sequential-thinking` before forming a plan

**What it addresses**: Failure to consciously select MCP tools at task start.

**Known weakness**: Still relies on the agent deliberately running the gate check. Mid-session context drift can cause the gate to stop firing even when present in rules files.

### Layer B — Two-Audience Salience Placement (implemented v2.49.11)

Layer A gets the agent to select MCP tools at task start. Layer B ensures the routing config remains visible after mid-session context fade and reaches both Claude Code and Copilot agents.

**B1 — CLAUDE.md inline note** (Claude Code, every session)

A one-line Knowledge MCP capability pointer is visible in CLAUDE.md without opening a rules file. CLAUDE.md is loaded into the context window at session start and remains active throughout. Placing the pointer there — rather than only in `.claude/rules/mcp_tools.md` — means it survives mid-session context fade.

**B2 — AI_INIT.md table** (Claude Code, first-run)

MCP capabilities are presented during one-time project initialization, with concrete endpoints delegated to `docs/instructions/AI_INIT.md §Knowledge MCP Server Endpoints`. New developers and new agents see MCP configuration on first run, before they have established any inline-tool habits.

**B3 — Copilot mirror** (GitHub Copilot agents)

`mcp-servers-policy.instructions.md` with `applyTo: "**"` provides the same routing guidance for GitHub Copilot users. The behavioral problem is identical across both agent systems; the configuration mechanism is different (`.github/instructions/` vs `.claude/rules/`).

**What it addresses**: Mid-session salience fade and cross-audience gaps (Claude Code agents vs Copilot agents).

**Resolved trade-off** (template v2.49.26): the four salience surfaces (CLAUDE.md, mcp_tools.md, mcp-servers-policy.instructions.md, AI_INIT.md) previously duplicated the full `knowledge-local`/`knowledge` endpoint-and-preference text, so any MCP endpoint change required a multi-file sweep. This was resolved by separating two concerns: capability routing (which kind of tool — stays in all four surfaces, per Layer B's own design) from deployment/provisioning (which endpoint — a one-time machine-setup fact, never a runtime choice, since exactly one knowledge server is ever registered per machine). The four surfaces now each carry one capability-level line/row with no hostnames; concrete endpoints live in the single `docs/instructions/AI_INIT.md §Knowledge MCP Server Endpoints` section. See `docs/notes/PENDING_NOTES.md` (2026-07-02 entry, resolved) and `TEMPLATE_CHANGELOG.md` v2.49.26.

### Layer C — Claude Code Hooks (not yet implemented)

Layer C provides mechanical enforcement: hooks in `settings.json` auto-invoke an MCP check at session start or before each tool call, eliminating behavioral inertia entirely by removing the conscious-choice requirement.

The GitHub Copilot equivalent is documented in `docs/patterns/COPILOT_HOOKS_PATTERN.md`. The Claude Code side is not yet implemented.

**Sketch of Layer C implementation:**

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|Read|Glob|Grep",
        "hooks": [
          {
            "type": "command",
            "command": "echo 'MCP gate: have you checked available MCP tools for this operation?'"
          }
        ]
      }
    ]
  }
}
```

Or more aggressively, a `UserPromptSubmit` hook that invokes `search_knowledge` at task start before any tool call:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "node .claude/hooks/mcp-gate-check.js"
          }
        ]
      }
    ]
  }
}
```

> ⚠️ `.claude/hooks/mcp-gate-check.js` does not exist — Layer C is not yet implemented. This snippet is a sketch only.

**Trade-offs:**

- Does not require the agent to make a conscious MCP choice
- Adds complexity: hook scripts must be maintained alongside rules files
- Potential for noise: firing on every tool call adds latency
- Requires hook scripts that may behave differently across environments

**Recommendation**: Do not implement Layer C until Layers A and B prove insufficient in production use. A specific pattern of MCP bypass must be observed despite both A and B being active before adding hook complexity.

______________________________________________________________________

## Decision Guide

| Layer                  | Already in template? | Addresses                         | Add when                                                   |
| ---------------------- | -------------------- | --------------------------------- | ---------------------------------------------------------- |
| A — Description gate   | Yes (v2.24.0)        | Conscious routing at task start   | Always — baseline                                          |
| B — Salience placement | Yes (v2.49.11)       | Mid-session fade + cross-audience | Always — layer on top of A                                 |
| C — Hooks              | No                   | Persistent bypass despite A+B     | Only if A+B still show consistent MCP bypass in production |

**Start with A+B** — both are already in this template and active by default. Add C only when observing persistent MCP bypass despite A+B being in place.

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- **Use when**: setting up a new project from this template and wanting to understand the MCP enforcement architecture
- **Use when**: adding a new MCP server and deciding how to surface its routing guidance
- **Use when**: diagnosing why agents consistently use Grep/Read instead of search_knowledge or Serena
- **Use when**: extending MCP enforcement to a new audience (e.g., a new Copilot agent type)
- **Use when**: evaluating whether to add Layer C hooks after observing persistent bypass

### When NOT to Apply This Knowledge

- **Don't use when**: the problem is MCP tool descriptions are ambiguous or overlapping — that is a description quality problem, see `docs/articles/agents/MCP_TOOL_DESCRIPTION_ROUTING_QUALITY_PATTERN.md`
- **Don't use when**: the MCP server is offline or not configured — that is an infrastructure problem, not a behavioral enforcement problem
- **Don't use when**: the agent is selecting the wrong MCP tool (not skipping MCP entirely) — description routing applies, not this pattern

______________________________________________________________________

## Related Knowledge

### Related Articles

- `docs/articles/teachable-moments/TM_81_MCP_TOOL_DESCRIPTION_ROUTING.md` — full incident history (TMs #73/75/79) and root cause analysis: why text-instruction fixes failed and what the description-routing approach resolved
- `docs/articles/teachable-moments/TM_73_RULES_FILES_LOSE_SALIENCE_MID_SESSION.md` — why CLAUDE.md placement (Layer B1) matters; rules files that work at session start can fade mid-session
- `docs/articles/agents/MCP_TOOL_DESCRIPTION_ROUTING_QUALITY_PATTERN.md` — description quality for routing WITHIN an MCP server (distinct problem: agent reaches for MCP but picks the wrong tool)
- `docs/patterns/COPILOT_HOOKS_PATTERN.md` — Copilot-side hooks implementation (Layer C equivalent, Copilot audience)

### Active Rule Files

- `.claude/rules/task_assessment.md` — the active Layer A gate; §Trigger 1 is the pre-task MCP check
- `.claude/rules/mcp_tools.md` — routing table and KB lookup guardrail; Layer B2 complement

______________________________________________________________________

## Version History

| Date       | Version | Changes                                                                                                                                                   | Author            |
| ---------- | ------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------- |
| 2026-07-04 | 1.1     | Layer B2's "Known trade-off" marked resolved (template v2.49.26) — B1/B2 descriptions updated to reflect the capability-line + single-endpoints-doc shape | Claude Sonnet 5   |
| 2026-07-02 | 1.0     | Initial creation — synthesizes Layers A/B decision framework from TMs #73/75/79/81                                                                        | Claude Sonnet 4.6 |
