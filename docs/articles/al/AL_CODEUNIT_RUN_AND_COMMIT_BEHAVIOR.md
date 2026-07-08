# AL Language: Codeunit.Run() and Transaction Commit Behavior

**Doc Type**: AL Language

**Applies To**: AL Language, Microsoft Dynamics 365 Business Central\
**Created**: 2026-02-07\
**Last Updated**: 2026-02-07\
**Status**: ✅ Verified with BC 27+

______________________________________________________________________

## 🎯 Purpose

Understanding how `Codeunit.Run()` handles transaction commits and how to control commit behavior in AL Language posting procedures.

______________________________________________________________________

## 🔴 CRITICAL: Codeunit.Run() IMPLICITLY COMMITS

**From Microsoft Documentation:**

> "**The transaction that the codeunit contains is always committed** due to the Boolean return value."

> "When the return value of the Codeunit.Run method is used, for example using the `if Codeunit.Run() then` pattern, **any changes done to the database will be committed at the end of the codeunit**, unless an error occurs."

**Reference**: [Codeunit.Run Method](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/codeunit/codeunit-run-method)

______________________________________________________________________

## ⚠️ Why This Matters

### Problem Scenarios

**1. Transaction Control Loss**

```al
// ❌ WRONG - Implicit commit, cannot rollback
if PostingCodeunit.Run(SalesHeader) then
    Message('Posted')
else
    Error('Failed');  // Too late - already committed!
```

**2. ReadIsolation Test Failures**

```al
// ❌ WRONG - Commits in ReadIsolation test
[Test]
procedure TestPosting()
begin
    if Poster.Run(Header) then;  // Commits! Test isolation broken
end;
```

**3. Multi-Phase Posting Breaks**

```al
// ❌ WRONG - Commits after Phase 1, cannot rollback Phase 2 errors
if Phase1Poster.Run(Header) then;  // Committed
if Phase2Poster.Run(Header) then;  // If this fails, Phase 1 already committed!
```

______________________________________________________________________

## ✅ Solution Patterns

### Pattern 1: Use SuppressCommit Flag (When Delegating to Legacy Code)

**Best Practice for Calling Legacy AL Posting Codeunits**

```al
// In calling code (orchestrator):
procedure ExecutePosting(var Header: Record "My Header"; PreviewMode: Boolean)
var
    PostingCodeunit: Codeunit "My Posting Codeunit";
begin
    // Do some validation or setup work
    ValidateHeader(Header);
    
    // STEP 1: Commit BEFORE calling Run() (MS requirement)
    // "If you're already in a transaction you must commit first"
    if not PreviewMode then
        Commit();
    
    // STEP 2: Set SuppressCommit to prevent commit at END of codeunit
    PostingCodeunit.SetSuppressCommit(true);
    
    // STEP 3: Run() - starts NEW transaction, will try to commit at end
    // But codeunit respects SuppressCommit flag and skips commit
    if not PostingCodeunit.Run(Header) then
        Error(GetLastErrorText());
    
    // STEP 4: Continue with remaining work (same transaction)
    PostGLEntries(Header);
    
    // STEP 5: Final commit (controlled by caller)
    if not SuppressCommit then
        Commit();
end;

// In posting codeunit (legacy code):
codeunit 50100 "My Posting Codeunit"
{
    TableNo = "My Header";
    
    var
        SuppressCommit: Boolean;
    
    trigger OnRun()
    begin
        // ... posting logic ...
        
        // Commit ONLY if not suppressed
        if not SuppressCommit then
            Commit();
    end;
    
    procedure SetSuppressCommit(NewValue: Boolean)
    begin
        SuppressCommit := NewValue;
    end;
}
```

**How It Works**:

1. Caller commits BEFORE `Run()` (clears existing transaction)
1. `Run()` starts NEW transaction (clean state)
1. Caller sets `SuppressCommit = true` before calling
1. `Run()` executes posting logic
1. `Run()` tries to commit at end, but codeunit checks flag and skips
1. Caller has control over when to commit

**Why BOTH commits are needed**:

- ✅ Commit BEFORE Run() - MS requirement (clean transaction start)
- ✅ SuppressCommit flag - Prevents commit at codeunit END (maintain control)

______________________________________________________________________

### Pattern 2: Direct Procedure Calls (Preferred for New Code)

**Avoid Codeunit.Run() entirely**

```al
// ✅ GOOD - Direct call, full control
procedure ExecutePosting(var Header: Record "My Header")
var
    PostingCodeunit: Codeunit "My Posting Codeunit";
begin
    // Call posting method directly (no Run, no implicit commit)
    PostingCodeunit.Post(Header, SuppressCommit, PreviewMode);
    
    // Commit HERE (explicit control)
    if not SuppressCommit then
        Commit();
end;

// Posting codeunit with public method
codeunit 50100 "My Posting Codeunit"
{
    procedure Post(var Header: Record "My Header"; SuppressCommit: Boolean; PreviewMode: Boolean)
    begin
        // ... posting logic ...
        
        // No automatic commit - caller decides
        if not SuppressCommit then
            Commit();
    end;
}
```

**Advantages**:

- ✅ No implicit commits
- ✅ Clear transaction boundaries
- ✅ Easier to test
- ✅ Better for multi-phase workflows

______________________________________________________________________

### Pattern 3: CommitBehavior Attribute (BC 24+)

**Control commit behavior declaratively**

```al
[CommitBehavior(CommitBehavior::Ignore)]
codeunit 50100 "My Posting Codeunit"
{
    trigger OnRun()
    begin
        // ... posting logic ...
        // Codeunit.Run() implicit commit is IGNORED
    end;
}
```

**Note**: `CommitBehavior::Ignore` does NOT affect explicit `Commit()` calls inside the codeunit.

**Reference**: [CommitBehavior Attribute](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/attributes/devenv-commitbehavior-attribute)

______________________________________________________________________

## 📋 Posting Best Practices: When to Commit

**General Rule**: Commit **sparingly** - only at start and end of posting workflow.

### Commit Points in Posting

**Standard BC Posting Pattern** (from Gen. Jnl.-Post Line, Sales-Post, etc.):

```al
procedure Post(var Header: Record "My Header")
begin
    // 1. Optional: Commit at START (clear previous locks)
    if not PreviewMode then
        Commit();
    
    // 2. LONG TRANSACTION - No commits during posting
    Validate(Header);
    CreatePostedHeaders(Header);
    ProcessLines(Header);
    PostToGL(Header);
    PostInventory(Header);
    CreateLedgerEntries(Header);
    UpdateSourceDocument(Header);
    
    // 3. Commit at END (finalize transaction)
    if not SuppressCommit then
        Commit();
end;
```

**Why This Pattern?**

1. **Initial Commit** (optional):

   - Releases locks from previous operations
   - Ensures clean transaction start
   - Used in batch posting scenarios

1. **No Commits During Posting**:

   - ✅ All-or-nothing transaction (ACID compliance)
   - ✅ Can rollback on error
   - ✅ Maintains data consistency
   - ✅ Better performance (bulk inserts work)

1. **Final Commit**:

   - Commits entire posting as one transaction
   - Makes changes permanent
   - Releases all locks

______________________________________________________________________

## 🚀 Bulk Insert Optimization

BC automatically buffers `INSERT` calls and sends them to SQL Server in a single batch at `Commit()`. Calling `FindLast()` (or any `FIND`/`CALC` method) on the insert-target table inside a loop forces a per-iteration flush, negating the benefit. See [`AL_PERFORMANCE_BULK_INSERT_OPTIMIZATION.md`](AL_PERFORMANCE_BULK_INSERT_OPTIMIZATION.md) for the full list of flush triggers, bypass conditions (BLOB fields, AutoIncrement, INSERT return value), and the correct hoisted-counter pattern.

______________________________________________________________________

## 🧪 Testing Considerations

### ReadIsolation Tests

**Problem**: `Codeunit.Run()` commits break test isolation

**Solution 1**: Use SuppressCommit pattern

```al
[Test]
procedure TestPosting()
var
    Poster: Codeunit "My Posting Codeunit";
begin
    Poster.SetSuppressCommit(true);  // ✅ Prevent commit
    Poster.Run(Header);
end;
```

**Solution 2**: Call posting methods directly

```al
[Test]
procedure TestPosting()
var
    Poster: Codeunit "My Posting Codeunit";
begin
    Poster.Post(Header, true, false);  // ✅ SuppressCommit = true
end;
```

______________________________________________________________________

## 📊 Comparison: Run() vs Direct Call

| Aspect                  | `Codeunit.Run()`                | Direct Procedure Call |
| ----------------------- | ------------------------------- | --------------------- |
| **Implicit Commit**     | ✅ Yes (always)                 | ❌ No                 |
| **Error Handling**      | Returns Boolean                 | Can use try-catch     |
| **Transaction Control** | Limited                         | Full control          |
| **Test-Friendly**       | ❌ No (commits break isolation) | ✅ Yes                |
| **Performance**         | Same                            | Same                  |
| **Best Practice**       | Legacy/compatibility            | Modern AL code        |

______________________________________________________________________

## 🎯 When to Use Each Pattern

### Use `Codeunit.Run()` When:

- ✅ Calling legacy BC codeunits (Gen. Jnl.-Post Line, Sales-Post)
- ✅ Need Boolean return for success/failure
- ✅ External transaction control (set SuppressCommit first)

### Use Direct Calls When:

- ✅ Writing new AL code
- ✅ Need full transaction control
- ✅ Writing testable code
- ✅ Multi-phase workflows
- ✅ Better error handling needed

______________________________________________________________________

## 🔍 Debugging Commit Issues

### Symptoms of Unwanted Commits

1. **Tests fail in ReadIsolation mode**

   - Error: "Cannot commit in ReadIsolation"
   - Cause: `Codeunit.Run()` implicit commit

1. **Cannot rollback partial posting**

   - Phase 1 succeeds, Phase 2 fails
   - Phase 1 already committed (cannot undo)

1. **Bulk inserts not working**

   - Performance slow
   - Cause: Commits inside loop

______________________________________________________________________

### How to Find Commits

**Search for commit points:**

```al
// Find explicit commits
Commit();

// Find implicit commits (Codeunit.Run with return value)
if Codeunit.Run(...)
Success := Codeunit.Run(...)

// Find flush points (break bulk inserts)
Record.FindLast()
Record.Modify()
Record.Delete()
```

______________________________________________________________________

## 📚 References

- [Codeunit.Run Method](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/codeunit/codeunit-run-method)
- [Optimize SQL Bulk Inserts](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/administration/optimize-sql-bulk-inserts)
- [CommitBehavior Attribute](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/attributes/devenv-commitbehavior-attribute)
- [Record.Consistent Method](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/record/record-consistent-method)

______________________________________________________________________

## 📝 Summary

**Key Takeaways**:

1. ✅ **Codeunit.Run() ALWAYS commits** (unless prevented)
1. ✅ **Use SuppressCommit pattern** for transaction control
1. ✅ **Commit sparingly** - start and end only
1. ✅ **Avoid FIND/MODIFY inside insert loops** (breaks bulk inserts)
1. ✅ **Prefer direct calls** for new code (no implicit commits)
1. ✅ **Test with ReadIsolation** to catch unwanted commits

______________________________________________________________________

**Last Updated**: 2026-02-07\
**Verified With**: Business Central 27.0+
