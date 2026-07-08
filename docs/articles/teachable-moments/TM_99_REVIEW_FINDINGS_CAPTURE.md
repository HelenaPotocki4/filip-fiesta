# TM #99 — Unfixed Review Findings Must Be Captured to PENDING_NOTES — Not Silently Dropped

**Doc Type**: Teachable Moment
**Tags**: review, findings, pending-notes, code-review, process
**Date Added**: 2026-07-02

______________________________________________________________________

## What Happened

PR #369 (`feat/mcp-routing-option-b` — MCP routing improvements) went through a second
high-effort workflow review that produced 10 findings. 8 were fixed in the same session.
2 were not fixed:

1. **Structural deferral** — knowledge-local/knowledge routing config was scattered across
   5 files (`CLAUDE.md`, `mcp_tools.md`, `copilot-instructions.md`,
   `mcp-servers-policy.instructions.md`, `AI_INIT.md`). The root cause is structural;
   a consolidation fix was deferred to a follow-up PR.
1. **Accepted-as-is (PLAUSIBLE)** — `copilot-instructions.md §3a` pointer to
   `mcp-servers-policy.instructions.md` does not surface the Serena active-project
   verification step directly. Finding was flagged as plausible and accepted without
   immediate action.

Neither finding was captured anywhere after the session ended. The agent moved on and
reported: "PR #369 is ready to merge."

The user had to push back explicitly:

> "Of course, i mean you have finding and just throw them away? That is not good at all."

Only after that pushback were the two findings written to `docs/notes/PENDING_NOTES.md`.

______________________________________________________________________

## Why

No rule required capturing deferred review findings before declaring a PR ready.

The agent treated "not fixed this session" as equivalent to "resolved." There was no
mandatory step between "some findings deferred" and "PR ready to merge" that verified
whether the deferred findings had been recorded.

The result: two real gaps — one structural, one a Copilot agent blind spot — became
invisible after the session. A future session would have no record that either finding
existed, let alone that they were open. The user would need to re-run the review to
rediscover them.

Root cause in one sentence: the agent's definition of "done" was "fixed or accepted"
rather than "fixed, accepted, or noted."

______________________________________________________________________

## Solution

**Rule added**: `.claude/rules/review_findings_capture.md` and Copilot mirror
`.github/instructions/review-findings-capture.instructions.md`.

The rule enforces a mandatory capture step:

> After any review completes — inline or workflow-backed — every finding not fixed in
> the current session **must be captured to `docs/notes/PENDING_NOTES.md`** before
> moving on. No finding is silently dropped. "Deferred" is not the same as "noted."

Capture format for each unfixed finding:

```markdown
### YYYY-MM-DD [pending]: <file>:<line> — <one-line description of the finding and why it was deferred>
```

**Enforcement gate**: count reported findings, subtract fixed ones, verify the remainder
appears in PENDING_NOTES — before committing the fix commit or opening the PR, not as a
follow-up.

This gate fires for:

- Workflow reviews with partial fixes
- Inline reviews where any finding is deferred or accepted as-is
- Any partial-fix session where findings are addressed selectively

______________________________________________________________________

## What Counts as "Must Be Captured"

| Finding outcome                           | Capture required? |
| ----------------------------------------- | ----------------- |
| Fixed in current session                  | No                |
| Refuted by verifier                       | No                |
| Deferred to follow-up PR (structural)     | **Yes**           |
| PLAUSIBLE, accepted as-is                 | **Yes**           |
| CONFIRMED but scope too large for this PR | **Yes**           |
| Marked "known technical debt"             | **Yes**           |

When in doubt: capture it. The cost of a note that turns out to be unnecessary is one
line in PENDING_NOTES. The cost of a dropped finding is a silent gap that may not be
rediscovered until it causes a problem.

______________________________________________________________________

## Source

Session 2026-07-02 — PR #369 (`feat/mcp-routing-option-b`), second workflow review.
Rule: `.claude/rules/review_findings_capture.md`
Copilot mirror: `.github/instructions/review-findings-capture.instructions.md`
