# TM #99: Unfixed Review Findings Must Be Captured to PENDING_NOTES (July 2026)

**Doc Type**: Teachable Moment
**Tags**: review, findings, pending-notes, code-review, process
**Date Added**: 2026-07-02

## What Happened

PR #369 second workflow review produced 10 findings. 8 were fixed. 2 were not:
one structural deferral (routing config scattered across 5 files) and one PLAUSIBLE
accepted-as-is. Neither was captured. The agent declared "PR ready to merge." The user
had to intervene: "Of course, i mean you have finding and just throw them away? That is
not good at all."

## Root Cause

No rule required capturing deferred findings before moving on. The agent treated "not
fixed this session" as equivalent to "resolved." There was no gate between "some findings
deferred" and "PR ready to merge" that verified the deferred items were recorded.

## Rule

**After any review — inline or workflow — every finding not fixed in the current session
must be captured to `docs/notes/PENDING_NOTES.md` before moving on.**

```
### YYYY-MM-DD [pending]: <file>:<line> — <finding description and reason deferred>
```

Capture is required for: structural deferrals, PLAUSIBLE accepted-as-is findings,
CONFIRMED findings out of scope, and anything marked "known technical debt."

Enforcement: count findings, subtract fixed ones, verify the remainder appears in
PENDING_NOTES — before committing or opening the PR.

## Fix

New rule: `.claude/rules/review_findings_capture.md`
Copilot mirror: `.github/instructions/review-findings-capture.instructions.md`

## Links

- Full article: `docs/articles/teachable-moments/TM_99_REVIEW_FINDINGS_CAPTURE.md`
- Rule: `.claude/rules/review_findings_capture.md`
- Copilot mirror: `.github/instructions/review-findings-capture.instructions.md`
