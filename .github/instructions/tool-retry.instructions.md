---
applyTo: "**"
---

# Tool Retry Limit

## Rule

Max **2 attempts** per tool+query combination. After both fail, choose one:
- Switch to a different tool for the same question
- Mark the item as "not found" and continue
- Surface the gap to the user

Never attempt a third retry with the same tool on the same topic without changing strategy.

## Decision tree

Attempt 1 fails → rephrase once and retry (attempt 2).  
Attempt 2 fails → switch strategy. Do NOT loop silently.

## Common cause

If attempt 1 returns a non-useful result, the first hypothesis should be **wrong tool**, not wrong query. Check the tool selection guidance in the project's MCP tools documentation.

## Source

`docs/patterns/TOOL_RETRY_LOOP_EXIT_PATTERN.md`  
Observed failure: agent retried same MCP call 15–20 times expecting a different result; no circuit-breaker existed; user had to manually stop it.
