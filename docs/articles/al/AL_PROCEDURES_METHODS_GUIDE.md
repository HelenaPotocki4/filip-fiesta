# AL Procedures & Methods Guide

**Category**: ⭐ Best Practices
**Doc Type**: AL Language
**Tags**: AL Language, Business Central, Procedures, Methods, Parameters, var, return types, local, global, scope, attributes, optional parameters, method calling
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Procedure declaration, parameter passing, return values, access scope, and method attributes in AL. Event publisher/subscriber attributes are covered in [AL Event System Guide](AL_EVENT_SYSTEM_GUIDE.md).

______________________________________________________________________

## Procedure Declaration

```al
[Attributes]
[access modifier] procedure ProcedureName([Parameters]) [: ReturnType]
var
    // local variables
begin
    // body
end;
```

Minimal example:

```al
procedure GetFullName(FirstName: Text[50]; LastName: Text[50]): Text[100]
begin
    exit(FirstName + ' ' + LastName);
end;
```

______________________________________________________________________

## Access Modifiers

### `local`

Visible only within the same object. Not accessible from outside.

```al
local procedure ValidateDiscount(Pct: Decimal)
begin
    if (Pct < 0) or (Pct > 100) then
        Error('Discount must be between 0 and 100.');
end;
```

### `internal`

Visible within the same extension (app), but not from dependent or consuming extensions.

```al
internal procedure BuildPostingBuffer(var TempGLEntry: Record "G/L Entry" temporary)
begin
    // ...
end;
```

### No modifier (default — "public")

Accessible from all callers, including other extensions that take a dependency on this one.

```al
procedure CalculateVAT(Amount: Decimal; VATRate: Decimal): Decimal
begin
    exit(Amount * VATRate / 100);
end;
```

**Recommendation:** Use `local` by default. Promote to `internal` or public only when callers outside the object need the procedure.

______________________________________________________________________

## Parameters

### By-Value (Default)

The procedure receives a **copy** of the value. Mutations inside the procedure do not affect the caller.

```al
procedure Double(Value: Decimal): Decimal
begin
    Value := Value * 2;    // modifies the local copy only
    exit(Value);
end;

// Caller
Result := Double(Amount);  // Amount unchanged
```

### By Reference — `var`

The procedure receives a reference to the caller's variable. Mutations are reflected in the caller.

```al
procedure IncrementCounter(var Counter: Integer)
begin
    Counter += 1;
end;

// Caller
IncrementCounter(MyCounter);   // MyCounter is incremented in-place
```

Use `var` when:

- The procedure needs to return multiple values.
- Passing a large record or collection and copying would be expensive.
- The procedure is a well-known in/out pattern (e.g., `TempRecord` building).

### `var` with Records

`var` on a `Record` parameter is standard for procedures that modify or build the record:

```al
procedure InitSalesLine(var SalesLine: Record "Sales Line"; LineNo: Integer)
begin
    SalesLine.Init();
    SalesLine."Line No." := LineNo;
    SalesLine.Insert(true);
end;
```

Without `var`, a record parameter is a copy — `Insert`/`Modify` on the copy do not affect the caller's variable (though they do affect the database).

______________________________________________________________________

## Return Values

```al
// Return a primitive
procedure IsValidEmail(EmailAddress: Text): Boolean
begin
    exit(EmailAddress.Contains('@') and EmailAddress.Contains('.'));
end;

// Return a record (by name)
procedure GetCustomer(CustomerNo: Code[20]): Record Customer
var
    Customer: Record Customer;
begin
    Customer.Get(CustomerNo);
    exit(Customer);
end;

// Named return value (AL 2022+)
procedure GetStatus(OrderNo: Code[20]) Status: Enum "Sales Header Status"
var
    SalesHeader: Record "Sales Header";
begin
    SalesHeader.Get(SalesHeader."Document Type"::Order, OrderNo);
    Status := SalesHeader.Status;   // assign to the named return variable
    // exit is implicit at end — no need to write exit(Status)
end;
```

Named return values (the syntax `procedure Name(...) ReturnVarName: ReturnType`) allow assigning to the variable by name without an explicit `exit`.

______________________________________________________________________

## Optional Parameters

AL does not have built-in optional parameters. The standard pattern is to use method overloads or pass a "use default" sentinel:

```al
// Overload pattern
procedure Post(SalesHeader: Record "Sales Header")
begin
    PostInternal(SalesHeader, false);
end;

procedure PostAndPrint(SalesHeader: Record "Sales Header")
begin
    PostInternal(SalesHeader, true);
end;

local procedure PostInternal(SalesHeader: Record "Sales Header"; PrintConfirmation: Boolean)
begin
    // actual logic
end;
```

______________________________________________________________________

## Procedure Attributes

### `[Normal]` (default, implicit)

The default for all procedures. No special runtime behaviour. Never needs to be written explicitly.

### `[Scope]`

Controls the visibility scope as an alternative to access modifier keywords:

```al
[Scope('OnPrem')]
procedure GetRawSecretText(SecretName: Text): Text
begin
    // only available in on-premises deployments
end;
```

Common scope values: `'OnPrem'`, `'Cloud'`, `'Extension'`, `'Personalization'`, `'Internal'`.

### `[NonDebuggable]`

Prevents the debugger from stepping into or showing variable values in the procedure. Required on the procedure that **retrieves** a `SecretText` credential. Transit procedures do not need it — the `SecretText` type itself enforces protection.

```al
[NonDebuggable]
procedure FetchApiToken(): SecretText
var
    Token: SecretText;
begin
    // retrieval logic — values invisible in debugger
    exit(Token);
end;
```

### `[TryFunction]`

Wraps the procedure body in a try-catch. Returns `false` instead of raising a runtime error when the body throws. The procedure must return `Boolean`.

```al
[TryFunction]
local procedure TryRunCodeunit(CodeunitId: Integer): Boolean
var
    RecRef: RecordRef;
begin
    Codeunit.Run(CodeunitId);
end;

// Caller
if not TryRunCodeunit(50100) then
    Message('Codeunit failed: %1', GetLastErrorText());
```

### `[Obsolete]`

Marks a procedure as deprecated. Generates a compiler warning when called.

```al
[Obsolete('Use CalculateTaxV2 instead.', '26.0')]
procedure CalculateTax(Amount: Decimal): Decimal
begin
    exit(Amount * 0.2);
end;
```

______________________________________________________________________

## Calling Patterns

### As a Statement

```al
Rec.Modify(true);
Post(SalesHeader);
```

### As an Expression

```al
TotalAmount := CalcLineTotal(Rec);
if IsApproved(UserId) then
    Approve(Rec);
```

### Chaining (method on result)

```al
CustomerName := GetCustomer(CustomerNo).Name;
LineCount := Rec.GetFilter("Shipment Date").Count();
```

### `Codeunit.Run`

Runs a codeunit by ID without a direct code dependency:

```al
Codeunit.Run(Codeunit::"Sales-Post", SalesHeader);
```

The codeunit must have a `TableNo` property matching the record type passed.

______________________________________________________________________

## Local Variables

Declared in the `var` block at the beginning of the procedure. Initialized to their default value at each call.

```al
procedure ProcessOrders()
var
    SalesHeader: Record "Sales Header";
    TotalAmount: Decimal;
    Counter: Integer;
begin
    // SalesHeader, TotalAmount, Counter are fresh on each call
end;
```

Procedures do not share state between calls unless using global variables (declared at the object level).

### Global variables

Declared in the `var` block at the object level (outside any procedure). Persist for the object instance lifetime. Accessible from all procedures within the same object.

```al
codeunit 50100 OrderProcessor
{
    var
        TotalPosted: Integer;   // object-level — shared across all procedures in this codeunit

    procedure Post(var SalesHeader: Record "Sales Header")
    begin
        // ... post logic ...
        TotalPosted += 1;
    end;

    procedure GetPostedCount(): Integer
    begin
        exit(TotalPosted);
    end;
}
```

### Protected variables — `protected var`

Available from BC 2019 release wave 2. Variables declared in a `protected var` block are visible to:

- The object itself
- Extension objects of the same base type (`pageextension`, `tableextension`, `reportextension`)
- Extensions in apps that declare a dependency on the app containing the variable

```al
page 50100 MyPage
{
    SourceTable = Customer;

    protected var
        ShowBalance: Boolean;   // accessible from any pageextension of MyPage

    var
        LocalCounter: Integer;  // private to this object only
}

pageextension 50101 MyPageExt extends MyPage
{
    actions
    {
        addlast(Navigation)
        {
            action(ToggleBalance)
            {
                ApplicationArea = All;
                trigger OnAction()
                begin
                    ShowBalance := not ShowBalance;   // reads MyPage's protected var directly
                end;
            }
        }
    }
}
```

`protected` applies only to **variables**. It is not a valid access modifier for procedures — use `local` or `internal` for procedure access control.

To expose only some variables as protected, declare two separate `var` blocks:

```al
protected var
    SharedState: Boolean;    // visible to extensions

var
    InternalCounter: Integer;  // private to this object
```

______________________________________________________________________

## Key Rules

| Rule                    | Detail                                                                                                      |
| ----------------------- | ----------------------------------------------------------------------------------------------------------- |
| `local` by default      | Make procedures `local` unless an external caller requires access                                           |
| `var` for out-params    | Use `var` when the procedure sets or modifies an argument                                                   |
| `var` record parameters | Always use `var` when the procedure modifies the record's fields for the caller                             |
| `protected var`         | Variables accessible from the object, its extension objects, and dependent app extensions (BC 2019 wave 2+) |
| `[NonDebuggable]` scope | Only needed on credential-retrieval procedures; `SecretText` type protects transit automatically            |
| `[TryFunction]`         | Can only be used on procedures returning `Boolean`; converts runtime errors to `false` return               |
| Exit vs fall-through    | `exit` is required to return a value; a procedure without `exit` returns the default for its type           |
