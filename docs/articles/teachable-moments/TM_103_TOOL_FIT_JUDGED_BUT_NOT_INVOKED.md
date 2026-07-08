# TM #103 — Sequentialthinking Judged as Fitting, Then Silently Replaced by Internal Reasoning

**Doc Type**: Teachable Moment
**Severity**: Medium
**Date**: 2026-07-05

______________________________________________________________________

## What Happened

During a multi-phase task, an agent reasoned through a design question (Phase 4: whether a
`JurisdictionProfile` table would violate an existing architectural precedent) using its own
extended thinking, without invoking `sequentialthinking`. The reasoning produced a one-sided
conclusion — "hard precedent against a JurisdictionProfile table" — that under-weighted the
counter-case (jurisdiction rules are mostly config data, not dispatched behavior).

When the user later asked directly whether `sequentialthinking` fit that phase's reasoning, the
agent correctly said yes — it named Phase 4 and Phase 5 specifically. The tool was never
invoked in those phases regardless. Only the user's repeated pushback on the lopsided
conclusion eventually surfaced the missing counter-case; the agent's own process did not catch
it.

The agent's own retrospective on the gap:

> "The root cause: I substituted 'I can reason through this in my own extended thinking' for
> 'invoke the tool the rule names,' and treated those as equivalent. They aren't. The tool's
> actual value is the explicit, numbered, revisable structure — a checkpoint that forces 'does
> this conclusion survive the counter-case' before moving on."

## Root Cause

`task_assessment.md` already requires `sequentialthinking` "for complex or multi-step work...
before forming a plan." The gate did not fail because the tool went unnoticed — the agent could
correctly identify, on request, that it applied. The gate failed because **judging fit and
invoking the tool were treated as interchangeable steps**, when only the second one does
anything. Internal extended thinking has no equivalent to the tool's explicit, numbered,
revisable structure — nothing forces a check of "does this conclusion survive the counter-case"
before the reasoning is treated as settled.

This is a different failure shape from TM #81 (behavioral inertia toward inline tools like
Grep/Read over specialized ones). TM #81's gap was *not recognizing* that a specialized tool
applied. This gap is *recognizing it correctly and still not invoking it* — the harder case,
because there is no missing-knowledge signal to catch it. The only tell was the shape of the
output: a one-sided conclusion that a structured, revisable process would have flagged before
it was presented as settled.

## Why This Matters

A rule that says "use tool X when condition Y holds" is not satisfied by an agent privately
agreeing that condition Y holds. The rule is an instruction to act, not a prompt for
self-assessment. Treating "I judged this tool fits" as equal to "I used this tool" lets an
entire category of gates pass silently — the agent can even accurately describe, after the
fact, exactly where the tool should have fired, which makes the omission harder to notice than
an outright miss.

## Fix Applied

Added a sentence to `.claude/rules/task_assessment.md`'s Trigger 1 (step 4) making the
distinction explicit: recognizing that `sequentialthinking` fits is not the same as invoking
it, and the rule is satisfied only by the tool call itself — not by an internal judgment that
the tool would have been appropriate. Mirrored the same addition into
`.github/instructions/pre-task-assessment.instructions.md`.

## Prevention

When a complexity trigger fires (multi-step reasoning, a design question with more than one
defensible answer, weighing precedent against a counter-case): invoke `sequentialthinking`
itself as the action, not as a label applied after the fact to reasoning that already happened
internally. If asked "would tool X have fit here?" and the honest answer is yes, and the tool
was not called — that is the gate failing, not a retrospective curiosity.

## Source

Incident reported 2026-07-05, from a session outside this repository; the agent's own
retrospective explanation (quoted above) was brought back into this repo's rule set as a
teachable moment, following the same ingest-and-fix pattern used for TM #100–#102.

## Related

- Concise version: `docs/teachable-moments/TM_103_TOOL_FIT_JUDGED_BUT_NOT_INVOKED_CONCISE.md`
- Rule: `.claude/rules/task_assessment.md`
- Copilot mirror: `.github/instructions/pre-task-assessment.instructions.md`
- `docs/articles/teachable-moments/TM_81_MCP_TOOL_DESCRIPTION_ROUTING.md` — related but distinct
  failure shape (not recognizing fit, vs. recognizing fit but not invoking)
