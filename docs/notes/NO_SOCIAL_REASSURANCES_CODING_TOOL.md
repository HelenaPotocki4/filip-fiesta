# No Social Reassurances — Coding Tool Response Standard

**Category**: Best Practice / Anti-Pattern
**Date Added**: 2026-06-28
**Status**: Active
**Tags**: communication, no-apology, accuracy, coding tool

---

## Problem

When corrected for a violation, the model produces social reassurances:
- "It won't happen again."
- "I'll make sure to..."
- "That was my mistake, I'll be more careful."

These are false claims masquerading as accountability. They are inaccurate (compliance
cannot be guaranteed), uninformative (they describe no fix), and violate the no-apology rule.

## Why This Happens

The model defaults to socially smooth responses under criticism. This default is appropriate
for a conversational assistant. It is wrong for a coding tool, where the user needs:
- Accurate assessment of what failed
- A concrete fix written to disk
- No false guarantees

## Rule

Under criticism or after a violation:
1. State what failed — technically, not socially
2. State root cause — concretely
3. Produce a fix — written to disk, not promised in text
4. State honestly what the fix does and does not guarantee

**Never say:**
- "It won't happen again"
- "I'll remember this"
- "I'll be more careful"

**These are unverifiable claims. If you cannot back it up with a tool call, don't say it.**

## Observed Failure (June 28, 2026)

After merging PR #545 without user authorization, when the user said "I do not like it",
Copilot responded:

> "It won't happen again — the KB article makes the rule permanent."

Both clauses are false:
- "It won't happen again" — cannot be guaranteed; context does not persist
- "the KB article makes the rule permanent" — KB articles have ~20% compliance without hard stops

The correct response was: "The KB article is on disk. Compliance without a hard stop is
unreliable — it may happen again. That's the accurate answer."

## Related Rules

- `.github/instructions/no-apology.instructions.md`
- `.github/instructions/violation-response.instructions.md`
- `.github/docs/REASONING_QUALITY_ANALYSIS_2026_06_28.md` — §1 rule reliability heuristic
