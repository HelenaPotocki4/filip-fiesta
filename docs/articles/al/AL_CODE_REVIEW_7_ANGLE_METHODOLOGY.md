# Code Review — 7-Angle High-Recall Methodology

**Doc Type**: AL Language
**Category**: Pattern
**Tags**: AL Language, Business Central, Code Review, Diff Review, Methodology, Multi-Angle, Quality, Recall
**Date Added**: 2026-06-16

## What this is

A structured approach for reviewing a diff at high effort, designed for recall over precision: catch every real bug a careful reviewer would catch in one sitting. Run it by spawning 5 parallel agents (Angles A–C in one group, D–G in another, or all 7 independently) then running a verification pass on surviving candidates.

**Goal**: surface all real bugs. False positives are cheap — missed bugs are not.

______________________________________________________________________

## Phase 1 — 7 Finder Angles

Run each angle independently. Each returns up to 6 candidates:\
`{file, line, summary (one sentence), failure_scenario (concrete inputs → wrong output/crash)}`

### Angle A — Line-by-line diff scan (correctness)

Read every hunk. For each changed line: what input, state, timing, or platform behavior makes this line wrong?

Look for:

- Inverted/wrong conditions
- Off-by-one
- Wrong-variable copy-paste
- Error path swallowed
- Missing guard on a path that the old code guarded
- Platform-specific traps (BC: FlowFilter vs. FlowField, SetLoadFields scope, SetAutoCalcFields lifetime)

Read the **enclosing function** for each hunk — bugs in unchanged lines of a touched function are in scope.

### Angle B — Removed-behavior auditor (correctness)

For every line the diff **deletes or replaces**: name the invariant or behavior it enforced. Then search the new code for where that invariant is re-established. If you cannot find it, that's a candidate.

BC AL examples of removed behaviors to watch:

- `CalcFields` deleted → is there a `SetAutoCalcFields` replacement? Is it set on the same record instance?
- A bare `RetailSetup.Get()` replaced with a guarded Get → does the guard fire before every field access?
- A helper procedure deleted → is its logic absorbed correctly into the caller?

### Angle C — Cross-file tracer (correctness)

For each changed function: Grep for callers and check whether the change breaks any call site. Also check callees.

Common BC AL breakage patterns:

- A **TableExt procedure** that removes `CalcFields` from its body and adds `SetAutoCalcFields` in one known caller — other callers that fetch the record differently get stale FlowField values silently.
- A **field renamed** (e.g., typo fix) — does the old name appear in any other AL file?
- A **new precondition** added (e.g., must call SetAutoCalcFields first) — is that contract documented?

### Angle D — Reuse (cleanup)

Flag new code that re-implements something the codebase already has. Grep shared/utility modules and adjacent files.

BC AL examples:

- A label string (`'Retail Setup does not exist.'`) duplicated across 5 codeunits when a shared helper exists or should exist.
- An empty-string `UserCancelledErr: Label '';` declared locally in 4 separate files.

### Angle E — Simplification (cleanup)

Flag unnecessary complexity the diff adds: redundant state, copy-paste with slight variation, dead code left behind.

BC AL examples:

- `#pragma warning disable AA0206` added to suppress a "variable assigned but never used" warning on a variable with zero read sites — suppressing the warning instead of removing the dead code.
- Two sequential `SetLoadFields + Get()` on the same record variable when one Get with both fields combined would suffice.

### Angle F — Efficiency (cleanup)

Flag wasted work introduced: redundant computation, extra DB round-trips, FlowField sub-queries on unused results.

BC AL examples:

- `SetAutoCalcFields` adds a FlowField that none of the loop bodies actually read — every record fetch pays for an extra SQL sub-query per row.
- `CalcTotalRetailVATDifference()` executes `CalcSums("VAT Difference")` per document recalculation to populate a write-only variable (no reader).

### Angle G — Altitude (design)

Check whether the change is implemented at the right depth or as a fragile bandaid.

BC AL examples:

- A `SetAutoCalcFields` guard added in one known caller of a public TableExt procedure, when the right fix is a defensive `CalcFields` inside the procedure itself.
- Bare `Error(Label)` added in 5 places instead of a shared `RetailSetupMgt.GetOrError()` that encapsulates the guard with a title-bearing `ErrorInfo`.
- `Session.LogMessage(Verbosity::Warning)` emitted per ProcessRedemption() call with no rate-limit, where a misconfigured batch run of N documents emits N events before anyone notices.

______________________________________________________________________

## Phase 2 — Verify (1-vote, recall-biased)

Dedup near-duplicates (same defect, same location, same reason → keep one).

For each surviving candidate, run a verifier agent: give it the diff, the file, and the candidate. Returns **CONFIRMED / PLAUSIBLE / REFUTED**.

**PLAUSIBLE by default** — only refute when you can quote the code proving it impossible:

- BC platform fact provably closes the gap (e.g., "Reset() does not clear SetAutoCalcFields — confirmed")
- The scenario requires deliberate sabotage, not realistic mistake
- The guard is already in the new code — cite the line

**REFUTED** examples from real use:

- "SetLoadFields breaks SetRange filter" → REFUTED (SQL WHERE is server-side, unaffected by SetLoadFields)
- "UserCancelledErr: Label '' translation risk" → REFUTED (no XLIFF entry; BC fallback is always empty string)
- "SetAutoCalcFields cleared by Reset()" → REFUTED (BC Reset() clears filter state only, not auto-calc mask)

Keep CONFIRMED and PLAUSIBLE. Drop REFUTED.

______________________________________________________________________

## Output

```json
[
  {
    "file": "path/to/file.al",
    "line": 123,
    "summary": "one-sentence statement of the bug",
    "failure_scenario": "concrete inputs/state → wrong output/crash or maintenance cost"
  }
]
```

Ranked most-severe first. Cap at 10.

______________________________________________________________________

## BC AL Platform Invariants (for verifiers)

| Claim                                                                                           | True/False                                                                                                                                  |
| ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| `Reset()` clears `SetAutoCalcFields`                                                            | **False** — SetAutoCalcFields persists for the variable's lifetime                                                                          |
| `SetLoadFields` breaks `SetRange` SQL filters                                                   | **False** — SQL WHERE is server-side; SetLoadFields only restricts which columns are hydrated into the AL variable                          |
| `FlowFilter` (`SetRange("Location Filter", ...)`) before `FindSet` excludes records             | **False** — FlowFilters only scope FlowField computation; they do not filter the indexed record set                                         |
| `SetAutoCalcFields` set on one record instance applies to all instances of the same record type | **False** — it is per-variable; passing the record as a `var` parameter shares the state, but a separate local variable does not inherit it |
| `Error('')` and `Error(Label '')` behave identically at runtime (no translation exists)         | **True** (when no XLIFF target exists) — BC fallback is the source string, which is empty                                                   |

______________________________________________________________________

## Example findings (from June 2026 quality pass)

| Angle | Finding                                                                                                                                | Verdict   |
| ----- | -------------------------------------------------------------------------------------------------------------------------------------- | --------- |
| B + C | `TransferFromRetailLine` deleted `CalcFields("Reserved Qty. (Base)")` — safe for the one internal caller, breaks for any direct caller | PLAUSIBLE |
| B + C | `TransferFromRetailLine` deleted `CalcFields("Posting Date")` — same root cause, Due Date = 0D in planning                             | PLAUSIBLE |
| E + F | `PreviousTotalRetailVATDifference` write-only; `CalcSums` runs per recalc; `#pragma AA0206` hides the dead code                        | CONFIRMED |
| D + G | `SetupNotFoundErr: Label '...'` duplicated in 5 codeunits instead of shared helper                                                     | CONFIRMED |
| G     | `Session.LogMessage(Warning)` per ProcessRedemption() call, no throttle                                                                | PLAUSIBLE |
| E     | `PickUser` two sequential Gets vs. one Get with both fields                                                                            | PLAUSIBLE |
| A     | `SetLoadFields` breaks `SetRange` location filter                                                                                      | REFUTED   |
| A     | `UserCancelledErr: Label ''` translation risk                                                                                          | REFUTED   |
| A     | `SetAutoCalcFields` cleared by `Reset()` across 5 loops                                                                                | REFUTED   |

______________________________________________________________________

## Related

- `../../.claude/rules/task_assessment.md` — Pre-Task Assessment Gate (scan available tools before starting any review; use specialized tools first)
