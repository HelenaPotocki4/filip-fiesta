# TM #53: AL Tests — Set Up INPUT Data, Never Pre-Set COMPUTED OUTPUT Fields (Apr 2026)

## Problem

`OpenAndCloseShift_SimpleFlow_SetsAllExpectedFields` failed:

```
Assert.AreEqual failed. Expected:<300> (Decimal). Actual:<0> (Decimal).
Closing Float should equal the deposit.
```

The test pre-set `CashRegister."Closing Float" := 300;` before calling `CloseShiftSimple()`.
After the call, `Closing Float` was 0.

## Root Cause

`CloseShiftSimple()` internally calls `CalcExpectedCash()`, which:

1. Filters `Retail Cash Reg. Ledger` by `Session ID`
1. Sums all ledger entries for that session
1. **Overwrites** `Closing Float` with the computed sum

The test pre-set the *output* field (300), but the procedure overwrote it with the *computed* value (0 — because no ledger entries existed).

## Fix

Simulate the production input flow — create the ledger entries that `CalcExpectedCash()` will find:

```al
// ❌ WRONG — pre-setting the output field that the procedure overwrites
CashRegister."Closing Float" := 300;
RetailClosingShift.CloseShiftSimple(CashRegister);
// CloseShiftSimple → CalcExpectedCash → queries ledger → finds 0 entries → writes 0!
Assert.AreEqual(300, CashRegister."Closing Float", '...');  // FAILS: actual = 0

// ✅ CORRECT — set up input data that drives the computation
CashRegister."Session ID" := CreateGuid();     // bind ledger entries to this session
CashLedgerMgt.PostOpeningFloat(CashRegister);  // creates a ledger entry for 300
RetailClosingShift.CloseShiftSimple(CashRegister);
// CloseShiftSimple → CalcExpectedCash → finds ledger entry → writes 300 ✓
Assert.AreEqual(300, CashRegister."Closing Float", '...');  // PASSES
```

## Rule

> **Test procedures by setting up the INPUT conditions that drive computation — never by pre-setting the OUTPUT fields that the procedure will compute.**

### When a procedure computes a field, you must:

1. Identify what inputs drive the computation (ledger entries, posted records, setup values)
1. Create those inputs in a realistic way (PostOpeningFloat, library methods, Insert with real data)
1. Call the procedure under test
1. Assert the output field

### Signs you are violating this rule:

- Test sets a field, calls a procedure, then asserts the same field
- The asserted field is calculated/aggregated inside the procedure
- The procedure calls `CalcXxx()`, `SumXxx()`, or filters related tables

## Affected Code

- `Be-Terna Retail.Test/test/OpeningShiftTestRetBET.Codeunit.al` — `OpenAndCloseShift_SimpleFlow_SetsAllExpectedFields`
- `Be-Terna Retail/src/CashRegister/Codeunits/RetailClosingShiftRetBET.Codeunit.al` — `CloseShiftSimple` → `CalcExpectedCash`

## Related

- TM #35: AL Test `Validate()` vs `:=` — use `:=` in tests when only the value is needed
- TM #11: Use Library methods for test setup, not fake data
