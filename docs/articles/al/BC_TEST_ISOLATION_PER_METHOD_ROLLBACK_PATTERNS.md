# BC Test Isolation — Per-Method Rollback Patterns

**Category**: 🎯 Patterns
**Doc Type**: AL Language
**Tags**: AL Language, Business Central, test isolation, IsInitialized, per-method rollback, SingleInstance, posting setup, General Posting Setup, item journal, No. Series, seeding gap, ambient state, Test Runner, LibraryERM, test codeunit, Initialize
**Date Added**: 2026-06-27

______________________________________________________________________

## Overview

`Test Runner - Isol. Codeunit` (CU 130450) rolls back each test method's DB transaction at the
end of that method. AL variables in SingleInstance codeunits — including `IsInitialized`,
cached posting setup records, and library codeunit state — are **not** rolled back. They persist
in memory across all methods in the test session.

This mismatch between memory state and DB state causes a family of failures that share a common
root: seeded records vanish from DB while in-memory flags say they still exist.

This article covers four distinct failure modes from this root cause and their fixes.

______________________________________________________________________

## Pattern 1 — `IsInitialized` Rollback Detection

### The Problem

After the first test method runs and commits `Initialize()`, `IsInitialized` is `true`. After
the per-method DB rollback, all records seeded by `Initialize()` are gone — but `IsInitialized`
stays `true`. The second test method skips `Initialize()` and fails when it tries to use
rolled-back records.

```al
local procedure Initialize()
begin
    if IsInitialized then exit;           // TRUE after method 1 — skips setup
    LibraryRetail.InitializeRetailSetup();
    RetailLocationCode := LibraryRetail.CreateRetailLocation();
    IsInitialized := true;
end;
```

### Fix — Sentinel Record Check Before the Guard

```al
var
    IsInitialized: Boolean;
    RetailLocationCode: Code[20];  // codeunit-level — survives rollback in memory

local procedure Initialize()
var
    RetailLocation: Record "Retail Location-RetBET";
begin
    // Rollback detection: flag persists but record was rolled back
    if IsInitialized and not RetailLocation.Get(RetailLocationCode) then
        IsInitialized := false;

    if IsInitialized then exit;

    LibraryRetail.InitializeRetailSetup();
    RetailLocationCode := LibraryRetail.CreateRetailLocation();
    IsInitialized := true;
end;
```

**When required**: any test codeunit using `Test Runner - Isol. Codeunit` that does NOT call
`Commit()` inside `Initialize()` and seeds records that later methods re-use.

**What does NOT work**: checking `IsInitialized` alone (it stays `true` across rollbacks);
using a local variable for `RetailLocationCode` (`Get('')` never finds anything, so detection
always fires unnecessarily).

______________________________________________________________________

## Pattern 2 — SingleInstance Library State Crosses Codeunit Boundaries

### The Problem

Library helper codeunits (e.g. `LibraryRetailRetBET`, CU 90910) are often SingleInstance. Their
state (`PostingSetupInitialized`, cached `SharedGeneralPostingSetup`) persists not just across
methods in one test codeunit but across **all test codeunits** in the same test session.

Scenario: test codeunit A runs, seeds posting setup, per-method rollbacks clear the DB records.
Test codeunit B starts — `PostingSetupInitialized` is `true` (from A), so `InitializeSharedPostingSetup()`
exits immediately. B's items get cached Gen. Prod. Posting Group values that no longer exist in DB.

### Fix — `ResetSharedPostingSetup()` at the Top of Every `Initialize()`

```al
local procedure Initialize()
begin
    // Must be BEFORE IsInitialized guard — clears cross-codeunit stale state
    LibraryRetail.ResetSharedPostingSetup();

    if IsInitialized then exit;  // for Commit()-based codeunits
    // OR rollback detection first for non-Commit codeunits (see Pattern 1)

    // ... full setup ...
    IsInitialized := true;
end;
```

`ResetSharedPostingSetup()` sets `PostingSetupInitialized := false` and clears cached records,
forcing `InitializeSharedPostingSetup()` to re-read from the current DB state.

**Placement**: always BEFORE the `IsInitialized` guard — it must clear stale library state even
when the codeunit considers itself already initialized.

**Audit check**: grep for `CreatePostableItemNo` or `CreateItem(` in test codeunits and verify
each one has `ResetSharedPostingSetup()` in `Initialize()`.

______________________________________________________________________

## Pattern 3 — Item Journal Needs the `('', GenProd)` Posting Setup Entry

### The Problem

`LibraryERM.FindGeneralPostingSetupInvtFull` finds the first General Posting Setup with all
inventory accounts. Depending on DB state it may return a record with a non-blank Gen. Bus.
Posting Group (e.g. `'DOMESTIC'`). Items get `Gen. Prod. Posting Group = 'GU00000004'`.

**Sales posting** uses the customer's Gen. Bus. (`'DOMESTIC'`) → lookup `('DOMESTIC', 'GU00000004')` → found.

**Item journal posting** (inventory adjustment) uses **blank** Gen. Bus. → lookup `('', 'GU00000004')` → **not found** → error.

BC's `Item Jnl.-Post Line` (CU 22) always passes blank Gen. Bus. Posting Group for inventory
adjustments. Test setup that only creates `('DOMESTIC', 'GU00000004')` is insufficient.

### Fix — Ensure `('', GenProd)` After `FindGeneralPostingSetupInvtFull`

```al
local procedure InitializeSharedPostingSetup()
var
    BlankBusSetup: Record "General Posting Setup";
begin
    if PostingSetupInitialized then exit;

    LibraryERM.SetSearchGenPostingTypeSales();
    LibraryERM.FindGeneralPostingSetupInvtFull(SharedGeneralPostingSetup);
    LibraryERM.FindVATPostingSetupInvt(SharedVATPostingSetup);

    // ... add any missing inventory accounts ...

    // Ensure ('', GenProd) entry — item journal posting uses blank Gen. Bus.
    if not BlankBusSetup.Get('', SharedGeneralPostingSetup."Gen. Prod. Posting Group") then begin
        BlankBusSetup := SharedGeneralPostingSetup;
        BlankBusSetup."Gen. Bus. Posting Group" := '';
        BlankBusSetup.Insert(true);
    end;

    PostingSetupInitialized := true;
end;
```

Combined with `ResetSharedPostingSetup()` in every `Initialize()` (Pattern 2), this entry is
guaranteed to exist when `PostItemJournalLine` is called.

______________________________________________________________________

## Pattern 4 — No. Series Seeding Gap (Ambient State Masking)

### The Problem

`Initialize()` calls `UpdateSetupNoSeriesCode` for the No. Series fields it explicitly knew
about — but not for every `Code[20]` field in the setup table. Other No. Series fields retain
their pre-committed ambient values from the BC container.

**Diagnostic signal**: "only the Nth test fails." Earlier tests rely on pre-committed records
that happened to have the missing field populated. After enough per-method rollbacks cause
`Initialize()`'s `Modify()` to overwrite the setup record without re-seeding the gap, the
field is empty and the Nth test fails.

The failure only surfaces when all three hold simultaneously:

1. `Initialize()` modifies the setup record via `Modify()`
1. The missing field had ambient data (not from `Initialize()`)
1. A per-method rollback or fresh container overwrites the ambient state

In a developer environment with accumulated BC container state, condition 3 may never occur —
making this gap invisible until a CI run or container rebuild.

### Fix — Seed Every No. Series Field in the Setup Table

```al
// Replace YourSetupTable and field names with your own setup table and fields.
procedure InitializeYourSetup()
begin
    // Seed EVERY Code[20] No. Series field — not just the ones tests use today.
    LibraryUtility.UpdateSetupNoSeriesCode(DATABASE::"YourSetupTable", YourSetup.FieldNo("Invoice Nos."));
    LibraryUtility.UpdateSetupNoSeriesCode(DATABASE::"YourSetupTable", YourSetup.FieldNo("Credit Memo Nos."));
    LibraryUtility.UpdateSetupNoSeriesCode(DATABASE::"YourSetupTable", YourSetup.FieldNo("Quote Nos."));
    LibraryUtility.UpdateSetupNoSeriesCode(DATABASE::"YourSetupTable", YourSetup.FieldNo("Blanket Order Nos."));
    // ... all other Nos. fields ...
end;
```

**Inventory audit procedure** — run when adding any new test that touches the setup table:

1. Open the setup table AL file (e.g. `YourSetupTable.Table.al`)
1. Find all `Code[20]` fields ending in `Nos.`
1. Verify `InitializeSetup()` calls `UpdateSetupNoSeriesCode` for each one
1. Add any missing calls — before a test hits it in a clean environment

______________________________________________________________________

## Combined `Initialize()` Template

```al
var
    IsInitialized: Boolean;
    RetailLocationCode: Code[20];

local procedure Initialize()
var
    RetailLocation: Record "Retail Location-RetBET";
begin
    // 1. Reset cross-codeunit library state (ALWAYS first)
    LibraryRetail.ResetSharedPostingSetup();

    // 2. Rollback detection for non-Commit codeunits
    if IsInitialized and not RetailLocation.Get(RetailLocationCode) then
        IsInitialized := false;

    // 3. Guard
    if IsInitialized then exit;

    // 4. Seed
    LibraryRetail.InitializeRetailSetup();
    RetailLocationCode := LibraryRetail.CreateRetailLocation();
    IsInitialized := true;
end;
```

For Commit()-based codeunits (those that call `Commit()` in `Initialize()`): omit step 2
(committed data survives rollback, so sentinel check is unnecessary). Keep step 1.

______________________________________________________________________

## Related

- `TM_88_ISINITIALIZED_ROLLBACK_DETECTION.md` — the IsInitialized failure as a standalone TM
- `TM_89_TEST_SETUP_NO_SERIES_GAPS.md` — seeding ALL No. Series fields (related test setup gap)
