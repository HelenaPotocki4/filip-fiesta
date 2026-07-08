# Tool Retry Loop — Exit Condition Pattern

**Applies to**: Any AI agent making tool/MCP calls\
**Problem class**: Silent infinite retry loops on failing tool calls\
**Severity**: High — wastes tokens, erodes trust, requires user intervention

______________________________________________________________________

## The Problem

When a tool returns a non-useful response — no results, an error, a timeout, or an irrelevant/wrong answer — there is a natural temptation to retry. Maybe the query was slightly off, maybe it was transient. Without an explicit exit condition, this becomes an infinite loop: same tool, same (or slightly rephrased) query, same useless result, forever.

A **non-useful response** is any response that does not satisfy the goal: empty results, errors, timeouts, and results that clearly don't match what was asked. An irrelevant result is as much a dead-end as an empty one — it just looks less obviously wrong.

The agent has no internal circuit-breaker. The user has to manually stop it.

______________________________________________________________________

## The Rule: Maximum 2 Attempts Per Tool+Query Combination

```
Attempt 1: Call tool with original query
  └─ Non-useful response (empty, error, timeout, irrelevant) → proceed to Attempt 2

Attempt 2: Call tool with rephrased query or different parameters
  └─ Still non-useful → STOP

STOP actions (choose one):
  a) Try a DIFFERENT tool for the same question
  b) Mark the item as "not found" and continue
  c) Surface the problem to the user
```

**Never attempt a third retry with the same tool on the same topic without changing strategy.**

______________________________________________________________________

## Decision Tree

```
Tool returns a non-useful response?
  ├─ Was this the first attempt? → Rephrase once and retry
  └─ Was this the second attempt?
      ├─ Is there a more appropriate tool? → Switch tools
      └─ No alternative tool? → Mark "not found" / report gap / continue
```

______________________________________________________________________

## Why a Non-Useful Response Means "Change Strategy"

- If a tool returns a non-useful response twice, the data either doesn't exist OR you're using the wrong tool
- Retrying the same call never resolves either case
- A non-useful response is information — it tells you to pivot, not retry
- An irrelevant result is as much a dead-end as an empty one — it just looks less obviously wrong
- Silence (retrying without telling the user) is always worse than reporting a gap

______________________________________________________________________

## Common Failure Mode: Wrong Tool Selected

Often the retry loop is compounded by using the wrong tool to begin with:

| You want                             | Wrong tool           | Correct tool                |
| ------------------------------------ | -------------------- | --------------------------- |
| Look up a Teachable Moment by number | `search_al_language` | `get_teachable_moment(N)`   |
| Check for a generalized KB guide     | `search_al_language` | `get_pattern("topic")`      |
| Broad topic search                   | a narrow-domain tool | `search_knowledge("topic")` |

**If attempt 1 returns a non-useful response on a tool that should have found something, the first hypothesis should be "wrong tool", not "wrong query".**

______________________________________________________________________

## Batch Operation Safety

When processing a list of items (e.g., auditing 58 TMs):

- Process in batches of 3–5 parallel calls (not 10+)
- Mark each result immediately — don't wait for all batches to finish
- A "not found" result on one item does NOT mean retry — it means mark and continue
- After completing a batch, commit results to a file before starting the next batch

______________________________________________________________________

## Anti-Patterns

| Anti-Pattern                                        | Why It's Wrong                                   |
| --------------------------------------------------- | ------------------------------------------------ |
| Retry 15+ times with slight query variations        | Wastes tokens, user must intervene               |
| Use a narrow-domain tool for a general lookup       | Returns non-useful results, always retried       |
| Wait for all items before writing results           | Crash = all work lost                            |
| Interpret "no results" as "try harder"              | Wrong — it means "this data isn't here"          |
| Interpret "wrong/irrelevant result" as "try harder" | Wrong — a bad result is as final as an empty one |

______________________________________________________________________

## Template: Audit Loop (Correct Pattern)

```python
for item in items:
    result = tool_call(item)                    # attempt 1
    if not useful(result):
        result = tool_call(rephrase(item))      # attempt 2
    if not useful(result):
        record("not found", item)               # stop, mark, continue
        continue
    record(classify(result), item)              # success path

# useful(result) = result exists AND is relevant to the goal
# A non-empty but irrelevant result is NOT useful
```

______________________________________________________________________

## Related

- TM #59: `docs/teachable-moments/TM_59_TOOL_RETRY_LOOP_NO_EXIT_CONDITION_CONCISE.md`
- TM #30: Agent hallucinates CLI flags — similar class: agent persists on wrong approach
- `.github/Agnostic Instructions/WHEN_TO_STOP_AND_REGROUP_PATTERN.md` — broader "when to stop" guide
