# TM #35: AL Validate() Triggers Complex OnValidate — Use := in Tests for Precise Control

**Date**: March 21, 2026
**Impact**: 2 test failures — duplicate lines created by hidden auto-copy logic
**Cost**: ~60 min investigation + fix

## Problem

Test helper `CreateCreditMemoWithInvoiceRef` called:

```al
RetailHeader.Validate("Original Posted Invoice No.", PostedInvoiceNo);
```

This triggered the field's OnValidate, which:

1. Looked up the posted invoice header
1. **Auto-copied ALL invoice lines** to the credit memo via `CopyDocMgt.CopyRetailLinesToDoc()`
1. Set `"Original Posted Invoice No."` on copied lines (but NOT `"Original Posted Inv. Line No."`)

The test then called `CreateRetailLine()` → credit memo had TWO lines (auto-copied + manual) → validation failed.

## Root Cause

**`Validate(Field, Value)` always triggers OnValidate.** In production, this is correct — the auto-copy provides a good UX. But in tests, it introduces uncontrolled side effects that break test isolation.

## Solution

**Use direct assignment (`:=`) in tests when you need precise control over field values:**

```al
// ❌ TEST BUG — triggers auto-copy, creates surprise lines
RetailHeader.Validate("Original Posted Invoice No.", PostedInvoiceNo);

// ✅ CORRECT — sets field without side effects
RetailHeader."Original Posted Invoice No." := PostedInvoiceNo;
// Manually replicate any needed OnValidate logic:
RetailInvHeader.SetLoadFields("Posting Date");
if RetailInvHeader.Get(PostedInvoiceNo) then
    RetailHeader."Original Invoice Date" := RetailInvHeader."Posting Date";
RetailHeader.Modify(true);
```

## Decision Rule

| Context                                                              | Use                 | Why                     |
| -------------------------------------------------------------------- | ------------------- | ----------------------- |
| Test needs FULL field behavior (cascading lookups, validation rules) | `Validate()`        | Tests the real workflow |
| Test needs ONLY the field value set                                  | `:=`                | No side effects         |
| Test creates data where side effects would interfere                 | `:=` + manual setup | Precise control         |
| Production code (user input simulation)                              | `Validate()`        | Standard pattern        |

## Warning Signs in Tests

Watch for `Validate()` on fields that:

- Have complex OnValidate triggers (lookups, line copies, cascading updates)
- Auto-populate other records (line creation, posting group setup)
- Call codeunit methods (copy document, apply pricing)

## DO / DON'T

- ✅ **DO** use `:=` in test helpers when you want just the field value
- ✅ **DO** review OnValidate triggers before choosing `Validate()` vs `:=` in tests
- ✅ **DO** manually replicate essential OnValidate logic (dates, lookups) when using `:=`
- ❌ **DON'T** assume `Validate()` only sets the field value
- ❌ **DON'T** use `Validate()` in tests without understanding the OnValidate trigger

## References

- **Test file**: `Be-Terna Retail.Test/test/ReturnPolicyTestRetBET.Codeunit.al`, `CreateCreditMemoWithInvoiceRef`
- **OnValidate**: `Be-Terna Retail/src/DocumentManagement/Tables/RetailHeaderRetBET.Table.al` line 235
- **Agnostic**: `.github/Agnostic Instructions/AL_TEST_VALIDATE_VS_ASSIGN_PATTERN.md`
