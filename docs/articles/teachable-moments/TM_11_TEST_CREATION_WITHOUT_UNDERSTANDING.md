# Teachable Moment #11: Test Creation Without Understanding (Feb 11, 2026)

**Doc Type**: Teachable Moment
**Tags**: AL Language, Business Central, test creation, LibraryRetail, referential integrity, test setup, testing
**Date Added**: 2026-02-11

______________________________________________________________________

## 🚨 PROBLEM

Created 871 lines of tests that compiled but fundamentally broken. User: "Jesus this is not all right..."

## 🔍 ROOT CAUSE

Didn't check existing tests. Created fake data without proper setup. Violated referential integrity.

## ✅ SOLUTION

Check existing tests FIRST. Use Microsoft Library methods. Understand code being tested.

## 📚 DO'S

- ✅ **Find existing tests FIRST** - Learn project patterns before writing
- ✅ **Read test documentation** - `docs/test-scenarios/TEST_ENHANCEMENT_MICROSOFT_LIBRARIES.md`
- ✅ **Use LibraryRetail methods** - `CreateRetailHeader()`, not manual Init/Insert
- ✅ **Use Microsoft libraries** - LibraryInventory, LibrarySales, LibraryERM
- ✅ **Verify table structure** - Check actual fields
- ✅ **Understand code being tested** - Read actual behavior
- ✅ **Empty database principle** - Create ALL data

## ❌ DON'TS

- ❌ **Manual Init/Insert** - Violates referential integrity
- ❌ **Fake codes without real records** - Location must exist
- ❌ **Skip existing test review** - Miss patterns
- ❌ **Imagine table fields** - Check actual table
- ❌ **Report success without runtime test** - Compilation ≠ Working

## Pattern

```al
// ❌ WRONG
RetailLocation.Init(); RetailLocation.Code := 'FAKE'; Insert();

// ✅ CORRECT
LibraryRetail.CreateRetailLocation(RetailLocation);
```

## 🔗 FULL GUIDE

`docs/test-scenarios/TEST_ENHANCEMENT_MICROSOFT_LIBRARIES.md`

## Source

Observed February 11, 2026. Created 871 lines of AL tests that compiled but violated referential
integrity throughout — no existing test patterns consulted, fake data created manually. User response:
"Jesus this is not all right..." Root fix: always find and read existing tests before writing new ones.
Related guide: `docs/test-scenarios/TEST_ENHANCEMENT_MICROSOFT_LIBRARIES.md`
