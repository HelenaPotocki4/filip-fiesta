# TM #88: `IsInitialized` Stays True After Per-Method DB Rollback (June 2026)

**Doc Type**: Teachable Moment
**Tags**: AL Language, Business Central, test isolation, IsInitialized, per-method rollback, Test Runner, sentinel record
**Date Added**: 2026-06-27

## What Happened

A test codeunit passed the 1st test method, then failed the 2nd with "Gen. Prod. Posting Group
not found" — even though `IsInitialized = true`. The guard fired, skipped `Initialize()`, then
failed when the seeded records (rolled back by the Test Runner) no longer existed.

## Root Cause

`Test Runner - Isol. Codeunit` rolls back each test method's DB transaction. AL codeunit-level
variables — including `IsInitialized` — are **not** rolled back. They persist in memory.

After method 1: `IsInitialized = true` (memory) but seeded records are **gone** (DB rolled back).
Method 2 hits `if IsInitialized then exit`, skips setup, then fails.

## Rule

Add a sentinel record check before the `IsInitialized` guard:

```al
// Replace SentinelRecord and SentinelKeyCode with your own seeded table and key field.
if IsInitialized and not SentinelRecord.Get(SentinelKeyCode) then
    IsInitialized := false;

if IsInitialized then exit;
```

`SentinelKeyCode` must be a **codeunit-level** variable — if local, it would be empty after
method 1 and `Get('')` would always return false (unnecessary resets every method).

## When Required

Any test codeunit that: (1) uses `Test Runner - Isol. Codeunit`, AND (2) does not call
`Commit()` in `Initialize()`, AND (3) seeds records that subsequent methods depend on.

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_88_ISINITIALIZED_ROLLBACK_DETECTION.md`
- 🔗 Related: `docs/articles/teachable-moments/TM_89_TEST_SETUP_NO_SERIES_GAPS.md`
- 🔗 Pattern guide: `docs/articles/al/BC_TEST_ISOLATION_PER_METHOD_ROLLBACK_PATTERNS.md`
