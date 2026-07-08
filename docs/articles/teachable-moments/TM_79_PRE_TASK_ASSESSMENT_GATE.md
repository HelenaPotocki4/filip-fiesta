# TM #79 — Pre-Task Assessment Gate — enforcement gate fires at task start, not just documented defaults

**Doc Type**: Teachable Moment
**Tags**: task assessment, enforcement gate, MCP-first, pre-task check, mid-task escalation
**Date Added**: 2026-06-24

______________________________________________________________________

## What Happened

The project had a "Default Work Mode" rule in CLAUDE.md and `.claude/rules/mcp_tools.md` stating: MCP tools first → agents second → inline work last. The same principle appeared in `.github/copilot-instructions.md` §2.3.3. Despite being documented in three places, it was violated repeatedly:

- **P4 XML documentation pass (2026-06-23)**: 3 Explore agents used for scoping, 3 developer agents for editing 23 AL files. Zero Serena calls, zero KB lookups. The entire MCP-first protocol was skipped.
- **Sessions before TM #75 (2026-06-16)**: agent delegation used the opt-in framing ("DELEGATE WHEN") making delegation feel like a special case rather than the default.

Each violation followed the same pattern: the session started, a task appeared, and inline work (Grep, Read, Edit) began immediately. The behavioral default existed in a file but had no enforcement moment in the flow.

## Root Cause

Two distinct failure modes, both present:

| Failure                 | What was wrong                                                                                  |
| ----------------------- | ----------------------------------------------------------------------------------------------- |
| **No pre-task gate**    | The rule described the right behavior but did not create a moment where the decision was forced |
| **No mid-task trigger** | Tasks assessed as "quick" grew in complexity; there was no signal to stop and reassess          |

TM #75 (2026-06-16) named the first failure: behavioral defaults vs specific rules. This TM names the second: behavioral defaults require an enforcement gate, not just a documented preference.

The distinction:

- **Behavioral default**: "Use MCP tools first" — tells you what to do once you're already doing it
- **Enforcement gate**: "Before starting, run this check" — creates the moment where the decision is made

Without the gate, the behavioral default fires only when the agent is already in tool-use mode. It never fires at task start, which is where the deviation happens.

## Fix

A two-trigger enforcement gate added to both Claude Code and GitHub Copilot:

### Trigger 1: Pre-Task Check (fires at task start)

Before starting any non-trivial task:

1. `search_knowledge` — KB is primary source
1. Check agent roster — is there a specialist? If yes, prefer delegation
1. For AL code — check Serena before Grep/Read/Edit

Non-trivial = anything beyond < 5 min, fully self-contained, high confidence, no unknowns.

### Trigger 2: Mid-Task Escalation (fires when complexity is discovered)

If a task assessed as "quick" hits unexpected complexity (something not understood, unexpected dependencies):
→ STOP. Task is no longer quick. Re-run pre-task check before continuing.

### Implementation

| File                                                                                                           | Change                                                                                   |
| -------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| `.claude/rules/task_assessment.md`                                                                             | New rule — authoritative text for Claude Code                                            |
| `CLAUDE.md`                                                                                                    | Added enforcement reference line to Default Work Mode                                    |
| `.claude/rules/plan_quality_gate.md`                                                                           | Added cross-reference: task_assessment fires first, plan quality gate presupposes it ran |
| `.github/instructions/pre-task-assessment.instructions.md` — New — Copilot-side always-loaded enforcement gate |                                                                                          |

## Why the Gate Must Be Symmetric

Claude Code and GitHub Copilot are separate surfaces for the same project. A rule enforced in only one surface creates inconsistency: the coordinator in Claude Code checks agents/MCPs before acting; the coordinator in Copilot does not (or vice versa). The gate was added to both.

Note: GitHub Copilot does not have a `.github/rules/` folder equivalent to `.claude/rules/`. Rules for Copilot live as `.github/instructions/` files with `applyTo: "**"`. The pre-task check is guardrail #23, delivered via `pre-task-assessment.instructions.md`.

## Scope Distinction

Two scenarios that look similar but are handled differently:

| Scenario                                                 | Handling                                                                 |
| -------------------------------------------------------- | ------------------------------------------------------------------------ |
| "I started editing and hit something I don't understand" | Mid-task escalation trigger — STOP, reassess                             |
| "I grepped and found 15 files need changing"             | MCP-first rule — Serena is the right tool for code changes at this scope |

The mid-task trigger is the new behavior. The scope-explosion case was already covered by the MCP-first rule in `mcp_tools.md`.

## Related

- TM #75 — Behavioral default vs specific rules: *why* a general gate is needed (not just specific SOPs)
- TM #73 — Rules files lose salience mid-session: *where* to put rules so they survive (CLAUDE.md stub, not just rules files)
- TM #80 — Guardrail extraction pattern: *how* to deliver the gate to Copilot via `.github/instructions/` files
- `.claude/rules/task_assessment.md §Trigger 1` — the active gate (agnostic tool-description check, replaced the removed `mcp_tools.md §KB-First Response Loop`; Trigger 1 was rewritten in v2.24.0, Trigger 2 retained)
- `.claude/rules/plan_quality_gate.md` — fires after this gate; presupposes assessment has already run

## Source

Observed: 2026-06-24 — P4 XML documentation pass skipped all MCP tools and Serena (23 AL files edited via Explore + developer agents; zero KB lookups, zero Serena calls).
PR: #304

______________________________________________________________________

## Superseded by TM #81

The enforcement gate added here (Trigger 1: search_knowledge → agent roster → Serena check) was itself superseded in June 2026 by **TM #81**. The specific-tool-name steps were replaced with a tool-agnostic check: scan available tool descriptions at task start, try the matching one first. The `task_assessment.md` file was updated in place — Trigger 2 (mid-task escalation) was kept unchanged. This TM remains as a historical record of the third attempt.
