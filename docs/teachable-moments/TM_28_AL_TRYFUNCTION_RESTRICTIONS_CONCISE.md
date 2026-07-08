# TM #28: AL TryFunction Restrictions — Use Codeunit.Run Instead (Feb 27, 2026)

**Problem**: Implemented `TryClosePayments` with `[TryFunction]` + `var` parameters + DB writes — all three are violations of BC AL TryFunction rules. Code compiled on cloud but would fail on-premises, and the `var` parameter design is invalid in any BC runtime.

**Root Cause**: Misunderstood TryFunction as a general-purpose try/catch. It has strict constraints that make it unsuitable for database-heavy operations.

______________________________________________________________________

## TryFunction Restrictions (HARD RULES)

| Restriction                      | Detail                                                                           |
| -------------------------------- | -------------------------------------------------------------------------------- |
| **No `var` parameters**          | All parameters must be passed by value                                           |
| **No `Commit`**                  | Explicit `Commit()` inside TryFunction = runtime error                           |
| **DB writes not rolled back**    | If TryFunction errors mid-way, already-committed DB writes stay                  |
| **On-premises: no DB writes**    | BC Server blocks all writes by default (`DisableWriteInsideTryFunctions = true`) |
| **No user-defined return value** | Only implicit Boolean (true = success, false = error caught)                     |
| **Must use return value**        | `if TryMethod() then` — if return value unused, it's NOT a try-function call     |

## What TryFunction IS Good For

✅ Wrapping external/COM calls (.NET interop) that might throw exceptions\
✅ Validation-only logic with no DB writes\
✅ Catching platform-level exceptions in read-only scenarios

## What TryFunction is NOT Good For

❌ Posting operations (always have DB writes)\
❌ Payment closing loops (DB writes + needs var output)\
❌ Any operation that requires transactional rollback on failure

______________________________________________________________________

## ✅ CORRECT PATTERN: Codeunit.Run()

`Codeunit.Run()` is the proper BC pattern for error-resilient database operations:

- Returns `Boolean` (true = success, false = error)
- Full **transaction rollback** on error (unlike TryFunction)
- Allows DB writes
- No var parameter restriction
- `GetLastErrorText()` / `GetLastErrorCallStack()` work after a `false` return

```al
// ❌ WRONG — TryFunction with var params + DB writes
[TryFunction]
local procedure TryClosePayments(var Payments: Record "..."; var TmpLines: Record "..." temporary)
begin
    // DB writes here — NOT rolled back on error
    // var params — INVALID in TryFunction
end;

// ✅ CORRECT — Codeunit.Run() pattern
// Step 1: Create codeunit with TableNo, put logic in OnRun
codeunit 90034 "Ret. CR Close Pays-RetBET"
{
    TableNo = "Retail Cash Registers-RetBET";
    trigger OnRun()
    var
        Payments: Record "Retail Doc. Payments-RetBET";
    begin
        Payments.SetRange("Retail Location Code", Rec."Retail Location Code");
        Payments.SetRange("Retail Cash Register Code", Rec.Code);
        if Payments.FindSet() then
            repeat
                ClosePayment(Payments);           // DB write — OK, rolls back on error
                InsertPaymentConclusion(Payments); // DB write — OK
            until Payments.Next() = 0;
    end;
}

// Step 2: Call from CloseCashRegister
if not Codeunit.Run(Codeunit::"Ret. CR Close Pays-RetBET", RetailCashRegister) then begin
    ErrorMgt.LogClosingError(..., GetLastErrorText(), GetLastErrorCallStack());
    HasErrors := true;
end;

// Step 3: Fill temp tables in a SEPARATE read-only pass AFTER success
// (Temp tables are only needed on the happy path, not the error path)
```

______________________________________________________________________

## Separation of Concerns Pattern

When a TryFunction candidate needs output (e.g., temp tables):

1. **Error-resilient step**: use `Codeunit.Run()` for the transactional DB work
1. **Output step**: do a separate read-only pass to populate temp tables AFTER success
1. **Error path**: skip output step entirely (irrelevant when errors occurred)

______________________________________________________________________

## Checklist Before Writing TryFunction

- [ ] Does it have `var` parameters? → Use Codeunit.Run instead
- [ ] Does it do `Insert`, `Modify`, `Delete`? → Use Codeunit.Run instead
- [ ] Does it call code that might call `Commit`? → Use Codeunit.Run instead
- [ ] Is transaction rollback needed on failure? → Use Codeunit.Run instead
- [ ] Pure validation / .NET interop with no DB writes? → TryFunction is OK

**Impact**: `TryClosePayments` in Phase 2 must be redesigned to use `Codeunit.Run` before Phase 3 implementation.

**See**: `.github/Agnostic Instructions/AL_TRY_FUNCTION_PATTERNS.md` for reusable reference.
