# TM #95: Apology Phrases Slip Through Despite Explicit Rules — Positive Framing Fixes This

**Doc Type**: Teachable Moment
**Tags**: AI Agent Behaviour, No-Apology Rule, Instruction Enforcement, Positive Framing, Anti-Pattern, CRITICAL RULE #0
**Date Added**: 2026-06-28

______________________________________________________________________

## What Happened

The no-apology rule (`no-apology.instructions.md`) explicitly listed banned phrases including
`"That was my mistake, I should have…"`. Despite this, the agent said `"my fault"` in a
conversational response — a phrase with the same meaning, not on the explicit list.

When the user asked for an explanation, the agent correctly described the root cause
(uncertainty-handling rule misapplied) but then said `"my fault"` again in the next response.

Two violations of the same rule in the same session, despite the rule being active.

______________________________________________________________________

## Root Cause

Prohibition rules compete with trained conversational patterns. The model was trained on human
text where apologies are frequent and socially expected. In a fast conversational exchange:

1. The trained pattern fires first ("my fault" — natural acknowledgment phrasing)
1. The rule check happens after, and loses the competition

The rule said `"don't do X"`. The training says `"X is the natural response here"`. Training
wins in the moment.

A secondary cause: the phrase `"my fault"` was not on the explicit list. The rule listed
`"That was my mistake, I should have…"` — close enough that a human would recognize the
equivalence, but not close enough to reliably suppress the exact phrase at generation time.

______________________________________________________________________

## Why "Don't Do X" Rules Are Weak

Prohibition rules require the model to:

1. Recognize that the current situation is a failure
1. Check the list of banned phrases
1. Suppress a trained instinct

Step 3 is the weak link. Trained behavior has lower "activation cost" than instruction-text
compliance. The longer or more conversational the response context, the higher the chance the
trained pattern fires before the instruction check.

______________________________________________________________________

## Fix: Three Layers

### Layer 1 — Explicit phrase expansion (necessary but not sufficient)

Add the exact phrases that violated the rule, not just semantically equivalent ones:

```text
"My fault", "My bad" → added to banned phrases list
```

### Layer 2 — Positive framing (stronger than prohibition)

Instead of "don't do X", define what the **first sentence must contain**:

> "When an error or failure occurs, your first sentence must state what failed and why."

This gives the model a concrete output to produce — not a behavior to suppress. Positive
constraints are more enforceable at generation time than negative ones.

### Layer 3 — Self-detection gate

> "If you notice mid-response that you wrote an apology phrase — treat it as a violation.
> Apply the violation-response rule: stop, state what happened, state why, write the corrected
> response."

This makes the violation self-correcting within the same response, even if it slips through
the initial check.

**Limitation**: Layer 3 has the same behavioral inertia weakness as the original rule — it
reduces frequency but does not guarantee self-detection. If the apologetic phrase doesn't
register as a violation at generation time, the gate doesn't fire.

______________________________________________________________________

## Pattern: Strong vs Weak Rule Formulation

| Weak (prohibition)        | Strong (positive obligation)                                    |
| ------------------------- | --------------------------------------------------------------- |
| "Don't say sorry"         | "First sentence must state what failed and why"                 |
| "Don't assume file state" | "Before asserting state, run a tool call and cite its output"   |
| "Don't commit to main"    | "Before any edit, verify current branch is not main"            |
| "Don't skip the audit"    | "Step 2 always runs — print the audit counts before continuing" |

The weak form tells the model what to avoid. The strong form tells the model what to produce.
Both together are better than either alone.

______________________________________________________________________

## Corrected Response Pattern

**Situation**: Agent made a wrong choice (asked an unnecessary clarifying question instead of acting).

**Wrong response**:

> "My fault. I should have just reviewed the current branch."

**Correct response**:

> "The uncertainty-handling rule says to stop and present options when multiple approaches
> exist. It fired here, but 'run a review on changes' on a named branch has one obvious
> interpretation — diff vs main. Prior sessions set that precedent. The rule was misapplied."

The second version gives the user something actionable: which rule fired, why it was wrong,
and what the correct interpretation is.

______________________________________________________________________

## Source

2026-06-28 session — user pointed out "my fault" was said twice despite no-apology rule being
active. Root cause analysis led to the three-layer fix applied to `no_apology.md` and
`no-apology.instructions.md`.
