# Quality Loop: Reviewer After Every Fix AND Every Test Run

**Category**: ⭐ Best Practice
**Tags**: Code Quality, Reviewer Agent, Testing, Quality Loop, CI/CD, AI Development, Review Cycle
**Date Added**: 2026-05-09

______________________________________________________________________

## Problem

A common shortcut in AI-assisted development:

1. Fix a bug
1. Run pytest → passes
1. Commit and move on

The problem: **fixing one bug can introduce a new issue** — a logic error, a dead code path, a missing guard, an incorrect label. Passing tests do not catch design-level problems. Only a code review does.

Similarly, if a reviewer flags issues and you fix them, **the fix itself needs review** — the reviewer might have missed something the first time, or the fix might have introduced a new issue.

______________________________________________________________________

## Solution: The Quality Loop

```
fix / change code
       ↓
   run pytest
  (must be 0 failures)
       ↓
   run Reviewer
  (must be PASS)
       ↓
  any issues found?
   yes ──→ fix → repeat loop
   no  ──→ ✅ proceed to next phase
```

**Rule**: After every fix AND after every test run → run Reviewer. Loop until:

- `REVIEW_VERDICT: PASS` **AND**
- `0 pytest failures`

Both conditions must hold simultaneously.

______________________________________________________________________

## Why Both Conditions

| Condition     | What it catches                                                                             |
| ------------- | ------------------------------------------------------------------------------------------- |
| pytest passes | Runtime correctness — no crashes, no wrong outputs                                          |
| Reviewer PASS | Design correctness — no dead code, no logic errors, no misleading names, no security issues |

They catch different failure classes. Neither subsumes the other.

______________________________________________________________________

## Trigger Points

Run the quality loop at these mandatory trigger points:

| Trigger                          | Action                         |
| -------------------------------- | ------------------------------ |
| After fixing a bug or issue      | pytest → Reviewer              |
| After applying Reviewer feedback | pytest → Reviewer              |
| After merging another branch     | pytest → Reviewer              |
| Before building/deploying        | pytest → Reviewer              |
| Before creating a PR             | pytest → Reviewer (final gate) |

**Not after**:

- Reformatting / whitespace-only changes (use judgment)
- Documentation-only changes

______________________________________________________________________

## Loop Termination

The loop terminates when BOTH conditions hold in the **same iteration**:

- The same pytest run that passes 0 failures
- The same Reviewer pass that returns `REVIEW_VERDICT: PASS`

If you fix a Reviewer issue and re-run tests (passes), **you must still re-run the Reviewer** — the Reviewer hasn't seen the fix yet.

______________________________________________________________________

## Practical Notes

- **Reviewer agent is slow** (~2–5 minutes): run pytest first (fast), fix any failures, then trigger Reviewer
- **Run Reviewer in background** while doing other work (updating docs, writing specs)
- **Scope**: Reviewer should always diff against the same base (e.g., `main..branch`) — not just the latest commit — so it sees the full picture
- **PASS with MINORs is acceptable**: Minor issues (style, comments) can be fixed in a follow-up commit without re-looping, at team's discretion. MEDIUM and above must be fixed in the loop.

______________________________________________________________________

## Example from This Project

Branch `fix/incremental-sync-and-hallucination-rules` went through 4 quality loop iterations:

| Pass | Issues found                                                     | Severity | Fix applied                  |
| ---- | ---------------------------------------------------------------- | -------- | ---------------------------- |
| 1st  | `_apply_full_sync` returns `(False, msg)` → unbounded retry loop | MEDIUM   | Changed to `(True, warning)` |
| 1st  | "Skipped (empty)" label incorrect                                | LOW      | Fixed `empty_skipped` filter |
| 2nd  | `unknown_empty` list declared but never used                     | MINOR    | Used in filter + summary     |
| 3rd  | `backup_path` never logged; test name misleading                 | LOW×2    | Both fixed                   |
| 4th  | PASS — no issues                                                 | —        | Proceed                      |

Each fix triggered a new pytest run + new Reviewer pass. Final state: 1062 passed, 7 skipped, 0 failures. `REVIEW_VERDICT: PASS`.

______________________________________________________________________

## Connection to Other Patterns

- **Plan-as-Spec** — Phase 3 of the spec should explicitly include the quality loop
- **No Shortcuts Thoroughness Mantra** — the loop is one concrete implementation of "no shortcuts"
- **AI Shortcut Prevention** — running the loop prevents AI from leaving TODO stubs or incomplete logic undetected
