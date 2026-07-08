# TM #95: Apology Phrases Slip Through Despite Explicit Rules — Positive Framing Fixes This (June 2026)

**Doc Type**: Teachable Moment
**Tags**: AI Agent Behaviour, No-Apology Rule, Instruction Enforcement, Positive Framing, Anti-Pattern, CRITICAL RULE #0
**Date Added**: 2026-06-28

## What Happened

Agent said "my fault" twice in the same session despite the no-apology rule listing semantically
equivalent phrases. "My fault" was not on the explicit banned-phrases list.

## Root Cause

"Don't do X" prohibition rules compete with trained conversational patterns. Training wins in
fast exchanges — the apologetic phrase fires before the rule check. The exact phrase also
wasn't on the list (only a semantically equivalent phrase was).

## Rule

Three-layer fix for weak prohibition rules:

1. **Layer 1 — Expand the list**: add "My fault", "My bad" to banned phrases explicitly
2. **Layer 2 — Positive obligation**: "When an error occurs, first sentence must state what failed and why" — gives model something to produce, not suppress
3. **Layer 3 — Self-detection**: if an apology phrase is noticed mid-response, apply the violation-response rule immediately

General pattern: positive obligations ("first sentence must X") are more reliable at generation
time than prohibitions ("don't say Y").

## Fix

Updated `no_apology.md` and `no-apology.instructions.md` with all three layers.

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_95_NO_APOLOGY_POSITIVE_FRAMING_PATTERN.md`
- 🔗 Rule: `.claude/rules/no_apology.md`
