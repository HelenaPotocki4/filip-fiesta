# TM #88 — `IsInitialized` Stays True After Per-Method DB Rollback

**Doc Type**: Teachable Moment
**Tags**: AL Language, Business Central, test isolation, IsInitialized, per-method rollback, Test Runner, codeunit, SingleInstance, sentinel record
**Date Added**: 2026-06-27

______________________________________________________________________

## What Happened

A test codeunit passed on the 1st test method, then failed on the 2nd with a "not found"
error on a seeded record — even though `IsInitialized = true`.

The `Initialize()` guard had run correctly on method 1 and set the flag. On method 2 the
guard exited early (`if IsInitialized then exit`). The seeded records were gone but nothing
triggered a re-seed.

______________________________________________________________________

## Root Cause

`Test Runner - Isol. Codeunit` (CU 130450) rolls back each test method's DB transaction at the
end of that method. AL codeunit-level variables — including `IsInitialized` — are **not**
rolled back. They persist in memory across all methods.

After method 1:

- `IsInitialized = true` (in memory — survives rollback)
- Seeded records (retail location, posting setup) are **gone** (rolled back from DB)

Method 2 hits `if IsInitialized then exit` — sees `true`, skips `Initialize()` entirely, then
fails when it tries to use records that no longer exist.

______________________________________________________________________

## Fix — Sentinel Record Check Before the Guard

Before the `if IsInitialized then exit` guard, verify that the key seeded record still exists.
If it doesn't, the DB was rolled back without resetting the flag — reset it.

```al
// Substitute your own seeded record type and primary-key Code field throughout.
// RetailLocation-RetBET and LibraryRetail.* are project-specific examples.
var
    IsInitialized: Boolean;
    SentinelKeyCode: Code[20];  // codeunit-level, survives rollback in memory

local procedure Initialize()
var
    SentinelRecord: Record "YourSeededRecord";  // replace with your seeded table
begin
    if IsInitialized and not SentinelRecord.Get(SentinelKeyCode) then
        IsInitialized := false;

    if IsInitialized then exit;

    LibraryXxx.InitializeSetup();           // replace with your library
    SentinelKeyCode := LibraryXxx.CreateSentinelRecord();
    IsInitialized := true;
end;
```

**Key**: `SentinelKeyCode` must be a **codeunit-level** variable. If it were local to
`Initialize()`, it would be empty (`''`) after method 1, so `Get('')` would never find anything
and the detection would always fire unnecessarily.

______________________________________________________________________

## When This Pattern Is Required

Any test codeunit that:

- Uses `Test Runner - Isol. Codeunit` (per-method DB rollback), AND
- Does **not** call `Commit()` in `Initialize()`, AND
- Seeds records in `Initialize()` that subsequent methods depend on

For Commit()-based codeunits: `Commit()` makes the data survive rollback, so sentinel detection
is not needed.

______________________________________________________________________

## Related

- `BC_TEST_ISOLATION_PER_METHOD_ROLLBACK_PATTERNS.md` — full isolation pattern guide (also
  covers SingleInstance library state and item journal posting setup)
- `TM_89_TEST_SETUP_NO_SERIES_GAPS.md` — companion failure: ambient state masking a seeding gap

______________________________________________________________________

## Source

June 2026 — 2nd test method failure after per-method DB rollback; `IsInitialized = true` but seeded records were gone. Template version: v2.37.0.

## Links

- 🔗 Concise: `docs/teachable-moments/TM_88_ISINITIALIZED_ROLLBACK_DETECTION_CONCISE.md`
