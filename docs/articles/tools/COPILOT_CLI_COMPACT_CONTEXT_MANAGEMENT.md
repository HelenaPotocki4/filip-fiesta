# Copilot CLI — `/compact` Context Window Management

**Doc Type**: Knowledge
**Tags**: GitHub Copilot, Copilot CLI, Compact, Context Management, Context Window, Session Management, Slash Commands

## What Is `/compact`?

`/compact` is a Copilot CLI slash command that summarizes older conversation turns into a
condensed `<summary>` block, freeing up context window space for new work.

Check current usage at any time with `/context`.

## When to Run `/compact`

| Trigger                                                             | Action                                         |
| ------------------------------------------------------------------- | ---------------------------------------------- |
| `/context` shows >70% used                                          | Run `/compact` before starting next major task |
| A large phase just completed (e.g., spec merged, big refactor done) | Run `/compact` to clear old turns              |
| Starting a completely new topic in the same session                 | Run `/compact`                                 |
| Agent starts losing track of earlier decisions                      | Run `/compact`                                 |

**Proactive > Reactive**: Run it when usage is high, not when it's completely full.
Waiting until 95%+ leaves very little room for the summary itself to be generated.

## What It Does

1. Older conversation turns are replaced with an AI-generated `<summary>` block
1. Recent turns are kept verbatim
1. The summary captures: decisions made, files changed, findings, current state, next steps

## What It Does NOT Do

- ❌ Does **not** modify any files on disk
- ❌ Does **not** affect git history
- ❌ Does **not** lose information already committed
- ❌ Cannot `/rewind` past the compaction point (earlier turns are gone)

## Cost

- **One premium request** per `/compact` call
- Worth it when context is filling up — a full context = degraded agent reasoning

## How Agents Should Use It

```text
# Check usage
/context

# If >70%, compact before next task
/compact

# Then continue with next task
```

Agents operating in long sessions (spec writing, multi-phase implementation, large refactors)
should proactively check `/context` every 3-5 major milestones and compact if needed.

## Prompt Template (for instructing other agents)

Include this block in delegation prompts for long-running tasks:

```text
CONTEXT MANAGEMENT:
- Check context usage with /context periodically (every 3-5 milestones)
- If usage exceeds 70%, run /compact before continuing
- /compact summarizes older turns — files on disk are never affected
- Cost: one premium request per compact
```

## Relationship to Session Checkpoints

`/compact` is complementary to the session checkpoint pattern (committing SESSION_LOG.md
and pushing to remote every 15-20 minutes). They solve different problems:

| Tool               | Solves                                                |
| ------------------ | ----------------------------------------------------- |
| `/compact`         | In-session context window filling up                  |
| Checkpoint commits | Cross-session knowledge loss (CLI crash, new session) |

Both should be used in long sessions.

## What the Summary Block Looks Like

After `/compact`, the conversation history contains a block like:

```xml
<summary>
## Session Summary
**Completed**: [list of completed work]
**Key Decisions**: [architecture/design decisions]
**Files Modified**: [list]
**Current State**: [where we are]
**Next Steps**: [what comes next]
</summary>
```

The agent reads this summary as context for all subsequent turns.
