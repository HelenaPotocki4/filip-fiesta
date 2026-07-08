# STOP Instruction Handling — Agnostic Guide

**Doc Type**: Knowledge

**Applies to**: Any AI-assisted workflow using LLM-based agents (Claude, GPT, etc.)

______________________________________________________________________

## The Problem

When a user says "stop", "pause", or "halt", the agent may continue working. This is not a configuration error — it is caused by permanent architectural constraints of LLMs.

### Three Root Causes

1. **No real-time interrupt** — The LLM cannot abort mid-generation once a response starts. A "stop" message in a new turn arrives too late to cancel the in-progress output.
1. **Task-completion bias** — Context is fully re-derived each turn. Without an explicit halt rule in the prompt, the task-completion drive dominates over a conversational stop signal.
1. **No persistent halt state** — There is no `halted=true` flag that persists between turns. Each turn re-derives intent from instructions + history.

These constraints are architectural — they cannot be eliminated. Prompt-level rules reduce the frequency significantly but cannot guarantee 100% compliance.

______________________________________________________________________

## STOP Protocol (Prompt-Level Rule)

Add this rule to agent/Copilot instructions:

> **If user says "stop", "pause", "halt", or any equivalent:**
>
> - Output **ONE sentence** acknowledging
> - Make **ZERO tool calls**
> - No summaries, no "let me just finish this one thing"
> - Wait for next instruction

**Correct response when stopped:**

> "Understood, stopping here."

**Incorrect responses:**

> "I'll just finish creating this file and then stop." ← WRONG (still working)\
> "Sorry about that!" ← WRONG (no root cause, no information)

______________________________________________________________________

## No-Apology Rule

When something goes wrong, give a **technical root-cause explanation** — not an apology.

**Why**: "Sorry" conveys no information. The user cannot diagnose or fix a problem based on an apology. A root-cause explanation (even one sentence) gives the user something actionable.

**Correct:**

> "Continued because task-completion bias outweighed the stop signal — no halt rule existed in instructions."

**Incorrect:**

> "Sorry, I should have stopped sooner."

______________________________________________________________________

## No Identical Retry Rule

If a tool call returns no results or an error, **change the query meaningfully or stop**. Never retry the identical call.

**Why**: A failed tool call with identical parameters produces identical results by definition. Retrying is wasted tokens and wasted time.

**Pattern:**

```text
tool_call(query="X") → No results
→ Option A: tool_call(query="different_X") ← changed query, may succeed
→ Option B: Stop and acknowledge no results ← clean failure
→ Option C (NEVER): tool_call(query="X") again ← wasted identical retry
```

______________________________________________________________________

## Implementation Checklist

To add these guardrails to a project:

- [ ] Guardrail Map: add STOP section referencing this guide
- [ ] Reliability Snapshot: add STOP row
- [ ] Key Reminders: add items for STOP protocol and no-apology rule
- [ ] MANDATORY_READ (if ≤80 line limit allows): compact one-liner

**Compact MANDATORY_READ one-liner:**

```text
- **STOP/PAUSE/HALT = ONE sentence, ZERO tool calls, wait. No apologies — give technical root-cause.**
```

______________________________________________________________________

## Related

- TM #60: Real incident where stop was ignored and apology was given instead of root cause
- `docs/teachable-moments/TM_60_STOP_INSTRUCTION_IGNORED_CONCISE.md`
