# C# Operator Overloading Guide

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, operator overloading, implicit conversion, explicit conversion, comparison operators, arithmetic operators, user-defined operators, C# 14
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Operator overloading lets you define what built-in operators (`+`, `-`, `==`, `<`, etc.) mean when applied to your own types. The result is expressive, readable code for types where the mathematical or domain semantics are natural and unambiguous — `Vector2 + Vector2`, `Money * decimal`, `Temperature > Temperature`.

This article covers:

- When to use and when NOT to use operator overloading
- Syntax and compiler rules
- Overloadable vs. non-overloadable operators
- Pairing requirements enforced by the compiler
- A complete `Money` value-type example
- Implicit and explicit conversion operators
- `true` / `false` operators for tri-state logic
- C# 14 user-defined compound assignment and instance `++`/`--` operators
- Generic math and `INumber<T>` (C# 11+)

See also: [C# Language Fundamentals](CSHARP_LANGUAGE_FUNDAMENTALS.md) (structs, value types), [C# Generics & Collections Guide](CSHARP_GENERICS_COLLECTIONS_GUIDE.md) (generic math, `INumber<T>`), [C# Nullable Reference Types Guide](CSHARP_NULLABLE_REFERENCE_TYPES_GUIDE.md) (modern C# language features).

______________________________________________________________________

## When to Use Operator Overloading

### Good candidates

Operator overloading is appropriate when the type:

- **Models a mathematical or physical concept** — vectors, matrices, complex numbers, quaternions
- **Represents a unit or measurement** — `Money`, `Temperature`, `Length`, `Duration`
- **Has obvious, unambiguous semantics** for the operator — every reader of `a + b` should immediately know what it means for this type
- **Is a value type** (usually a `struct`) — operators on mutable reference types can surprise callers because `a == b` might mean identity, value equality, or something else depending on context

```csharp
// Natural and readable — operators make sense here:
Vector2 velocity = new Vector2(3, 4);
Vector2 acceleration = new Vector2(0, -9.8f);
Vector2 newVelocity = velocity + acceleration * deltaTime;

Temperature boiling = new Temperature(100, TemperatureUnit.Celsius);
Temperature freezing = new Temperature(0, TemperatureUnit.Celsius);
bool isHot = boiling > freezing; // true
```

### Bad candidates

Do NOT overload operators on:

- **Business objects** — `Order + Order`, `Customer == Customer` (use explicit `Merge()`, `IsSameCustomer()`)
- **Service classes** — any class that performs I/O, talks to a database, or holds mutable state
- **Types where the semantics are ambiguous** — does `Invoice * 2` double the line items or the totals?
- **Reference types used for identity comparisons** — overloading `==` on a class breaks the expected "same object?" check unless you override `Equals` and `GetHashCode` consistently

```csharp
// Avoid — unclear semantics, misleads readers:
Order combined = orderA + orderB;   // Does this merge line items? Add totals?
bool same = customerA == customerB; // Identity? Name match? ID match?
```

**Prefer explicit methods** for business objects:

```csharp
Order combined = Order.Merge(orderA, orderB);
bool same = customerA.HasSameIdentity(customerB);
```

______________________________________________________________________

## Syntax

```csharp
public static ReturnType operator OP(ParameterList)
```

Requirements enforced by the compiler:

| Rule                                               | Detail                                                        |
| -------------------------------------------------- | ------------------------------------------------------------- |
| Must be `public static`                            | No other access modifier or instance variation (before C# 14) |
| At least one parameter must be the containing type | Or a nullable version of it (`T?`)                            |
| Cannot use `ref`, `out`, `params` on parameters    | Parameters are passed by value                                |
| Cannot have default parameter values               | All parameters are required                                   |
| Return type is unrestricted                        | Can return any type, including `bool`                         |

```csharp
public readonly struct Celsius
{
    public double Value { get; }

    public Celsius(double value) => Value = value;

    // Both parameters are the containing type:
    public static Celsius operator +(Celsius a, Celsius b)
        => new Celsius(a.Value + b.Value);

    // One parameter is the containing type, other is a different type:
    public static Celsius operator *(Celsius c, double factor)
        => new Celsius(c.Value * factor);

    // Returns bool — return type need not be the containing type:
    public static bool operator >(Celsius a, Celsius b)
        => a.Value > b.Value;

    public static bool operator <(Celsius a, Celsius b)
        => a.Value < b.Value;
}
```

______________________________________________________________________

## Overloadable Operators

### Unary operators

| Operator      | Meaning                                                   |
| ------------- | --------------------------------------------------------- |
| `+x`          | Unary plus                                                |
| `-x`          | Unary negation                                            |
| `!x`          | Logical NOT                                               |
| `~x`          | Bitwise complement                                        |
| `++x` / `x++` | Increment (one definition covers both prefix and postfix) |
| `--x` / `x--` | Decrement (one definition covers both prefix and postfix) |
| `true`        | Used in `if (x)`, `while (x)`, `&&`, `\|\|`               |
| `false`       | Must pair with `true`                                     |

### Binary arithmetic operators

| Operator | Meaning        |
| -------- | -------------- |
| `x + y`  | Addition       |
| `x - y`  | Subtraction    |
| `x * y`  | Multiplication |
| `x / y`  | Division       |
| `x % y`  | Remainder      |

### Binary bitwise and shift operators

| Operator  | Notes                         |
| --------- | ----------------------------- |
| `x & y`   | Bitwise AND                   |
| `x \| y`  | Bitwise OR                    |
| `x ^ y`   | Bitwise XOR                   |
| `x << y`  | Left shift                    |
| `x >> y`  | Right shift                   |
| `x >>> y` | Unsigned right shift (C# 11+) |

### Comparison operators (must be paired)

| Operator | Required pair |
| -------- | ------------- |
| `==`     | `!=`          |
| `!=`     | `==`          |
| `<`      | `>`           |
| `>`      | `<`           |
| `<=`     | `>=`          |
| `>=`     | `<=`          |

### Non-overloadable operators

These operators cannot be overloaded. They have fixed compiler semantics:

`&&`, `||`, `[]`, `()`, `?.`, `??`, `=`, `->`, `.`, `new`, `typeof`, `sizeof`, `is`, `as`, `nameof`, `checked`, `unchecked`

> **Note**: `&&` and `||` are synthesized from `&`/`|` and `true`/`false` — overloading those four operators lets your type work with `&&` and `||` indirectly. The `[]` indexer is defined separately via an indexer declaration, not `operator []`.

______________________________________________________________________

## Pairing Rules

The C# compiler enforces pairing for certain operators. If you define one, you **must** define its pair in the same type declaration — otherwise the code will not compile.

| If you define… | You must also define… |
| -------------- | --------------------- |
| `==`           | `!=`                  |
| `<`            | `>`                   |
| `<=`           | `>=`                  |
| `true`         | `false`               |

Additionally, when you overload `==` on a class (reference type), the compiler emits a warning if you do not also override `Equals(object?)` and `GetHashCode()`. For value types (`struct`), the same guideline applies. Failing to do so leads to inconsistencies: `a == b` could return `true` while `a.Equals(b)` returns `false`, and `HashSet<T>` / `Dictionary<TKey, TValue>` will not work correctly.

```csharp
public readonly struct Point
{
    public int X { get; }
    public int Y { get; }

    public Point(int x, int y) => (X, Y) = (x, y);

    // Pairing required: == and !=
    public static bool operator ==(Point a, Point b) => a.X == b.X && a.Y == b.Y;
    public static bool operator !=(Point a, Point b) => !(a == b);

    // Required when overloading ==:
    public override bool Equals(object? obj) => obj is Point p && this == p;
    public override int GetHashCode() => HashCode.Combine(X, Y);

    // Pairing required: < and >
    // (comparing by distance from origin, for example)
    public static bool operator <(Point a, Point b)
        => (a.X * a.X + a.Y * a.Y) < (b.X * b.X + b.Y * b.Y);

    public static bool operator >(Point a, Point b) => b < a;

    // Pairing required: <= and >=
    public static bool operator <=(Point a, Point b) => !(a > b);
    public static bool operator >=(Point a, Point b) => !(a < b);
}
```

______________________________________________________________________

## Complete Example: `Money` Type

`Money` is a canonical operator-overloading candidate: it is a value type, arithmetic operations are unambiguous, and the domain naturally benefits from the concise operator syntax.

```csharp
public readonly struct Money : IEquatable<Money>
{
    public decimal Amount { get; }
    public string Currency { get; }

    public Money(decimal amount, string currency)
    {
        if (string.IsNullOrWhiteSpace(currency))
            throw new ArgumentException("Currency code must not be empty.", nameof(currency));

        Amount = amount;
        Currency = currency.ToUpperInvariant();
    }

    // --- Arithmetic ---

    public static Money operator +(Money a, Money b)
    {
        EnsureSameCurrency(a, b);
        return new Money(a.Amount + b.Amount, a.Currency);
    }

    public static Money operator -(Money a, Money b)
    {
        EnsureSameCurrency(a, b);
        return new Money(a.Amount - b.Amount, a.Currency);
    }

    /// <summary>Scale an amount by a dimensionless factor.</summary>
    public static Money operator *(Money m, decimal factor)
        => new Money(m.Amount * factor, m.Currency);

    /// <summary>Allow factor * money as well as money * factor.</summary>
    public static Money operator *(decimal factor, Money m)
        => m * factor;

    public static Money operator /(Money m, decimal divisor)
    {
        if (divisor == 0m) throw new DivideByZeroException("Cannot divide Money by zero.");
        return new Money(m.Amount / divisor, m.Currency);
    }

    /// <summary>Unary negation — e.g. a debit expressed as negative money.</summary>
    public static Money operator -(Money m)
        => new Money(-m.Amount, m.Currency);

    // --- Comparison (must pair == / != and < / > and <= / >=) ---

    public static bool operator ==(Money a, Money b)
        => a.Amount == b.Amount && a.Currency == b.Currency;

    public static bool operator !=(Money a, Money b) => !(a == b);

    public static bool operator <(Money a, Money b)
    {
        EnsureSameCurrency(a, b);
        return a.Amount < b.Amount;
    }

    public static bool operator >(Money a, Money b)  => b < a;
    public static bool operator <=(Money a, Money b) => !(a > b);
    public static bool operator >=(Money a, Money b) => !(a < b);

    // --- Equality overrides (required when == is overloaded) ---

    public bool Equals(Money other) => this == other;

    public override bool Equals(object? obj) => obj is Money m && this == m;

    public override int GetHashCode() => HashCode.Combine(Amount, Currency);

    // --- Helpers ---

    private static void EnsureSameCurrency(Money a, Money b)
    {
        if (a.Currency != b.Currency)
            throw new InvalidOperationException(
                $"Cannot operate on different currencies: {a.Currency} vs {b.Currency}.");
    }

    public override string ToString() => $"{Amount:F2} {Currency}";
}
```

Usage:

```csharp
var price  = new Money(100m, "USD");
var tax    = new Money(8.5m, "USD");
var total  = price + tax;            // 108.50 USD
var half   = total / 2m;             // 54.25 USD
var withVat = price * 1.2m;          // 120.00 USD
bool cheap = price < new Money(200m, "USD"); // true
```

______________________________________________________________________

## Implicit Conversion Operators

An **implicit conversion** is applied by the compiler automatically, without requiring a cast expression. Define one when:

- The conversion is **always safe** (no data loss, no exception)
- The conversion is **semantically obvious** and a cast would only add noise

```csharp
public static implicit operator TargetType(SourceType value) { ... }
```

### Example: `Meters` wrapping a `double`

```csharp
public readonly struct Meters
{
    public double Value { get; }

    public Meters(double value) => Value = value;

    /// <summary>
    /// Implicit: a Meters value is always representable as a double.
    /// Allows: double d = someMeters;
    /// </summary>
    public static implicit operator double(Meters m) => m.Value;

    /// <summary>
    /// Implicit: a literal double is a natural way to express meters.
    /// Allows: Meters m = 3.5;
    /// </summary>
    public static implicit operator Meters(double value) => new Meters(value);
}
```

```csharp
Meters distance = 42.0;        // implicit double → Meters
double raw = distance;         // implicit Meters → double
Meters sum = distance + 10.0;  // implicit on operand: 10.0 becomes Meters, then operator+ kicks in
```

### When NOT to use implicit conversions

Implicit conversions that can fail or lose data are confusing:

```csharp
// BAD — might throw at runtime with no cast to warn the caller:
public static implicit operator int(LargeNumber n) => checked((int)n.Value);

// GOOD — explicit cast signals to the reader that truncation is possible:
public static explicit operator int(LargeNumber n) => checked((int)n.Value);
```

______________________________________________________________________

## Explicit Conversion Operators

An **explicit conversion** requires the caller to write a cast. Use one when:

- The conversion **might lose precision** or **throw an exception**
- The conversion is a **narrowing** operation (e.g., `decimal` → `int`)
- You want the caller to **acknowledge** that the conversion is non-trivial

```csharp
public static explicit operator TargetType(SourceType value) { ... }
```

### Example: `DecimalNumber` to `int`

```csharp
public readonly struct DecimalNumber
{
    public decimal Value { get; }

    public DecimalNumber(decimal value) => Value = value;

    /// <summary>
    /// Explicit: truncates the fractional part; caller must acknowledge with a cast.
    /// </summary>
    public static explicit operator int(DecimalNumber d)
        => decimal.ToInt32(d.Value); // throws OverflowException if out of range

    public static implicit operator decimal(DecimalNumber d) => d.Value;
}
```

```csharp
var n = new DecimalNumber(3.7m);
int truncated = (int)n;   // 3 — caller sees the cast, expects truncation
decimal raw   = n;         // implicit — no cast needed, always safe
```

### Implicit vs. Explicit summary

| Characteristic                 | Implicit                      | Explicit               |
| ------------------------------ | ----------------------------- | ---------------------- |
| Cast syntax required           | No                            | Yes (`(T)value`)       |
| Use when                       | Always succeeds, no data loss | May lose data or throw |
| Compiler applies automatically | Yes                           | No                     |
| Reader sees conversion in code | No                            | Yes                    |

______________________________________________________________________

## `true` and `false` Operators

Defining `operator true` and `operator false` lets a type be used directly in:

- `if (x)` / `while (x)` / `do { } while (x)`
- Conditional expressions: `x ? a : b`
- Short-circuit operators `&&` and `||` (combined with `&` and `|` overloads)

This is distinct from defining an `implicit operator bool` — the `true`/`false` operators enable use in boolean contexts while keeping the type non-bool everywhere else.

### Example: `SqlBoolean` (tri-state logic)

```csharp
/// <summary>
/// SQL three-valued logic: True, False, or Null (unknown).
/// </summary>
public readonly struct SqlBoolean
{
    private readonly sbyte _value; // 1 = true, 0 = false, -1 = null/unknown

    public static readonly SqlBoolean True    = new SqlBoolean(1);
    public static readonly SqlBoolean False   = new SqlBoolean(0);
    public static readonly SqlBoolean Unknown = new SqlBoolean(-1);

    private SqlBoolean(sbyte value) => _value = value;

    public bool IsTrue    => _value == 1;
    public bool IsFalse   => _value == 0;
    public bool IsUnknown => _value == -1;

    // --- true/false operators (must be paired) ---

    /// <summary>Evaluates to true only when the value is definitively True.</summary>
    public static bool operator true(SqlBoolean sb)  => sb._value == 1;

    /// <summary>Evaluates to false only when the value is definitively False.</summary>
    public static bool operator false(SqlBoolean sb) => sb._value == 0;

    // --- Logical AND / OR (enable && and || via true/false) ---

    public static SqlBoolean operator &(SqlBoolean a, SqlBoolean b)
    {
        // SQL three-valued AND:
        if (a.IsFalse || b.IsFalse) return False;
        if (a.IsUnknown || b.IsUnknown) return Unknown;
        return True;
    }

    public static SqlBoolean operator |(SqlBoolean a, SqlBoolean b)
    {
        // SQL three-valued OR:
        if (a.IsTrue || b.IsTrue) return True;
        if (a.IsUnknown || b.IsUnknown) return Unknown;
        return False;
    }

    public static SqlBoolean operator !(SqlBoolean sb)
        => sb._value switch { 1 => False, 0 => True, _ => Unknown };

    public override string ToString()
        => _value switch { 1 => "True", 0 => "False", _ => "Unknown" };
}
```

Usage — the `if` statement calls `operator true`:

```csharp
SqlBoolean a = SqlBoolean.True;
SqlBoolean b = SqlBoolean.Unknown;

if (a)          // calls operator true(a) → true — branch taken
    Console.WriteLine("a is true");

if (b)          // calls operator true(b) → false — branch NOT taken
    Console.WriteLine("b is true");

// Short-circuit && desugars to: operator false(a) ? a : (a & b)
SqlBoolean result = a && b;  // Unknown (True AND Unknown = Unknown in SQL logic)
Console.WriteLine(result);   // "Unknown"
```

> **How `&&` works with `true`/`false`**: `x && y` is compiled as `operator false(x) ? x : operator &(x, y)`. `x || y` is compiled as `operator true(x) ? x : operator |(x, y)`. This is why you need both `true`/`false` AND `&`/`|` for short-circuit operators to work.

______________________________________________________________________

## C# 14: User-Defined Compound Assignment Operators

> **C# 14 feature** — requires .NET 10 / C# 14 language version. The user-defined compound assignment operator feature was in active design discussion as of mid-2025; verify the final syntax against the shipped C# 14 specification before use.

Before C# 14, compound assignment operators (`+=`, `-=`, `*=`, etc.) were always synthesized by the compiler: `x += y` was rewritten as `x = x + y`. This creates a new instance on every assignment — fine for immutable value types, but suboptimal for mutable types or collection-like types.

C# 14 allows you to define `operator +=` (and the other compound assignment operators) directly as **instance methods** that can mutate `this`:

```csharp
public void operator +=(TOther other) { ... }
```

### Syntax

```csharp
// C# 14: instance compound assignment — defined as a void instance method
public void operator +=(T other) { /* mutate this */ }
public void operator -=(T other) { /* mutate this */ }
public void operator *=(T other) { /* mutate this */ }
// ... and so on for /=, %=, &=, |=, ^=, <<=, >>=, >>>=
```

### Example: `MutableMoney`

```csharp
// C# 14 example
public class MutableMoney
{
    public decimal Amount { get; private set; }
    public string Currency { get; }

    public MutableMoney(decimal amount, string currency)
    {
        Amount = amount;
        Currency = currency.ToUpperInvariant();
    }

    // Standard binary operator — creates a new instance
    public static MutableMoney operator +(MutableMoney a, MutableMoney b)
    {
        if (a.Currency != b.Currency)
            throw new InvalidOperationException("Currency mismatch.");
        return new MutableMoney(a.Amount + b.Amount, a.Currency);
    }

    // C# 14: compound assignment — mutates this directly, no new allocation
    public void operator +=(MutableMoney other)
    {
        if (Currency != other.Currency)
            throw new InvalidOperationException("Currency mismatch.");
        Amount += other.Amount;
    }
}
```

```csharp
// Before C# 14: x += y compiled to x = x + y (new instance allocated)
// C# 14: x += y calls x.operator +=(y) — no new allocation, this is mutated

var wallet = new MutableMoney(100m, "USD");
wallet += new MutableMoney(50m, "USD"); // calls operator +=, Amount becomes 150
Console.WriteLine(wallet.Amount);       // 150
```

### When the C# 14 form matters

- **Mutable reference types** where you want `+=` to update in place without creating a new object
- **Collection-like types** where `+=` means "add element" and allocation of a new collection is undesirable
- **Performance-sensitive paths** where avoiding a heap allocation on every compound assignment is measurable

If you define both `operator +` and `operator +=` on a type, C# 14 prefers the explicit `operator +=` definition over synthesizing from `operator +`.

______________________________________________________________________

## C# 14: Instance `++` and `--` Operators

> **C# 14 feature** — requires .NET 10 / C# 14 language version.

Similarly, `++` and `--` can now be defined as instance methods that mutate `this`, instead of the compiler synthesizing `x = x + 1`:

```csharp
// C# 14: instance increment/decrement
public void operator ++() { /* mutate this */ }
public void operator --() { /* mutate this */ }
```

### Example: `Counter`

```csharp
// C# 14 example
public class Counter
{
    public int Value { get; private set; }

    public Counter(int initial) => Value = initial;

    // C# 14: mutating ++ — no new instance created
    public void operator ++() => Value++;

    public void operator --() => Value--;

    public override string ToString() => Value.ToString();
}
```

```csharp
var c = new Counter(0);
c++;  // calls c.operator ++() — Value becomes 1
c++;  // Value becomes 2
c--;  // Value becomes 1
Console.WriteLine(c); // "1"
```

> **Before C# 14**, `++` on a reference type would be compiled as `c = c + 1`, requiring `operator +(Counter, int)` to return a new `Counter`. The C# 14 form is more natural for types that are conceptually mutable accumulators.

______________________________________________________________________

## Generic Math and `INumber<T>` (C# 11+)

C# 11 / .NET 7 introduced **generic math** via **static abstract interface members**. This lets you write algorithms that are generic over numeric types — including your own operator-overloaded types — without requiring `dynamic` or reflection.

Key interfaces in `System.Numerics`:

| Interface                                       | What it constrains                                        |
| ----------------------------------------------- | --------------------------------------------------------- |
| `IAdditionOperators<TSelf, TOther, TResult>`    | `operator +`                                              |
| `ISubtractionOperators<TSelf, TOther, TResult>` | `operator -`                                              |
| `IMultiplyOperators<TSelf, TOther, TResult>`    | `operator *`                                              |
| `IDivisionOperators<TSelf, TOther, TResult>`    | `operator /`                                              |
| `IComparisonOperators<TSelf, TOther, TResult>`  | `<`, `>`, `<=`, `>=`                                      |
| `IEqualityOperators<TSelf, TOther, TResult>`    | `==`, `!=`                                                |
| `IIncrementOperators<TSelf>`                    | `++`                                                      |
| `IDecrementOperators<TSelf>`                    | `--`                                                      |
| `INumber<TSelf>`                                | Composite: combines arithmetic, comparison, parsing, etc. |
| `IAdditiveIdentity<TSelf, TResult>`             | Zero-like identity element                                |
| `IMultiplicativeIdentity<TSelf, TResult>`       | One-like identity element                                 |

### Implementing `IAdditionOperators` and `IAdditiveIdentity`

```csharp
using System.Numerics;

public readonly struct Vector2 :
    IAdditionOperators<Vector2, Vector2, Vector2>,
    ISubtractionOperators<Vector2, Vector2, Vector2>,
    IMultiplyOperators<Vector2, float, Vector2>,
    IAdditiveIdentity<Vector2, Vector2>,
    IUnaryNegationOperators<Vector2, Vector2>
{
    public float X { get; }
    public float Y { get; }

    public Vector2(float x, float y) => (X, Y) = (x, y);

    // IAdditiveIdentity: the zero vector is the additive identity
    public static Vector2 AdditiveIdentity => new Vector2(0f, 0f);

    public static Vector2 operator +(Vector2 a, Vector2 b) => new Vector2(a.X + b.X, a.Y + b.Y);
    public static Vector2 operator -(Vector2 a, Vector2 b) => new Vector2(a.X - b.X, a.Y - b.Y);
    public static Vector2 operator *(Vector2 v, float s)   => new Vector2(v.X * s, v.Y * s);
    public static Vector2 operator -(Vector2 v)            => new Vector2(-v.X, -v.Y);
}
```

### Writing a generic sum function

Because `Vector2` implements `IAdditionOperators<Vector2, Vector2, Vector2>` and provides `AdditiveIdentity`, it can be used with a generic sum:

```csharp
/// <summary>Sums a sequence of any type that supports + and has an additive identity.</summary>
public static T Sum<T>(IEnumerable<T> values)
    where T : IAdditionOperators<T, T, T>, IAdditiveIdentity<T, T>
{
    T total = T.AdditiveIdentity;
    foreach (T value in values)
        total += value;
    return total;
}

// Works with int, double, decimal, Vector2, Money (if it implements the interfaces), ...
Vector2[] vectors = { new(1, 2), new(3, 4), new(5, 6) };
Vector2 totalVec = Sum(vectors);  // (9, 12)

int[] numbers = { 1, 2, 3, 4, 5 };
int totalInt = Sum(numbers);      // 15
```

### When to implement generic math interfaces

Implement the relevant interfaces when your type:

- Will be used in generic algorithms (sum, average, interpolation)
- Is a numeric or measurement type
- Needs to participate in .NET's built-in generic math (e.g., `System.Linq.Enumerable.Sum<T>` overloads)

You are **not required** to implement these interfaces just because you overload operators — they are opt-in. Only add them when the generic math use case is real.

______________________________________________________________________

## Guidelines and Best Practices

### When to overload operators

| Scenario                                                                             | Recommendation                                                          |
| ------------------------------------------------------------------------------------ | ----------------------------------------------------------------------- |
| Value types with natural arithmetic (`Vector`, `Money`, `Temperature`, `Quaternion`) | Yes — overload `+`, `-`, `*`, `/`, comparison operators                 |
| Wrapping a numeric primitive (`Meters`, `Seconds`, `Percentage`)                     | Yes — overload arithmetic; consider `implicit` from/to the wrapped type |
| Geometric types (`Rectangle`, `Color`, `Matrix`)                                     | Usually yes — follow the domain's mathematical conventions              |
| Collections or aggregates (`OrderCollection`)                                        | Generally no — use explicit methods                                     |
| Business entities (`Customer`, `Invoice`, `Order`)                                   | No — operations should be named methods with clear intent               |
| Service or repository classes                                                        | Never — these are not value types with mathematical semantics           |

### Respect mathematical invariants

If you overload `+`, make sure it behaves like addition. Readers will assume standard laws:

| Law                                         | What it means                                                                       |
| ------------------------------------------- | ----------------------------------------------------------------------------------- |
| Commutativity: `a + b == b + a`             | For types where this applies (not always — string concatenation is not commutative) |
| Associativity: `(a + b) + c == a + (b + c)` | For addition and multiplication                                                     |
| Distributivity: `a * (b + c) == a*b + a*c`  | For multiplication over addition                                                    |
| Identity: `a + zero == a`                   | Zero element should exist if natural                                                |

Violating these without a documented reason creates subtle bugs and surprises.

### Mutable reference types

Avoid overloading `==` on mutable reference types unless you are prepared to deal with the full consequences (consistent `Equals`, `GetHashCode`, `IEquatable<T>`, and awareness that dictionaries may break if the key is mutated after insertion).

### Prefer `readonly struct` for operator-overloaded types

Operator-overloaded types are usually value types. Mark them `readonly struct` to:

- Signal immutability to callers
- Prevent defensive copies in `in`-parameter scenarios
- Enable compiler optimizations

```csharp
// Preferred pattern:
public readonly struct Money { ... }
public readonly struct Vector2 { ... }
public readonly struct Temperature { ... }
```

### Summary checklist

Before shipping an operator-overloaded type:

- [ ] Type is `readonly struct` (or has documented reason to be a class)
- [ ] `==` is paired with `!=`
- [ ] `<` is paired with `>`; `<=` is paired with `>=`
- [ ] `true` is paired with `false` (if used)
- [ ] `Equals(object?)` and `GetHashCode()` are overridden when `==` is overloaded
- [ ] Implement `IEquatable<T>` to avoid boxing in generic contexts
- [ ] Implicit conversions are lossless and always succeed
- [ ] Explicit conversions document what can go wrong (overflow, truncation)
- [ ] Mathematical invariants (commutativity, associativity where applicable) are respected
- [ ] C# 14 compound assignments (`operator +=`) are used only on mutable types where the mutating semantics are the right choice
