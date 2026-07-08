# C# Language Fundamentals

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, Value Types, Reference Types, Nullable, Operators, Control Flow, Pattern Matching, Loops, Casting, switch expression
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Core C# language mechanics: value vs reference types, built-in types, operators, control flow, pattern matching, loops, and casting. Foundational reference for writing idiomatic C#.

______________________________________________________________________

## Value Types vs Reference Types

|            | Value Type                      | Reference Type                          |
| ---------- | ------------------------------- | --------------------------------------- |
| Storage    | Contains data directly          | Contains reference to heap object       |
| Default    | Type default (0, false, etc.)   | `null`                                  |
| Assignment | Copies the value                | Copies the reference                    |
| Examples   | `int`, `struct`, `enum`, `bool` | `string`, `class`, `array`, `interface` |

```csharp
// Value type — copy semantics
int a = 5;
int b = a;  // copy
b = 10;
Console.WriteLine(a); // 5 — unchanged

// Reference type — reference semantics
int[] arr1 = { 1, 2, 3 };
int[] arr2 = arr1;    // same array
arr2[0] = 99;
Console.WriteLine(arr1[0]); // 99 — mutation visible
```

**Struct with reference-type field**: the reference is copied; both copies share the same heap object.

______________________________________________________________________

## Built-in Types

### Integer Types

| Keyword         | Range             | Size           |
| --------------- | ----------------- | -------------- |
| `byte`          | 0–255             | 8-bit unsigned |
| `sbyte`         | -128–127          | 8-bit signed   |
| `short`         | -32,768–32,767    | 16-bit         |
| `int`           | ±2.1×10⁹          | 32-bit         |
| `long`          | ±9.2×10¹⁸         | 64-bit         |
| `uint`, `ulong` | unsigned variants | 32/64-bit      |
| `nint`, `nuint` | platform size     | 32 or 64-bit   |

```csharp
int hex     = 0x2A;          // hex literal
int binary  = 0b_0010_1010;  // binary literal with separator
long big    = 9_999_999_999L; // L suffix required for long
uint u      = 42u;
ulong ul    = 18_000_000_000UL;
```

### Floating-Point Types

| Keyword   | Precision     | Suffix         |
| --------- | ------------- | -------------- |
| `float`   | ~6–9 digits   | `F`            |
| `double`  | ~15–17 digits | `D` (optional) |
| `decimal` | 28–29 digits  | `M`            |

```csharp
float  f = 3_000.5F;
double d = 3.934_001;
decimal m = 400.75M;       // exact decimal arithmetic
```

Use `decimal` for financial calculations — it can represent `0.1` exactly; `double` cannot.

### bool and char

```csharp
bool flag = true;
char c = 'A';
char newline = '\n';
char unicode = '\u0041'; // 'A' — Unicode escape
```

______________________________________________________________________

## Nullable Value Types

`T?` (syntactic sugar for `Nullable<T>`) — holds all values of `T` plus `null`.

```csharp
int? a = null;
int? b = 42;

// Check and extract
if (b.HasValue)
    Console.WriteLine(b.Value);  // 42

// Pattern matching (preferred)
if (b is int value)
    Console.WriteLine(value);

// Null-coalescing
int c = a ?? -1;          // -1
int d = a.GetValueOrDefault(-1); // -1

// Lifted operators — null propagates
int? result = a + b;  // null (because a is null)
```

______________________________________________________________________

## Operators

### Arithmetic

```csharp
7 / 2         // 3     (integer division truncates toward zero)
-7 / 2        // -3    (not -4 — truncation, not floor)
7 % 2         // 1     (remainder; sign matches left operand)
2 << 3        // 16    (left shift)
```

Integer division by zero throws `DivideByZeroException`. Float/double division by zero produces `Infinity` or `NaN`.

### Null-Coalescing `??` and `??=`

```csharp
string? name = null;
string display = name ?? "Anonymous";   // "Anonymous"

// Assign only if null
list ??= new List<int>();               // initializes if null
```

### Null-Conditional `?.` and `?[]`

```csharp
string? city = person?.Address?.City;   // null if any link is null
int? first = list?[0];                  // null if list is null
EventHandler?.Invoke(this, args);       // safe event raise
```

### Range `..`

```csharp
int[] arr = { 0, 1, 2, 3, 4, 5 };
int[] sub = arr[1..4]; // { 1, 2, 3 }
int[] tail = arr[2..]; // { 2, 3, 4, 5 }
string end = "Hello, World!"[7..]; // "World!"
```

______________________________________________________________________

## Control Flow

### if / else if / else

```csharp
if (score >= 90)
    grade = 'A';
else if (score >= 80)
    grade = 'B';
else
    grade = 'C';
```

### switch Statement

Patterns evaluated top-to-bottom. Every section must end with `break`, `return`, or `throw`.

```csharp
switch (measurement)
{
    case < 0.0:
        Console.WriteLine("Too low");
        break;
    case > 15.0:
        Console.WriteLine("Too high");
        break;
    case double.NaN:
        Console.WriteLine("Failed");
        break;
    default:
        Console.WriteLine("OK");
        break;
}

// Multiple labels on same section
switch (day)
{
    case DayOfWeek.Saturday:
    case DayOfWeek.Sunday:
        Console.WriteLine("Weekend");
        break;
}
```

### switch Expression (C# 8+)

Returns a value. `_` is catch-all. Non-exhaustive switch throws `SwitchExpressionException` at runtime.

```csharp
static string Classify(double m) => m switch
{
    < -4.0     => "Too low",
    > 10.0     => "Too high",
    double.NaN => "Unknown",
    _          => "Acceptable",
};

// Enum mapping
static Orientation ToOrientation(Direction d) => d switch
{
    Direction.Up    => Orientation.North,
    Direction.Down  => Orientation.South,
    Direction.Left  => Orientation.West,
    Direction.Right => Orientation.East,
    _ => throw new ArgumentOutOfRangeException(nameof(d))
};
```

______________________________________________________________________

## Pattern Matching

### Type / Declaration Pattern

```csharp
object obj = "Hello";
if (obj is string s)
    Console.WriteLine(s.ToUpper()); // HELLO

// Null check (no user == invoked)
if (input is null) return;
if (input is not null) { /* ... */ }
```

### Constant Pattern

```csharp
static decimal Price(int count) => count switch
{
    1 => 12.0m,
    2 => 20.0m,
    0 => 0.0m,
    _ => throw new ArgumentException()
};
```

### Relational Pattern

```csharp
static string Season(DateTime d) => d.Month switch
{
    >= 3 and < 6  => "Spring",
    >= 6 and < 9  => "Summer",
    >= 9 and < 12 => "Autumn",
    _             => "Winter",
};
```

### Logical Patterns (`and`, `or`, `not`)

Precedence: `not` > `and` > `or`. Use parentheses to clarify.

```csharp
static bool IsLetter(char c) =>
    c is (>= 'a' and <= 'z') or (>= 'A' and <= 'Z');

if (input is not null) { /* ... */ }
```

### Property Pattern

```csharp
static bool IsConferenceDay(DateTime d) =>
    d is { Year: 2026, Month: 5, Day: 19 or 20 or 21 };

// Non-null check via empty property pattern
if (GetValue() is { } nonNull)
    Console.WriteLine(nonNull);
```

### Positional Pattern

```csharp
static string ClassifyPoint(Point p) => p switch
{
    (0, 0) => "Origin",
    (0, _) => "Y-axis",
    (_, 0) => "X-axis",
    _      => "General",
};
```

### List Patterns

```csharp
int[] nums = { 1, 2, 3 };
Console.WriteLine(nums is [1, 2, 3]);           // True
Console.WriteLine(nums is [> 0, > 0, ..]);      // True (starts with 2 positives)
if (nums is [var first, _, _])
    Console.WriteLine(first);                    // 1
```

______________________________________________________________________

## Loops

```csharp
// for
for (int i = 0; i < 10; i++)
    Console.Write(i);

// foreach — any IEnumerable<T>
foreach (var item in collection)
    Process(item);

// while
while (queue.Count > 0)
    Process(queue.Dequeue());

// do-while — executes at least once
do
{
    input = Console.ReadLine();
} while (string.IsNullOrEmpty(input));

// break and continue
for (int i = 0; i < 10; i++)
{
    if (i == 3) continue; // skip 3
    if (i == 7) break;    // stop at 7
}
```

______________________________________________________________________

## `is` and `as` Operators

```csharp
// is — type test; also supports patterns
object b = new Base();
Console.WriteLine(b is Base);    // True
Console.WriteLine(b is Derived); // False

// is with declaration pattern — test + extract
if (obj is string text)
    Console.WriteLine(text.Length);

// as — returns null on failure (no exception)
IList<int>? list = sequence as IList<int>;
if (list != null)
    Console.WriteLine(list[0]);
```

| Scenario                   | Use                                 |
| -------------------------- | ----------------------------------- |
| Just check type            | `is`                                |
| Check + extract            | `is T varName`                      |
| Convert with null fallback | `as`                                |
| Convert, expect success    | `(T)expression` (throws on failure) |

______________________________________________________________________

## Casting and Conversion

```csharp
// Explicit cast — may throw or truncate
double x = 1234.7;
int a = (int)x;        // 1234 (truncates)

long big = 9_999_999_999L;
int small = (int)big;  // data loss — no exception in unchecked context

// Convert — handles null, overflow checking
int i = Convert.ToInt32("123");
int zero = Convert.ToInt32(null); // 0 (safe)

// TryParse — never throws
if (int.TryParse(input, out int result))
    Console.WriteLine(result);
else
    Console.WriteLine("Invalid");

// double.TryParse with culture
double.TryParse("3.14", NumberStyles.Any, CultureInfo.InvariantCulture, out double d);
```

______________________________________________________________________

## Key Rules

| Rule                    | Detail                                                                    |
| ----------------------- | ------------------------------------------------------------------------- |
| Integer division        | Truncates toward zero (not floor)                                         |
| `??=`                   | Assigns only if left side is null                                         |
| `?.Invoke()`            | Evaluates delegate once — thread-safe null check                          |
| Pattern `not`           | Binds tighter than `and`/`or` — use parentheses                           |
| `as` limits             | Reference, nullable, boxing, unboxing only — no user-defined conversions  |
| `switch` exhaustiveness | Non-exhaustive switch expression throws at runtime                        |
| `foreach` + mutation    | Modifying a collection while iterating throws `InvalidOperationException` |
