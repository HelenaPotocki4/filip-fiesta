# AL TryFunction vs Codeunit.Run — Error Handling Patterns

**Language**: Business Central AL\
**Runtime**: BC 2.0+ (TryFunction), BC 1.0+ (Codeunit.Run)\
**Discovered**: 2026-02-27 during Cash Register Error Dashboard implementation

______________________________________________________________________

## TryFunction ([TryFunction] Attribute)

### Hard Restrictions

| Restriction                            | Consequence if violated                                                          |
| -------------------------------------- | -------------------------------------------------------------------------------- |
| **No `var` parameters**                | Compiler error / invalid AL                                                      |
| **No `Commit`**                        | Runtime error                                                                    |
| **No DB writes (on-premises default)** | Runtime error on-prem (`DisableWriteInsideTryFunctions = true`)                  |
| **DB writes NOT rolled back**          | Partial changes persist even when TryFunction returns false                      |
| **No user-defined return value**       | Only implicit Boolean                                                            |
| **Must capture return value**          | `TryMethod();` (no capture) = NOT a try-function call, errors propagate normally |

### When TryFunction IS appropriate

```al
// ✅ Validation-only (no DB writes)
[TryFunction]
local procedure TryValidateUrl(Url: Text)
var
    Uri: DotNet Uri;
begin
    Uri := Uri.Uri(Url);
    if Uri.Scheme <> 'https' then
        Error(NonSecureUriErr);
end;

// ✅ .NET interop (catching COM/DotNet exceptions)
[TryFunction]
local procedure TryParseJson(JsonText: Text)
var
    JsonObj: DotNet JObject;
begin
    JsonObj := JsonObj.Parse(JsonText); // Can throw .NET exception
end;
```

### When TryFunction is NOT appropriate

```al
// ❌ DB writes — use Codeunit.Run instead
[TryFunction]
local procedure TryPostDocument(var Header: Record "Sales Header") // WRONG: var param
begin
    Header.Modify(true);  // WRONG: DB write — not rolled back on error
    Commit();             // WRONG: Commit not allowed
end;
```

### ⚠️ var Parameters on TryFunction — Scan All Signatures

The `var` restriction applies to **every parameter** — including output parameters you added to return a result. A common mistake is correctly avoiding `var` on one TryFunction in a codeunit but missing it on another in the same file.

**Rule: After writing any `[TryFunction]`, scan ALL its parameter declarations. `var` is never valid on any parameter.**

If you need to return a value from a TryFunction, use a **codeunit-level variable** as the output channel:

```al
// ❌ WRONG — var on TryFunction parameter, even as an output channel
[TryFunction]
local procedure TryFetchRate(BaseCurrency: Code[10]; var Rate: Decimal)  // compiler error
begin
    Rate := ...;
end;

// ✅ CORRECT — codeunit-level variable as output channel
var
    FetchedRateResult: Decimal;  // output channel — reset to 0 at start of TryFunction

[TryFunction]
local procedure TryFetchRate(BaseCurrency: Code[10])
begin
    FetchedRateResult := 0;  // reset before every attempt
    FetchedRateResult := ...;
end;

// Caller reads FetchedRateResult only after TryFetchRate returns true
if TryFetchRate(BaseCurrency) then
    Rate := FetchedRateResult;
```

______________________________________________________________________

## Codeunit.Run() — The Correct Pattern for DB Operations

### Why Codeunit.Run is better for transactional operations

| Feature                  | TryFunction    | Codeunit.Run              |
| ------------------------ | -------------- | ------------------------- |
| Returns Boolean          | ✅             | ✅                        |
| Allows DB writes         | ⚠️ Online only | ✅ Always                 |
| Rolls back on error      | ❌ Never       | ✅ Yes                    |
| Allows var parameters    | ❌ Never       | N/A (uses TableNo record) |
| Allows Commit            | ❌ Never       | ✅ Yes                    |
| GetLastErrorText() works | ✅             | ✅                        |

### Pattern

```al
// Step 1: Create codeunit with TableNo
codeunit 90034 "My Error-Safe Operation"
{
    TableNo = "My Table";  // Record passed to OnRun via Rec
    
    trigger OnRun()
    begin
        // All DB operations here — will roll back if error occurs
        Rec.Validate("Status", Rec."Status"::Processing);
        Rec.Modify(true);
        InsertRelatedRecord(Rec);  // Can have var params — no restriction
    end;
    
    local procedure InsertRelatedRecord(var ParentRec: Record "My Table")
    var
        ChildRec: Record "Child Table";
    begin
        ChildRec.Init();
        ChildRec."Parent No." := ParentRec."No.";
        ChildRec.Insert(true);
    end;
}

// Step 2: Call from caller
if not Codeunit.Run(Codeunit::"My Error-Safe Operation", MyRecord) then begin
    // Error caught — transaction rolled back
    // GetLastErrorText() and GetLastErrorCallStack() work here
    LogError(GetLastErrorText(), GetLastErrorCallStack());
end;
```

### Handling output from Codeunit.Run

`Codeunit.Run` only passes a single record. If you need output (e.g., temp tables filled during the operation), **separate the concerns**:

```al
// Step 1: Run the transactional work (no output needed — just success/failure)
if not Codeunit.Run(Codeunit::"My Error-Safe Operation", MyRecord) then begin
    HasErrors := true;
    exit; // Error path — output not needed
end;

// Step 2 (success path only): Fill output in a SEPARATE read-only pass
// DB state is already committed — safe to read and populate temp tables
FillTempTablesFromCommittedData(MyRecord, TmpTable1, TmpTable2);
```

______________________________________________________________________

## Design Decision: Where to Put Manager Email

**❌ Wrong**: Global Retail Setup → one email for all stores\
**✅ Correct**: Retail Location table → one email per store

```al
// In Retail Location table:
field(10; "Manager Notification Email"; Text[100])
{
    DataClassification = EndUserIdentifiableInformation;
    ExtendedDatatype = EMail;
    ToolTip = 'Specifies the email address of this store''s manager for error notifications.';
}

// In notification procedure:
RetailLocation.SetLoadFields("Manager Notification Email");
if RetailLocation.Get(CashRegister."Retail Location Code") then
    SendEmail(RetailLocation."Manager Notification Email", ...);
```

**Rule**: Any configuration that varies by store belongs on `Retail Location`, not `Retail Setup`.

______________________________________________________________________

## Quick Reference — Which to Use?

```
Has var parameters needed?        → Codeunit.Run
Has DB writes (Insert/Modify)?    → Codeunit.Run  
Needs transaction rollback?       → Codeunit.Run
Has Commit?                       → Codeunit.Run
Pure validation, no DB?           → TryFunction OK
.NET interop?                     → TryFunction OK
```

______________________________________________________________________

## MS Documentation

- [TryFunction Attribute](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/attributes/devenv-tryfunction-attribute)
- [Handling Errors Using Try Methods](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-handling-errors-using-try-methods)
