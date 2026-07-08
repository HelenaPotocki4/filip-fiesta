# AL Language Fundamentals

**Category**: ⭐ Best Practices
**Doc Type**: AL Language
**Tags**: AL Language, Business Central, Control Flow, Loops, Operators, if-then-else, case, for, while, repeat, exit, break, continue, begin end, ternary
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Core AL language constructs: compound statements, conditional logic, loops, flow control, and operators. These form the foundation of all AL code regardless of object type.

______________________________________________________________________

## Compound Statements — `begin...end`

Group multiple statements where a single statement is expected (e.g., in an `if` or `for` body).

```al
if Quantity > 0 then begin
    TotalAmount := Quantity * UnitPrice;
    TotalAmount := TotalAmount * (1 - DiscountPct / 100);
    Rec.Modify(true);
end;
```

A single statement after `if` does not need `begin...end`, but using it consistently prevents the AA0005 CodeCop warning and makes the code safer to maintain.

______________________________________________________________________

## Conditional Statements

### `if-then-else`

```al
if Amount > 1000 then
    Discount := 0.1
else
    Discount := 0;

// Multi-statement branches require begin..end
if Status = Status::Open then begin
    Status := Status::Released;
    Rec.Modify(true);
end else begin
    Message('Cannot release — already closed.');
end;
```

AL `if` does **not** require parentheses around the condition. The `else` clause is optional.

### Nested `if` — Dangling Else

AL's `else` binds to the nearest `if`. Always use `begin...end` in nested conditionals to avoid ambiguity and the AA0005 CodeCop warning.

```al
// Risky — else binds to inner if
if A then
    if B then
        DoSomething();
    else            // CodeCop AA0005
        DoOtherThing();

// Safe
if A then begin
    if B then
        DoSomething();
end else
    DoOtherThing();
```

### `case` Statement

```al
case ShipmentMethod of
    ShipmentMethod::CFR:
        Message('Cost and Freight');
    ShipmentMethod::CIF:
        Message('Cost, Insurance, Freight');
    else
        Message('Other: %1', ShipmentMethod);
end;
```

- The `else` branch is optional and handles all unmatched values.
- Case expressions can match ranges and lists of values:

```al
case Quantity of
    1..10:
        Price := ListPrice;
    11..100:
        Price := ListPrice * 0.9;
    else
        Price := ListPrice * 0.8;
end;
```

> **`Code` data type gotcha**: When the `case` expression is a `Code` variable, value sets in the branch list are NOT converted to `Code` casing. `'abc'` will NOT match `'ABC'` stored in a `Code` field — the match is case-sensitive. Either normalize the value before the `case`, or use an `if-then-else` chain with `UpperCase()`.

______________________________________________________________________

## Loop Statements

### `for` Loop

```al
// Count up
for i := 1 to 10 do
    TotalAmount += LineAmount[i];

// Count down
for i := 10 downto 1 do
    ProcessLine(i);
```

The loop variable must be declared as `Integer`. It is initialized to the start value before the first iteration and incremented/decremented by 1. The body executes zero times if `start > end` (for `to`) or `start < end` (for `downto`).

### `while` Loop

Executes zero or more times — condition checked before each iteration.

```al
while Queue.Count() > 0 do begin
    Item := Queue.Dequeue();
    ProcessItem(Item);
end;
```

### `repeat...until` Loop

Executes one or more times — condition checked after each iteration.

```al
repeat
    Item := NextItem();
    ProcessItem(Item);
until Item = '';
```

### `foreach` Loop

Iterates over collections: `List of [T]`, `JsonArray`, `XmlNodeList`, `XmlAttributeCollection`, `Text` (iterates characters).

```al
var
    Names: List of [Text];
    Name: Text;
begin
    // ... populate Names ...
    foreach Name in Names do
        Message('Hello, %1', Name);
end;
```

______________________________________________________________________

## Flow Control

### `exit`

Returns from a trigger or procedure, optionally with a value.

```al
procedure GetDiscount(Amount: Decimal): Decimal
begin
    if Amount <= 0 then
        exit(0);            // early return

    if Amount > 1000 then
        exit(0.15);

    exit(0.05);
end;
```

Using `exit` without a value in a trigger stops execution of the current trigger without an error.

### `break`

Exits the innermost loop immediately.

```al
foreach Name in NameList do begin
    if Name = TargetName then begin
        Found := true;
        break;              // stop searching
    end;
end;
```

> **`break` vs `Break()` method**: The `break` *statement* (lowercase) terminates only the current loop. The `Break()` *method* (built-in, uppercase) terminates the loop AND the trigger that invoked it — stopping further trigger execution. Use `break` for loop control; use `Break()` only when the trigger itself must stop.

### `continue`

Skips the remainder of the current loop iteration and moves to the next.

```al
for i := 1 to 100 do begin
    if i mod 2 = 0 then
        continue;           // skip even numbers

    ProcessOddNumber(i);
end;
```

> **Naming conflict (BC 2025 wave 1 / runtime 15.0+)**: If a procedure named `Continue` is in scope, the keyword `continue` resolves to that procedure call instead of the loop flow-control statement. Rename any in-scope `Continue` procedure to avoid the ambiguity.

______________________________________________________________________

## Operators

### Arithmetic

| Operator | Meaning                   | Example       |
| -------- | ------------------------- | ------------- |
| `+`      | Addition / string concat  | `A + B`       |
| `-`      | Subtraction               | `A - B`       |
| `*`      | Multiplication            | `A * B`       |
| `/`      | Division (Decimal result) | `A / B`       |
| `div`    | Integer division          | `7 div 2 = 3` |
| `mod`    | Remainder                 | `7 mod 2 = 1` |

### Comparison

| Operator | Meaning               |
| -------- | --------------------- |
| `=`      | Equal                 |
| `<>`     | Not equal             |
| `<`      | Less than             |
| `<=`     | Less than or equal    |
| `>`      | Greater than          |
| `>=`     | Greater than or equal |

### Logical

| Operator | Meaning      |
| -------- | ------------ |
| `and`    | Logical AND  |
| `or`     | Logical OR   |
| `not`    | Logical NOT  |
| `xor`    | Exclusive OR |

> **No short-circuit guarantee**: AL does not guarantee short-circuit evaluation for `and`/`or`. Do not rely on the second operand being skipped — both sides may be evaluated. Guard null-like conditions with explicit checks before the operator.

### Compound Assignment

```al
TotalAmount += LineAmount;    // equivalent to TotalAmount := TotalAmount + LineAmount
Counter -= 1;
Multiplier *= Factor;
Ratio /= Divisor;
```

### Range Operator (`..`)

Creates a range for `case` branches, `SetRange`, and `SetFilter`:

```al
case Qty of
    1..9: Price := HighPrice;
    10..99: Price := MidPrice;
end;

Rec.SetRange("Document Date", StartDate, EndDate);
```

### Scope Resolution (`::`)

Accesses enum values and option members:

```al
if Status = Status::Open then ...
Rec."Document Type" := Rec."Document Type"::Invoice;
```

### Case-Insensitive String Comparison (`@`)

```al
if Name @= 'CONTOSO LTD' then  // matches 'Contoso Ltd', 'contoso ltd', etc.
```

`@` also appears as a prefix in `SetFilter` filter strings to make the filter case-insensitive:

```al
Rec.SetFilter(Name, '@Contoso*');  // matches 'contoso ltd', 'CONTOSO LTD', etc.
```

### Ternary Operator (`? :`)

Available from BC 2024 release wave 2:

```al
Discount := (Amount > 1000) ? 0.15 : 0.05;
```

Equivalent to an `if-then-else` expression; the result must be assigned.

______________________________________________________________________

## Operator Precedence (High to Low)

1. `( )` — parentheses
1. `not`, unary `-`
1. `*`, `/`, `div`, `mod`, `and`, `xor`
1. `+`, `-`, `or`
1. `=`, `<>`, `<`, `<=`, `>`, `>=`, `@`, `in`

> **Pascal precedence warning**: `and` binds at the same level as `*`/`div`/`mod` — tighter than `or`. This means `A or B and C` evaluates as `A or (B and C)`, not `(A or B) and C`. Developers coming from C# or Java where `&&` and `||` share a separate tier from arithmetic operators are surprised by this. Always use parentheses to make intent explicit.

Use parentheses to make precedence explicit — `A + B * C` evaluates `B * C` first.

______________________________________________________________________

## Assignment and Compound Statements

```al
// Simple assignment
Amount := Quantity * UnitPrice;

// Multiple assignments in sequence (common pattern)
LineDiscount := GetDiscount(Amount);
NetAmount := Amount * (1 - LineDiscount);
VATAmount := CalcVAT(NetAmount, VATPercent);
```

______________________________________________________________________

## AssertError Statement (Test Codeunits Only)

`AssertError` expects the following statement to produce a runtime error. If it does, execution continues normally. If it does not, the test fails with:

```text
TestAsserterrorFail: FAILURE
An error was expected inside an AssertError statement.
```

```al
[Test]
procedure CheckInvalidDate()
var
    InvalidDate: Date;
    ExpectedMsg: Text;
    Text001: Label 'The date is outside the valid date range.';
begin
    InvalidDate := 19000101D;
    ExpectedMsg := Text001;
    AssertError CheckDate(InvalidDate);   // expects CheckDate to throw

    if GetLastErrorText() <> ExpectedMsg then
        Error('Unexpected error: %1', GetLastErrorText());
end;
```

`GetLastErrorText()` returns the error text from the most recent `AssertError`-trapped error. Use it to verify the exact error message, not just that some error occurred.

> **Scope**: `AssertError` is only valid inside test codeunits (`SubType = Test`). It is not allowed in production code.

______________________________________________________________________

## Key Rules

| Rule                    | Detail                                                                           |
| ----------------------- | -------------------------------------------------------------------------------- |
| `begin...end` with `if` | Required when branch has multiple statements; recommended always to avoid AA0005 |
| `case else`             | Always include an `else` clause to handle unexpected values                      |
| `for` variable scope    | Loop variable is scoped to the outer procedure, not the loop body                |
| `exit` in triggers      | `exit` without a value stops the trigger; this is not an error                   |
| `and`/`or` evaluation   | AL does not guarantee short-circuit; both operands may be evaluated              |
| Integer division        | Use `div` for integer results; `/` always produces a `Decimal`                   |
