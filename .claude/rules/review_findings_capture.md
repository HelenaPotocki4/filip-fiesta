# Review Findings Capture Rule

## Rule

After any review completes — inline or workflow-backed — every finding not fixed in the
current session **must be captured to `docs/notes/PENDING_NOTES.md`** before moving on.

No finding is silently dropped. "Deferred" is not the same as "noted."

## When this fires

- Workflow review (`code-review` workflow) completes with findings
- Inline review produces findings
- Any partial fix session where some findings are addressed and others are not

## What to capture

For each unfixed finding, add one entry to `docs/notes/PENDING_NOTES.md`:

```
### YYYY-MM-DD [pending]: <file>:<line> — <one-line description of the finding and why it was deferred>
```

Include enough context that the note is actionable in a future session without re-reading
the full review output.

## What counts as "not fixed"

- Findings explicitly deferred to a follow-up PR
- PLAUSIBLE findings accepted as-is
- CONFIRMED findings where the root cause is structural (cannot be fixed in isolation)
- Any finding marked "known technical debt" or similar

## What does NOT need to be captured

- Findings that were fixed in the current session
- Findings that were refuted by the verifier

## Enforcement

The check is simple: count the reported findings, subtract the ones fixed, verify the
remainder appears in PENDING_NOTES. Do this before committing the fix commit or opening
the PR — not as a follow-up step after the PR is open.

## Why

A finding that survives verification represents a real gap. If it is not fixed and not
noted, it disappears. The user cannot act on work they do not know was deferred.

This rule exists because in July 2026, two confirmed/plausible findings from a second
review pass were silently dropped — not fixed, not noted. The user had to explicitly
push back before they were captured. That pushback should not have been necessary.

## Source

TM #99 — 2026-07-02. Incident: PR #369 second review pass, two unfixed findings silently
dropped. User: "Of course, i mean you have finding and just throw them away? That is not good at all."
Copilot equivalent: `.github/instructions/review-findings-capture.instructions.md`
