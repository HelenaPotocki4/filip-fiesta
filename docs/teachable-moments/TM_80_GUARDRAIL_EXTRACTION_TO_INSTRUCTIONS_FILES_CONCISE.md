# TM #80: Guardrail Extraction Pattern — Migrate Inline Copilot Rules to `.github/instructions/` Files (June 2026)

**Doc Type**: Teachable Moment
**Tags**: GitHub Copilot, instructions files, guardrails, copilot-instructions.md, rule extraction
**Date Added**: 2026-06-24

## What Happened

PR #303 removed the Reliability Guardrails Snapshot from the 1,564-line `copilot-instructions.md` and pointed to `.github/instructions/` instead, but only 2 of 7 inline guardrails (#16–22) actually had migrated equivalents there. The other 5 (#17–21) were left as inline multi-sentence rule text with no always-loaded enforcement — at risk of truncation if the file was only partially in context, and untestable since they were anonymous fragments inside a long document.

## Root Cause

The extraction-to-`.github/instructions/` pattern was correct and used for new guardrails going forward, but older inline guardrails written before the pattern existed were never backfilled when the pattern was established.

## Fix

Created 5 new `.github/instructions/<slug>.instructions.md` files (with `applyTo: "**"` frontmatter) for guardrails #17–21, each carrying the full rule text, with `copilot-instructions.md` reduced to a one-sentence summary plus pointer per entry (never a bare pointer). Guardrails addressing the same failure mode may be merged into one file rather than duplicated; an eliminated numbered entry becomes an HTML-comment tombstone, not a blank list item. Rule of thumb: extract when a guardrail exceeds 2-3 sentences, needs independent loadability, or has a `.claude/rules/` equivalent to mirror.

## Links

- Full article: `docs/articles/teachable-moments/TM_80_GUARDRAIL_EXTRACTION_TO_INSTRUCTIONS_FILES.md`
