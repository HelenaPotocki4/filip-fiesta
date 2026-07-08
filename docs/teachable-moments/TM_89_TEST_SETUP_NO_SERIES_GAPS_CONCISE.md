# TM #89: Test Setup Must Seed ALL No. Series Fields, Not Just the Ones You Know You Use (June 2026)

**Doc Type**: Teachable Moment
**Tags**: AL Language, Business Central, test isolation, No. Series, Initialize, setup table, seeding gap, ambient state, test order dependency
**Date Added**: 2026-06-27

## What Happened

The 4th test in a codeunit failed with "Quote Nos. must have a value" — while tests 1–3 passed.
`InitializeRetailSetup()` seeded Invoice, Credit Memo, Posted Invoice, and Posted Credit Memo
No. Series — but not `Quote Nos.` Tests 1–3 used ambient BC container data with the field
already populated. After 3 per-method rollbacks overwrote the Retail Setup record, the 4th test
saw an empty field.

## Root Cause

**Ambient DB state masking a seeding gap.** The pattern: "only the Nth test fails" is a sign that
earlier tests relied on pre-committed records that happened to have the missing field. Once those
records are overwritten by `Initialize()`'s `Modify()` without re-seeding the gap, the failure
appears.

Developer environments with accumulated container state hide this permanently until the container
is fresh or enough rollbacks exhaust the ambient data.

## Rule

In your `InitializeSetup()` procedure, call `UpdateSetupNoSeriesCode` for **every** `Code[20]`
No. Series field in the setup table that any test may use — not just the ones you wrote tests
for today.

**Inventory audit checklist** when a new test touches the setup table:
1. Open the setup table `.al` file
2. Find all `Code[20]` fields ending in `Nos.`
3. Verify `InitializeSetup()` calls `UpdateSetupNoSeriesCode` for each
4. Add any missing calls — before a test hits it in a clean environment

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_89_TEST_SETUP_NO_SERIES_GAPS.md`
- 🔗 Related: `docs/articles/teachable-moments/TM_88_ISINITIALIZED_ROLLBACK_DETECTION.md`
- 🔗 Pattern guide: `docs/articles/al/BC_TEST_ISOLATION_PER_METHOD_ROLLBACK_PATTERNS.md`
