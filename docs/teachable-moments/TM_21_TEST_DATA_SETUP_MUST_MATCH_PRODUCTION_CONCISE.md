# Teachable Moment #21: Test Data Setup Must Match Production Code

**Date**: February 17, 2026\
**Context**: BC27 Phase C - Customer Posting Tests\
**Impact**: 🔴 **CRITICAL** - Tests passing but not actually testing correct behavior\
**Related**: TM #11 (Test Creation Without Understanding)

______________________________________________________________________

## 🚨 THE PROBLEM

Test helper `CreateGenJnlLineFromRetail()` was **completely wrong** - created data that doesn't match production posting behavior.

**Discovery**: User: *"CreateGenJnlLineFromRetail is wrong in main and in test app, check old poster, as I see PostRetailEntry is different."*

______________________________________________________________________

## 🔍 ROOT CAUSE

Agent created test data setup **without checking production code** for the correct pattern.

**What agent did**:

1. Invented simple GenJnlLine setup based on assumptions
1. Used Customer account type (seemed logical for customer posting)
1. Simplified fields and amounts
1. Never compared to actual production `PostRetailEntry` method

**Why it happened**:

- Did NOT check old poster (`PostRetailEntry` lines 460-486)
- Assumed test data setup based on surface understanding
- Pattern from TM #11: Creating tests without understanding code being tested

______________________________________________________________________

## ❌ WRONG (What Agent Created)

```al
// Agent's INVENTED pattern - FUNDAMENTALLY WRONG
local procedure CreateGenJnlLineFromRetail(
    var GenJnlLine: Record "Gen. Journal Line";
    RetailHeader: Record "Retail Header-RetBET";
    RetailLine: Record "Retail Line-RetBET")
begin
    GenJnlLine.Init();
    GenJnlLine."Account Type" := GenJnlLine."Account Type"::Customer;  // ❌ WRONG
    GenJnlLine."Account No." := RetailHeader."Customer No.";            // ❌ WRONG
    GenJnlLine."Posting Date" := RetailHeader."Posting Date";
    GenJnlLine."Document Date" := RetailHeader."Document Date";
    GenJnlLine."Document Type" := GenJnlLine."Document Type"::Invoice;
    GenJnlLine."Document No." := RetailHeader."No.";
    GenJnlLine."Currency Code" := RetailHeader."Currency Code";

    // ❌ WRONG: Simplified amount calculation
    GenJnlLine.Amount := RetailLine.Quantity * RetailLine."Unit Price";
    GenJnlLine."Amount (LCY)" := GenJnlLine.Amount;

    GenJnlLine.Insert();
end;
```

**Problems**:

1. ❌ Account Type = `Customer` (should be `Retail`)
1. ❌ Account No = `Customer No.` (should be `Retail Location Code`)
1. ❌ Missing: `InitNewLine()` (dimensions, reason code, posting description)
1. ❌ Missing: `CopyDocumentFields()` (document type, doc no, source code)
1. ❌ Missing: `CopyFromRetailHeader()` (retail-specific fields)
1. ❌ Missing: `SetCurrencyFactor()` (currency handling)
1. ❌ Missing: `System-Created Entry` flag
1. ❌ Wrong amounts: Positive, simplified calculation
1. ❌ Missing: Source Currency Amount, Sales/Purch (LCY), etc.

**Result**: Tests compile and "pass" but don't test actual production behavior!

______________________________________________________________________

## ✅ CORRECT (Production Pattern from Old Poster)

```al
// Production pattern from PostRetailEntry (temp_retail_post.al lines 460-486)
local procedure CreateGenJnlLineFromRetail(
    var GenJnlLine: Record "Gen. Journal Line";
    RetailHeader: Record "Retail Header-RetBET";
    RetailLine: Record "Retail Line-RetBET")
var
    SourceCodeSetup: Record "Source Code Setup";
begin
    // ✅ CORRECT: Proper initialization with dimensions
    GenJnlLine.InitNewLine(
        RetailHeader."Posting Date",
        RetailHeader."Document Date",
        RetailHeader."Posting Date",
        RetailHeader."Posting Description",
        RetailHeader."Shortcut Dimension 1 Code",
        RetailHeader."Shortcut Dimension 2 Code",
        RetailHeader."Dimension Set ID",
        RetailHeader."Reason Code");

    // ✅ CORRECT: Copy document fields
    SourceCodeSetup.SetBaseLoadFields();
    if SourceCodeSetup.Get() then;
    
    GenJnlLine.CopyDocumentFields(
        GenJnlLine."Document Type"::Invoice,
        RetailHeader."No.",
        '',  // External doc no
        '',  // Source code (handled by CopyFromRetailHeader)
        '');

    // ✅ CORRECT: Retail account type and location code
    GenJnlLine."Account Type" := GenJnlLine."Account Type"::"Retail";
    GenJnlLine."Account No." := RetailHeader."Retail Location Code";
    
    // ✅ CORRECT: Copy retail-specific fields
    GenJnlLine.CopyFromRetailHeader(RetailHeader);
    GenJnlLine.SetCurrencyFactor(RetailHeader."Currency Code", RetailHeader."Currency Factor");
    GenJnlLine."System-Created Entry" := true;

    // ✅ CORRECT: Negative amounts with all required fields
    GenJnlLine.Amount := -RetailLine."Amount Including VAT";
    GenJnlLine."Source Currency Amount" := -RetailLine."Amount Including VAT";
    GenJnlLine."Amount (LCY)" := -RetailLine."Amount Including VAT";
    GenJnlLine."Sales/Purch. (LCY)" := -RetailLine.Amount;

    GenJnlLine.Insert();
end;
```

**Why This Matters**:

- Production code posts to **Retail ledger**, not Customer ledger
- Retail Location Code is the account, not Customer No.
- Amounts are **negative** for retail ledger entries (credit balance)
- Dimensions, currency, and system flags are **mandatory**

______________________________________________________________________

## 📚 LESSONS LEARNED

### ✅ DO's

1. ✅ **Check production code FIRST** - Don't invent test data patterns
1. ✅ **Find the actual posting method** - Search for similar patterns in codebase
1. ✅ **Copy production logic** - Test data setup should mirror production
1. ✅ **Verify account types** - Customer ≠ Retail ≠ G/L (they're different!)
1. ✅ **Include all initialization** - InitNewLine, CopyDocumentFields, etc.
1. ✅ **Use correct amounts** - Check if positive/negative, which fields required
1. ✅ **Ask when unsure** - "Is there existing GenJnlLine creation I should follow?"

### ❌ DON'Ts

1. ❌ **DON'T invent test data patterns** - Always find production equivalent
1. ❌ **DON'T assume account types** - Customer posting ≠ Retail posting
1. ❌ **DON'T simplify initialization** - Missing fields = incorrect tests
1. ❌ **DON'T skip verification** - Compare test setup to production code
1. ❌ **DON'T trust "it compiles"** - Compilation ≠ correct behavior
1. ❌ **DON'T ignore helper methods** - InitNewLine, CopyDocumentFields exist for a reason

______________________________________________________________________

## 🔧 VERIFICATION PATTERN

**Before creating test data setup**:

```powershell
# 1. Find production posting method
grep -r "procedure.*Post.*Entry" --include="*.al" | grep -i "retail\|customer"

# 2. View production pattern
# Example: temp_retail_post.al line 460 (PostRetailEntry)

# 3. Copy structure, not just fields
# Include: InitNewLine, CopyDocumentFields, SetCurrencyFactor
# Include: Account type (Retail, not Customer!)
# Include: Correct amounts (positive/negative)

# 4. Compare before committing
# Side-by-side: Test setup vs Production method
```

**Red flags indicating wrong test data**:

- 🚩 Test creates Customer entries but production posts to Retail ledger
- 🚩 Simplified initialization (GenJnlLine.Init() only)
- 🚩 Missing Copy methods (CopyDocumentFields, CopyFromRetailHeader)
- 🚩 Amount calculation differs from production
- 🚩 Missing currency handling

______________________________________________________________________

## 📊 IMPACT

**Time Cost**:

- Creating wrong pattern: 10 min
- User discovering issue: 5 min
- Fixing both test files: 15 min
- **Total**: 30 minutes (plus false confidence in tests)

**Risk**: Tests passing but not validating production behavior = bugs in production

**Prevention**: ALWAYS check production code before creating test data setup

______________________________________________________________________

## 🔗 RELATED PATTERNS

- **TM #11**: Test Creation Without Understanding (fake data, no proper setup)
- **TM #10**: False Compilation Success (it compiles ≠ it works)
- **TM #20**: ALL OR NOTHING Violation (shortcuts lead to incomplete work)

______________________________________________________________________

## 💡 UNIVERSAL PRINCIPLE

> **"Test data must match production data structure, not your assumptions."**

When creating test data:

1. Find production equivalent FIRST
1. Copy the pattern EXACTLY
1. Verify structure matches
1. Only then write test assertions

**Reference**: `temp_retail_post.al` lines 460-486 (`PostRetailEntry` method)

______________________________________________________________________

**This teachable moment prevents**: Tests passing with wrong data structure leading to production bugs
