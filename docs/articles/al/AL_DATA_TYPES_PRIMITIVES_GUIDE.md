# AL Data Types — Primitives Reference

**Category**: ⭐ Best Practices
**Doc Type**: AL Language
**Tags**: AL Language, Business Central, Data Types, Integer, Decimal, Boolean, Date, DateTime, Time, Duration, Text, Code, Label, Option, Variant, RecordId, Type Conversion
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

AL's primitive and common data types. For modern collection types (Dictionary, List, TextBuilder, Media, NumberSequence), see [AL Modern Data Types Guide](AL_MODERN_DATA_TYPES_GUIDE.md).

______________________________________________________________________

## Numeric Types

### `Integer`

Range: −2,147,483,647 to 2,147,483,647. Default value: `0`.

```al
var
    Count: Integer;
    LineNo: Integer;
begin
    Count := 42;
    LineNo := Count + 1;

    // Integer division
    Half := Count div 2;      // 21 (truncates)
    Remainder := Count mod 2; // 0
end;
```

Common uses: loop counters, entry numbers, array indices, `No.` series values.

### `BigInteger`

Range: −9,223,372,036,854,775,807 to 9,223,372,036,854,775,807. Default: `0`.

```al
var
    LargeValue: BigInteger;
begin
    LargeValue := 9000000000;   // exceeds Integer max — must use BigInteger
end;
```

Use when totals or IDs may exceed 2 billion. Arithmetic with `Integer` operands is automatically promoted.

### `Decimal`

Precision: up to 18 significant digits with a decimal fraction. Default: `0`.

```al
var
    Amount: Decimal;
    Rate: Decimal;
begin
    Amount := 1234.56;
    Rate := 0.175;
    VATAmount := Round(Amount * Rate, 0.01);   // round to cents
end;
```

`Decimal` is the standard type for all monetary values, percentages, and quantities. Use `Round()` before storing or displaying monetary results.

### `Byte`

Range: 0 to 255. Represents a single byte. Default: `0`. Rarely used directly; appears in stream operations.

______________________________________________________________________

## Boolean

```al
var
    IsApproved: Boolean;
    HasError: Boolean;
begin
    IsApproved := true;
    HasError := Amount < 0;

    if IsApproved and not HasError then
        Post();
end;
```

Default value: `false`. Boolean fields in tables default to `false` unless `InitValue` is set. Boolean expressions with `and`/`or` are short-circuit evaluated.

______________________________________________________________________

## Date and Time Types

### `Date`

Represents a calendar date. Range: January 1, 0001 to December 31, 9999. Default: `0D` (undefined/blank date).

```al
var
    OrderDate: Date;
    DueDate: Date;
begin
    OrderDate := Today();            // current date
    DueDate := CalcDate('<+30D>', OrderDate);   // 30 days from now

    // Date literals
    SpecificDate := 20260101D;       // January 1, 2026

    // Blank date check
    if PostingDate = 0D then
        Error('Posting Date must be set.');
end;
```

`CalcDate` uses a date formula string (`<+30D>`, `<-1M>`, `<CM>` for current month-end, etc.).

### `Time`

Represents a time of day. Range: 00:00:00.000 to 23:59:59.999. Default: `0T`.

```al
var
    StartTime: Time;
begin
    StartTime := Time();          // current time
    MidnightCheck := StartTime = 000000T;   // 0T = midnight (blank)
end;
```

### `DateTime`

Combination of `Date` and `Time`. Default: `0DT`.

```al
var
    CreatedAt: DateTime;
begin
    CreatedAt := CurrentDateTime();
    CreatedAt := CreateDateTime(Today(), Time());

    // Extract parts
    DatePart := DT2Date(CreatedAt);
    TimePart := DT2Time(CreatedAt);
end;
```

`DateTime` is always stored in UTC internally in BC online. Use `TypeHelper.GetCurrUTCDateTime()` for precision UTC values.

### `Duration`

Difference between two `DateTime` values, stored as a 64-bit integer representing milliseconds. Default: `0`.

```al
var
    Elapsed: Duration;
    StartedAt: DateTime;
begin
    StartedAt := CurrentDateTime();
    // ... processing ...
    Elapsed := CurrentDateTime() - StartedAt;

    // Convert to hours/minutes
    ElapsedMinutes := Elapsed div 60000;   // 1 minute = 60,000 ms
end;
```

______________________________________________________________________

## String Types

### `Text`

Variable-length string. Maximum length: 2,048 characters (table fields); larger strings require `BigText`. Default: `''` (empty string).

```al
var
    Name: Text[100];       // field-style declaration with max length
    Description: Text;     // unbound — up to 2048 chars in procedures
begin
    Name := 'Contoso Ltd';
    Name := CopyStr(LongString, 1, MaxStrLen(Name));   // safe truncation
end;
```

### `Code`

Upper-cased fixed-width string. Maximum length: 2,048. Assignments auto-uppercase and trim trailing spaces. Default: `''`.

```al
var
    CustomerNo: Code[20];
begin
    CustomerNo := 'C001';     // stored as 'C001'
    CustomerNo := 'c001';     // auto-uppercased to 'C001'
end;
```

Use `Code` for all identifier fields (customer numbers, item numbers, document numbers). Never use `Text` for identifiers — it breaks filtering and lookup.

### `Label`

Multi-language string constant. Translated via `.xlf` translation files.

```al
var
    InsufficientQtyErr: Label 'Insufficient quantity in bin %1.', Comment = '%1 = Bin Code';
    PostedSuccessMsg: Label 'Document %1 has been posted.';
begin
    Error(InsufficientQtyErr, BinCode);
    Message(PostedSuccessMsg, DocumentNo);
end;
```

Use `Label` for all user-facing text (error messages, dialog captions, column headers). Never use string literals in `Error()`, `Message()`, `StrSubstNo()`, etc.

### `Char`

Single character, stored as a Unicode code point (0–65535). Assignment from a `Text` takes the first character.

```al
var
    Ch: Char;
begin
    Ch := 'A';              // 65
    Ch += 1;                // 66 = 'B'
    Message('%1', Ch);      // displays 'B'
end;
```

______________________________________________________________________

## Option Type

`Option` is an ordered set of string constants embedded in the field/variable definition. **Use `Enum` instead for new code** — `Option` is not extensible.

```al
// Old pattern — avoid for new tables
field(10; Status; Option)
{
    OptionMembers = Open,Released,Invoiced;
    OptionCaption = 'Open,Released,Invoiced';
}

// Modern pattern
field(10; Status; Enum "Sales Header Status") { }
```

`Option` values are accessed by name: `Rec.Status := Rec.Status::Released`. Numeric comparisons (`Status = 1`) work but are brittle — avoid.

______________________________________________________________________

## `Variant`

Can hold any AL data type at runtime. Used for generic programming, where the type is determined at runtime.

```al
procedure PrintValue(Value: Variant)
begin
    case true of
        Value.IsInteger():
            Message('Integer: %1', Value);
        Value.IsDecimal():
            Message('Decimal: %1', Value);
        Value.IsText(), Value.IsCode():
            Message('Text: %1', Value);
        Value.IsDate():
            Message('Date: %1', Value);
    end;
end;
```

**Common `Variant` type-check methods:**
`IsInteger`, `IsDecimal`, `IsBoolean`, `IsDate`, `IsDateTime`, `IsTime`, `IsDuration`, `IsText`, `IsCode`, `IsOption`, `IsByte`, `IsChar`, `IsRecord`, `IsRecordId`, `IsOemText`.

Avoid `Variant` in new code when the type is known — it hinders static analysis and IntelliSense.

______________________________________________________________________

## `RecordId`

Uniquely identifies a record as a table number + primary key combination. Returned by `Rec.RecordId` and used for cross-table references without a direct relation.

```al
var
    RecID: RecordId;
    RecRef: RecordRef;
begin
    RecID := Rec.RecordId;

    // Resolve back to a record
    RecRef.Get(RecID);
    RecRef.SetTable(Rec);

    // Convert to/from Text for storage
    RecordIdText := Format(RecID);
    Evaluate(RecID, RecordIdText);
end;
```

Store `RecordId` as `RecordId` type on tables or use `Format(RecID)` to serialize it to a `Text` field for cross-table linking.

______________________________________________________________________

## Type Conversion

### Implicit Conversions

| From            | To           | Notes                      |
| --------------- | ------------ | -------------------------- |
| `Integer`       | `Decimal`    | Automatic                  |
| `Integer`       | `BigInteger` | Automatic                  |
| `Char`          | `Integer`    | Returns Unicode code point |
| `Text` / `Code` | `Variant`    | Automatic                  |
| Any             | `Variant`    | Automatic                  |

### Explicit Conversions

```al
// Text ↔ Numeric
Evaluate(IntVal, '42');             // Text → Integer
Evaluate(DecVal, '1234.56');        // Text → Decimal
NumText := Format(42);              // Integer → Text
NumText := Format(Amount, 0, '<Precision,2:2>');  // Decimal with 2 decimals

// Date ↔ Text
Evaluate(DateVal, '01/15/2026');    // Text → Date (locale-dependent)
DateText := Format(Today());        // Date → Text

// Date ↔ DateTime
DTVal := CreateDateTime(DateVal, TimeVal);
DateOnly := DT2Date(DTVal);
TimeOnly := DT2Time(DTVal);
```

### Common Pitfall: `Text` vs `Code` Comparison

```al
var
    T: Text[20];
    C: Code[20];
begin
    T := 'hello';
    C := 'HELLO';

    if T = C then         // FALSE — Text is case-sensitive, Code is uppercase
        ...

    if UpperCase(T) = C then  // TRUE — explicit uppercase comparison
        ...
end;
```

______________________________________________________________________

## Quick Reference

| Type         | Default | Max          | Use For                  |
| ------------ | ------- | ------------ | ------------------------ |
| `Integer`    | 0       | ±2.1B        | Counters, entry nos.     |
| `BigInteger` | 0       | ±9.2×10¹⁸    | Large totals, IDs        |
| `Decimal`    | 0       | 18 digits    | Money, quantities        |
| `Boolean`    | false   | —            | Flags, conditions        |
| `Date`       | 0D      | 9999-12-31   | Calendar dates           |
| `Time`       | 0T      | 23:59:59.999 | Time of day              |
| `DateTime`   | 0DT     | —            | Timestamps               |
| `Duration`   | 0       | —            | Elapsed time (ms)        |
| `Text`       | ''      | 2048 chars   | User-readable strings    |
| `Code`       | ''      | 2048 chars   | Identifiers (auto-upper) |
| `Label`      | —       | —            | Translatable UI text     |
| `Char`       | 0       | 65535        | Single characters        |
| `Option`     | 0       | —            | Legacy; use Enum         |
| `Variant`    | —       | —            | Generic values           |
| `RecordId`   | —       | —            | Cross-table references   |
