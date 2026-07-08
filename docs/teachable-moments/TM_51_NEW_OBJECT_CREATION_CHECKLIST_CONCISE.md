# TM #51: New AL Object Creation — Two Rules Always Forgotten

**Date**: 2026-04-17\
**Cost**: Runtime permission errors, LC0020 analyzer warnings, code review rework

______________________________________________________________________

## 🚨 THE TWO RULES

### Rule 1: New object → permission sets IMMEDIATELY (never wait)

**Problem**: Created page 90090 (`Ret. Shift Denom. List-RetBET`), compiled successfully, but
forgot to add it to all 3 permission sets. Users would get a runtime permission error at first use.

**Root cause**: Permission set update treated as optional follow-up instead of mandatory step.

**Solution**: Add to ALL permission sets in the same commit as the object creation.

```al
// In RetailAdminRetBET.PermissionSet.al, RetailManagerRetBET, RetailCashierRetBET:
page "Ret. Shift Denom. List-RetBET" = X,

// For tables — add BOTH:
table "My Table-RetBET" = X,
tabledata "My Table-RetBET" = RIMD,   // Admin: full; Manager: RIM; Cashier: R
```

**For BE-terna Retail permission levels:**

| Role    | Page  | TableData           |
| ------- | ----- | ------------------- |
| Admin   | `= X` | `= RIMD`            |
| Manager | `= X` | `= RIM` (no delete) |
| Cashier | `= X` | `= R` (read only)   |

______________________________________________________________________

### Rule 2: ApplicationArea on page → NOT on fields (ALLC0020)

**Problem**: Created page with `ApplicationArea = All;` at page level AND on every field.
LinterCop ALLC0020 fires on every field — 9 violations in one page.

**Root cause**: Copy-paste from older code that declared ApplicationArea per-field.

**Solution**: Set `ApplicationArea = All;` ONCE at the page level. Fields inherit automatically.

```al
// ❌ WRONG — ALLC0020 on every field
page 90090 "My Page" {
    ApplicationArea = All;
    layout { area(Content) { repeater(Lines) {
        field(F1; Rec.F1) { ApplicationArea = All; }  // violation
        field(F2; Rec.F2) { ApplicationArea = All; }  // violation
    }}}
}

// ✅ CORRECT — declare once at page level
page 90090 "My Page" {
    ApplicationArea = All;    // ← only here
    layout { area(Content) { repeater(Lines) {
        field(F1; Rec.F1) { }
        field(F2; Rec.F2) { }
    }}}
}
```

**Exception**: Keep field-level ApplicationArea only when it DIFFERS from the page level.

______________________________________________________________________

## ✅ New Object Creation Checklist

```
□ Created the object (page/table/codeunit/report)
□ Added to RetailAdminRetBET.PermissionSet.al
□ Added to RetailManagerRetBET.PermissionSet.al
□ Added to RetailCashierRetBET.PermissionSet.al
□ Page-level ApplicationArea = All; declared?
□   → If YES: no ApplicationArea on any field/action (ALLC0020)
□ Compiled: 0 errors
□ All in same commit
```

______________________________________________________________________

## ✅ DO's

- Add to permission sets in same commit as object creation
- Set ApplicationArea once at page level only
- Follow: `table "..." = X` AND `tabledata "..." = RIMD` (both required — LC0015)
- Check with LinterCop before committing

## ❌ DON'T's

- Don't defer permission set update to "later"
- Don't copy-paste ApplicationArea into each field
- Don't add only tabledata without the object entry (LC0015)

______________________________________________________________________

**🔗 Related**: `AL_PERMISSIONS_AND_PERMISSION_SETS.md`, `AL_LC0020_APPLICATIONAREA_REDUNDANCY.md`
