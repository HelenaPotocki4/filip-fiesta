# Sequential Thinking + Knowledge MCP — Workflow Pattern

**Doc Type**: Knowledge
**Tags**: Knowledge MCP, Sequential Thinking, Workflow, Guardrail, AI Agent, MCP, Planning

**Date Added**: 2026-05-29

______________________________________________________________________

## Overview

The knowledge MCP server is a retrieval tool — it finds relevant patterns. Sequential thinking is a reasoning tool — it works through multi-step problems before committing. Used together in a structured workflow, they prevent the most common failure mode: an agent retrieves the correct pattern but applies it inconsistently or incompletely.

______________________________________________________________________

## The Problem

Knowledge MCP retrieval alone is not sufficient. Stress tests show a recurring failure: an agent retrieves a pattern, applies it correctly to one function, then writes a second function in the same file without re-reasoning — violating the same rule it just applied correctly. The pattern was *found*, not *understood*.

**Examples from stress tests:**

- TryFunction var-param rule applied correctly to `TryGetCachedRate` but missed on `TryFetchExchangeRate` in the same file
- `Error(ErrInfo)` placed before state updates in validators — correct when called outside a collect scope, wrong when called from one

______________________________________________________________________

## The Workflow

### Stage 1 — Decompose before searching

Use sequential thinking to decompose the task into the specific knowledge needed *before* calling any MCP tool.

```yaml
sequential_thinking:
  "What patterns does this task exercise?
   Which restrictions apply? Which of those are the critical ones
   I most commonly get wrong?"
```

This prevents literal queries that miss the right article. "How do I post in AL?" finds generic results. "Codeunit.Run with TableNo for transactional rollback" finds the exact pattern.

### Stage 2 — Search with intent

Call `search_knowledge` or `get_pattern` with the decomposed query from Stage 1.

### Stage 3 — Reason before implementing

After retrieving, use sequential thinking again — not to summarize the article, but to check fit:

```yaml
sequential_thinking:
  "Does this pattern apply to my specific use case?
   Which restrictions does my implementation need to satisfy?
   If I have multiple functions that use this pattern, do ALL of them satisfy it?
   Is there a Mistake N documented in the article I need to avoid?"
```

This is where consistency errors are caught. The question "do ALL functions that use this pattern satisfy it?" is the direct fix for the stress test failures.

### Stage 4 — Implement

Write the code. Reference the pattern checklist explicitly.

### Stage 5 — Verify against checklist

After writing, use sequential thinking one final time to walk through the pattern's checklist:

```yaml
sequential_thinking:
  "Scan every [TryFunction] signature — does any have a var parameter?
   Scan every Session.LogMessage — does any use non-SystemMetadata DataClassification?
   For every Error() inside [ErrorBehavior::Collect] — is IsValid/state set before it?
   Are Initialize() and TearDown() present in every test codeunit?"
```

______________________________________________________________________

## Why Sequential Thinking Inside the Server Is Wrong

Building sequential thinking *into* the knowledge MCP server itself would be incorrect. The server does not know the context of how a pattern will be used — it only knows what was asked. Sequential thinking requires the task context (what are we building? which functions does it affect?) to be useful. That context lives in the calling agent, not the server.

**Correct**: Calling agent uses sequential thinking around knowledge MCP calls.
**Incorrect**: Knowledge MCP server runs internal reasoning before returning results.

______________________________________________________________________

## Why "Think before you plan" — Not "Use for non-trivial tasks"

The older framing ("use Sequential Thinking for non-trivial tasks") failed because it required the agent to self-assess difficulty before invoking the tool — which is itself a reasoning step that gets skipped when the agent is already forming a response. By the time the agent decides "this is non-trivial," it has usually already committed to an approach in its working context.

The pre-plan trigger ("use it *before* proposing any sequence of steps") fires unconditionally: the act of planning *is* the signal, regardless of complexity assessment. It turns sequential thinking from an enhancement into a required step in the plan-formation process — the same way a pre-flight checklist runs before every flight, not just long ones.

**Practical test**: If you are about to write a numbered list of steps or choose between two approaches, sequential thinking should have already been called. If it hasn't — call it now, before writing the list.

______________________________________________________________________

## As a Guardrail

This workflow should be treated as a guardrail for any task that:

- Involves multiple functions or objects that all touch the same pattern
- Involves a pattern with known silent-failure modes (TryFunction, ErrorBehavior, DataClassification)
- Is the first time a pattern from the knowledge base is being used in the current session

**Trigger rule**: If `get_pattern` or `search_knowledge` returns a result with a "Common Mistakes" or "Mistake N" section, sequential thinking Stage 3 (reason before implementing) is mandatory — not optional.

______________________________________________________________________

## Quick Reference

```text
Task received
    │
    ▼
[sequential_thinking] Decompose: what patterns, what restrictions?
    │
    ▼
[search_knowledge / get_pattern] Retrieve relevant articles
    │
    ▼
[sequential_thinking] Reason: does this apply? all functions? any mistakes?
    │
    ▼
Implement
    │
    ▼
[sequential_thinking] Verify: scan ALL instances of the pattern, not just the first
```

______________________________________________________________________

## Related Knowledge

- `AL_TRY_FUNCTION_PATTERNS.md` — scan-all rule for var parameters
- `AL_ERROR_COLLECTION_PATTERN.md` — Mistake 5, non-collectible Error() in collect scope
- `AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md` — DataClassification::SystemMetadata only
- `MCP_WORKFLOW_OPERATIONAL_GUARDRAILS.md` — broader MCP execution guardrails
