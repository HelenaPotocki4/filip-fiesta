# Teachable Moment #11: Test Creation Without Understanding (Feb 11, 2026)

**This is the CONCISE version for copilot-instructions.md**\
**Full narrative**: Archive in TM_11_TEST_CREATION_FULL.md (if needed)

______________________________________________________________________

## 🚨 THE PROBLEM

Created 871 lines of tests that compiled but were fundamentally broken - 0 errors collected at runtime.

**User Reaction**: "Jesus this is not all right... you are using mock data all wrong"

______________________________________________________________________

## 🔍 ROOT CAUSE

**Didn't check existing tests first. Created fake data without proper setup.**

Errors:

1. ❌ Manual `Init/Insert` instead of Library methods
1. ❌ Fake codes without real records (Location "FAKE" without actual BC Location)
1. ❌ Didn't read test documentation (TEST_ENHANCEMENT_MICROSOFT_LIBRARIES.md exists!)
1. ❌ Imagined table fields that don't exist
1. ❌ Didn't understand validator's actual logic
1. ❌ Violated "empty database" testing principle

______________________________________________________________________

## ✅ THE SOLUTION

**Check existing tests FIRST. Use Microsoft Library methods. Understand code being tested.**

```al
// ❌ WRONG - Manual creation
RetailLocation.Init();
RetailLocation.Code := 'FAKE';  // Just a string!
RetailLocation.Insert(True);  // Violates referential integrity

// ✅ CORRECT - Use Library
LibraryRetail.CreateRetailLocation(RetailLocation);
// This calls:
//   LibraryWarehouse.CreateLocationWithInventoryPostingSetup(Location)
//   Links Retail Location to actual BC Location
//   Sets up posting groups
//   Ensures referential integrity
```

______________________________________________________________________

## 📚 DO'S

- ✅ **Find existing tests FIRST** - Learn project patterns before writing new tests
- ✅ **Read test documentation** - Check `docs/test-scenarios/TEST_ENHANCEMENT_MICROSOFT_LIBRARIES.md`
- ✅ **Use LibraryRetail methods** - `CreateRetailHeader()`, `CreateRetailLine()`, not manual Init/Insert
- ✅ **Use Microsoft libraries** - LibraryInventory, LibrarySales, LibraryERM, LibraryRandom
- ✅ **Verify table structure** - Check actual table fields before writing tests
- ✅ **Understand code being tested** - Read what it ACTUALLY validates, not assumptions
- ✅ **Empty database principle** - Create ALL data, assume nothing exists
- ✅ **Compile with error counting** - Apply TM #10 pattern before reporting done

______________________________________________________________________

## ❌ DON'TS

- ❌ **Manual Init/Insert** - Violates referential integrity, breaks at runtime
- ❌ **Fake codes without real records** - Location must exist in BC, Customer must exist
- ❌ **Skip existing test review** - You'll miss project patterns and Library usage
- ❌ **Assume what code does** - Verify actual behavior, don't imagine
- ❌ **Imagine table fields** - Check actual table definition
- ❌ **Report success without runtime test** - Compilation ≠ Working tests
- ❌ **Create test data from scratch** - Use Library methods that handle setup correctly

______________________________________________________________________

## 🔍 TEST DATA CREATION HIERARCHY

```
Level 1: Manual (WRONG)
  RetailLocation.Init(); RetailLocation.Code := 'FAKE'; Insert();
  → Violates integrity, no BC Location exists

Level 2: Basic Library (BETTER)
  LibraryWarehouse.CreateLocation(Location);
  → Creates BC Location but no retail setup

Level 3: Complete Library (CORRECT)
  LibraryRetail.CreateRetailLocation(RetailLocation);
  → Creates BC Location + Retail Location + Posting groups + Setup
  → Referential integrity maintained
```

______________________________________________________________________

## 📋 MANDATORY CHECKLIST

**Before writing ANY tests:**

- [ ] Found and reviewed existing tests in same area
- [ ] Read `docs/test-scenarios/TEST_ENHANCEMENT_MICROSOFT_LIBRARIES.md`
- [ ] Checked actual table structure being tested
- [ ] Understood what code ACTUALLY validates/does
- [ ] Know which Library methods to use

**During test creation:**

- [ ] Using LibraryRetail, LibraryInventory, LibrarySales
- [ ] Creating actual records (not fake codes)
- [ ] Following AAA pattern (Arrange, Act, Assert)
- [ ] Tests work on empty database

**After test creation:**

- [ ] Compiled with error counting (TM #10)
- [ ] Verified zero compilation errors
- [ ] Documented any known runtime issues
- [ ] Ready for actual testing in BC environment

______________________________________________________________________

## 🔗 WHEN TO READ FULL DOCUMENTATION

**Before implementing ANY tests**:

- Read: `docs/test-scenarios/TEST_ENHANCEMENT_MICROSOFT_LIBRARIES.md`
- See: How to use LibraryRetail, LibraryInventory, LibrarySales
- Understand: Empty database principle and referential integrity

**When tests compile but fail at runtime**:

- Check: Are you using Library methods?
- Verify: Do required records exist (Location, Customer, Item)?
- Fix: Replace manual creation with Library methods

______________________________________________________________________

**Created**: Feb 11, 2026\
**Impact**: HIGH - Prevents wasting hours on fundamentally broken tests\
**Status**: Concise version for instructions (50 lines), full analysis available if needed

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_11_TEST_CREATION_WITHOUT_UNDERSTANDING.md`
