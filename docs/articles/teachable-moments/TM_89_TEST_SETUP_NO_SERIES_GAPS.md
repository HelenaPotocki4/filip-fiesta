# TM #89 — Test Setup Must Seed ALL No. Series Fields, Not Just the Ones You Know You Use

**Doc Type**: Teachable Moment
**Tags**: AL Language, Business Central, test isolation, No. Series, Initialize, InitializeRetailSetup, setup table, seeding gap, ambient state, test order dependency, LibraryUtility
**Date Added**: 2026-06-27

______________________________________________________________________

## What Happened

CU 90956 4th test (`AlreadyCancelledQuote_ServiceRun_NoError`) failed with:

```text
Quote Nos. must have a value in Retail Setup: Primary Key=. It cannot be zero or empty.
```

Tests 1–3 in the same codeunit created retail quotes without error.

______________________________________________________________________

## Root Cause

`LibraryRetailRetBET.InitializeRetailSetup()` seeded No. Series for Invoice, Credit Memo,
Posted Invoice, and Posted Credit Memo — but **not** for `Quote Nos.`

Tests 1–3 passed because the BC container had pre-existing Retail Setup from prior configuration
with `Quote Nos.` already populated. After 3 per-method rollbacks, `InitializeRetailSetup()`'s
`Modify()` overwrote the Retail Setup record without restoring `Quote Nos.`. The 4th test saw
an empty field.

**The pattern**: "only the Nth test fails" is a classic sign of **ambient DB state masking a
seeding gap**. Earlier tests rely on pre-committed records that happened to have the missing
field. Once those records are overwritten without re-seeding the gap, the failure appears.

______________________________________________________________________

## Fix — Seed All Document-Type No. Series

In your `InitializeSetup()` procedure, call `UpdateSetupNoSeriesCode` for every `Code[20]`
No. Series field in the setup table that any test may use.

```al
// Replace DATABASE::"YourSetupTable" and FieldNo("...") with your own setup table and fields.
procedure InitializeYourSetup()
begin
    // ... existing seeding ...
    LibraryUtility.UpdateSetupNoSeriesCode(DATABASE::"YourSetupTable", YourSetup.FieldNo("Invoice Nos."));
    LibraryUtility.UpdateSetupNoSeriesCode(DATABASE::"YourSetupTable", YourSetup.FieldNo("Credit Memo Nos."));
    LibraryUtility.UpdateSetupNoSeriesCode(DATABASE::"YourSetupTable", YourSetup.FieldNo("Posted Invoice Nos."));
    LibraryUtility.UpdateSetupNoSeriesCode(DATABASE::"YourSetupTable", YourSetup.FieldNo("Posted Credit Memo Nos."));
    LibraryUtility.UpdateSetupNoSeriesCode(DATABASE::"YourSetupTable", YourSetup.FieldNo("Quote Nos."));         // was missing
    LibraryUtility.UpdateSetupNoSeriesCode(DATABASE::"YourSetupTable", YourSetup.FieldNo("Blanket Order Nos.")); // was missing
end;
```

______________________________________________________________________

## Inventory Audit

After adding fields, check the setup table for remaining unseeded No. Series:

1. Open your setup table AL file (e.g. `YourSetupTable.Table.al`)
1. Find all `Code[20]` fields ending in `Nos.`
1. For each: verify `InitializeSetup()` calls `UpdateSetupNoSeriesCode` for it
1. Add any missing calls — before a test hits it in a clean environment

______________________________________________________________________

## Why This Is Easy to Miss

The gap only surfaces when **all** of the following hold simultaneously:

1. The setup table is modified by `Initialize()` (via `Modify()`)
1. The missing field had ambient data from a prior state (not from `Initialize()`)
1. A per-method rollback or new test session overwrites the ambient state

In a developer environment with accumulated BC container state, conditions 1+2 mask condition 3
indefinitely. The failure only appears when the container is fresh or after enough rollbacks to
exhaust the ambient state.

______________________________________________________________________

## Related

- `BC_TEST_ISOLATION_PER_METHOD_ROLLBACK_PATTERNS.md` — full isolation pattern guide
- `TM_88_ISINITIALIZED_ROLLBACK_DETECTION.md` — companion: IsInitialized flag not reset on rollback

______________________________________________________________________

## Source

June 2026 — CU 90956 4th test failure; Quote Nos. empty after 3 per-method rollbacks overwrote
the Retail Setup record.

## Links

- 🔗 Concise: `docs/teachable-moments/TM_89_TEST_SETUP_NO_SERIES_GAPS_CONCISE.md`
