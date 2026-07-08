---
applyTo: "**"
---

# Review Findings Capture

## Rule

After any review completes, every finding not fixed in the current session must be
captured to `docs/notes/PENDING_NOTES.md` before moving on.

No finding is silently dropped. "Deferred" is not the same as "noted."

## When this fires

- A code review (inline or workflow) produces findings
- Some findings are fixed; others are not
- Before committing the fix commit or opening the PR

## What to capture

For each unfixed finding, add one entry to `docs/notes/PENDING_NOTES.md`:

```
### YYYY-MM-DD [pending]: <file>:<line> — <description and reason for deferral>
```

Include enough context that the note is actionable in a future session without
re-reading the full review output.

## What counts as "not fixed"

- Findings deferred to a follow-up PR
- PLAUSIBLE findings accepted as-is
- CONFIRMED findings where the root cause is structural

## What does NOT need to be captured

- Findings fixed in the current session
- Findings refuted by a verifier

## Enforcement

Count the reported findings, subtract the ones fixed, verify the remainder appears in
`PENDING_NOTES.md` — before committing the fix commit or opening the PR, not as a
follow-up step after the PR is open.

## Why

A finding that survives verification is a real gap. If it is not fixed and not noted,
it disappears. The user cannot act on work they do not know was deferred.

## Source

TM #99 — 2026-07-02.
