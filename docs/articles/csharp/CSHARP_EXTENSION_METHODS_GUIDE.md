# C# Extension Methods Guide

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, Extension Methods, this keyword, static class, extension blocks, C# 14, extension properties, fluent API
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Extension methods let you add new methods to an existing type without modifying its source, subclassing it, or recompiling it. They are the backbone of LINQ (which extends `IEnumerable<T>`) and the fluent-API pattern. This article covers classic extension methods (C# 3), advanced forms (`ref` extensions, generic constraints, interface extensions), the fluent-builder pattern, and the new `extension` block syntax introduced in C# 14 / .NET 10.

See also: [C# Language Fundamentals](CSHARP_LANGUAGE_FUNDAMENTALS.md) (type system, static classes), [C# LINQ Guide](CSHARP_LINQ_GUIDE.md) (LINQ as extension methods in practice).

______________________________________________________________________

## Classic Extension Methods (C# 3 / .NET 3.5)

### Syntax

```csharp
// Must be: static class, not nested, not generic
public static class StringExtensions
{
    // Return type  method name  'this' marks the extended type
    public static bool IsNullOrEmpty(this string? value)
        => string.IsNullOrEmpty(value);

    public static string Truncate(this string value, int maxLength)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(maxLength);
        return value.Length <= maxLength ? value : value[..maxLength];
    }
}
```

### Rules

| Rule                                  | Detail                                                    |
| ------------------------------------- | --------------------------------------------------------- |
| Host class must be `static`           | Non-static or nested classes are rejected by the compiler |
| Host class must be non-generic        | `public static class Ext<T>` is not allowed               |
| Host class must be non-nested         | Cannot be defined inside another class                    |
| First parameter carries `this`        | Only the first parameter uses the `this` modifier         |
| `this` parameter type = extended type | Can be any type: class, struct, interface, delegate, enum |

### Compiler Desugaring

Extension method calls are syntactic sugar for static calls:

```csharp
// These two lines compile to identical IL:
bool empty = myString.IsNullOrEmpty();
bool empty = StringExtensions.IsNullOrEmpty(myString);
```

The compiler performs the rewrite at compile time — there is no runtime overhead beyond a normal static call.

### Namespace Import Requirement

The extension class's namespace **must be in scope** via a `using` directive:

```csharp
// Without this using, "myString.IsNullOrEmpty()" is a compile error:
using MyApp.Extensions;

string myString = "hello";
bool result = myString.IsNullOrEmpty(); // resolved via namespace import
```

If two `using` directives both bring in extension methods with the same signature, the compiler emits an ambiguity error and you must fall back to the static call syntax:

```csharp
// Resolves ambiguity by calling static directly:
StringExtensionsA.Truncate(myString, 10);
```

______________________________________________________________________

## Binding Priority

Extension methods are a **fallback** — the compiler only considers them when no instance method matches:

```csharp
public class Order
{
    public string Format() => "instance";
}

public static class OrderExtensions
{
    public static string Format(this Order o) => "extension"; // never reached
}

var order = new Order();
Console.WriteLine(order.Format()); // "instance" — instance method wins
```

### When Two Extension Methods Conflict

The compiler resolves ambiguity using namespace proximity:

1. **Inner namespace wins over outer** — a method in `MyApp.Orders` beats one in `MyApp` when called from within `MyApp.Orders`.
1. **If both namespaces are imported at the same level** — compilation fails with an ambiguity error; fall back to static call syntax.

```csharp
// Namespace A defines: static bool IsValid(this Order o)
// Namespace B defines: static bool IsValid(this Order o)

using A;
using B;

order.IsValid(); // CS0121 ambiguous call — compiler error
A.OrderExtensions.IsValid(order); // explicit resolution
```

Extension methods in the **same assembly** as the call site are preferred over those in referenced assemblies when namespaces are equal.

______________________________________________________________________

## Extension Methods on Interfaces

Extending an interface lets you provide shared behavior to every implementor without touching their source:

```csharp
// Contract
public interface IHasTimestamp
{
    DateTime CreatedAt { get; }
}

// Extension
public static class TimestampExtensions
{
    public static bool IsOlderThan(this IHasTimestamp entity, TimeSpan age)
        => DateTime.UtcNow - entity.CreatedAt > age;

    public static string AgeDescription(this IHasTimestamp entity)
    {
        var age = DateTime.UtcNow - entity.CreatedAt;
        return age.TotalDays switch
        {
            < 1   => "today",
            < 7   => "this week",
            < 30  => "this month",
            _     => $"{(int)age.TotalDays} days ago"
        };
    }
}

// Any type that implements IHasTimestamp gets these methods for free:
public class Invoice : IHasTimestamp
{
    public DateTime CreatedAt { get; init; }
}

var inv = new Invoice { CreatedAt = DateTime.UtcNow.AddDays(-10) };
Console.WriteLine(inv.IsOlderThan(TimeSpan.FromDays(7))); // True
Console.WriteLine(inv.AgeDescription());                   // "this month"
```

This is exactly how LINQ works: `Where`, `Select`, `GroupBy`, and every other standard operator are extension methods on `IEnumerable<T>`.

______________________________________________________________________

## `ref` Extension Methods for Structs (C# 7.2+)

By default, extension methods receive structs **by value** — mutations are invisible to the caller:

```csharp
public struct Point { public int X; public int Y; }

// Non-ref: caller sees no change
public static class PointExtensions
{
    public static void MoveByValue(this Point p, int dx, int dy)
    {
        p.X += dx; // modifies a copy
        p.Y += dy;
    }
}

var pt = new Point { X = 1, Y = 2 };
pt.MoveByValue(3, 4);
Console.WriteLine(pt.X); // still 1 — copy was modified
```

To mutate the struct in place, add `ref`:

```csharp
public static class PointExtensions
{
    // 'ref' on the 'this' parameter — mutates in place
    public static void Move(this ref Point p, int dx, int dy)
    {
        p.X += dx;
        p.Y += dy;
    }

    public static void Reset(this ref Point p)
    {
        p = default;
    }
}

var pt = new Point { X = 1, Y = 2 };
pt.Move(3, 4);
Console.WriteLine(pt.X); // 4 — original struct was mutated
```

### Constraints on `ref` Extension Methods

- The `this ref` parameter type must be a value type (struct, or an unconstrained generic that is pinned to a struct).
- The variable must be a local or field — you cannot call a `ref` extension on a value returned from a property or method (it is not an lvalue).
- Cannot be called on boxing targets (e.g., a struct stored in an `object` variable).

______________________________________________________________________

## Generic Extension Methods

Extension methods can be generic, and type inference normally eliminates the need to specify type arguments:

```csharp
public static class EnumerableExtensions
{
    // Filter out nulls, narrowing the element type from T? to T
    public static IEnumerable<T> WhereNotNull<T>(
        this IEnumerable<T?> source)
        where T : class
    {
        foreach (var item in source)
        {
            if (item is not null)
                yield return item;
        }
    }

    // Batch an IEnumerable into fixed-size chunks (pre-.NET 6 alternative to Chunk)
    public static IEnumerable<IReadOnlyList<T>> Batch<T>(
        this IEnumerable<T> source, int size)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(size, 1);
        var batch = new List<T>(size);
        foreach (var item in source)
        {
            batch.Add(item);
            if (batch.Count == size)
            {
                yield return batch.AsReadOnly();
                batch = new List<T>(size);
            }
        }
        if (batch.Count > 0)
            yield return batch.AsReadOnly();
    }
}

// Type argument inferred from usage:
string?[] names = ["Alice", null, "Bob", null, "Carol"];
IEnumerable<string> valid = names.WhereNotNull(); // T inferred as string

int[] nums = [1, 2, 3, 4, 5];
foreach (var chunk in nums.Batch(2))
    Console.WriteLine(string.Join(", ", chunk));
// 1, 2
// 3, 4
// 5
```

### Generic Constraints Work the Same as on Regular Methods

```csharp
public static class ComparableExtensions
{
    public static T Clamp<T>(this T value, T min, T max)
        where T : IComparable<T>
    {
        if (value.CompareTo(min) < 0) return min;
        if (value.CompareTo(max) > 0) return max;
        return value;
    }
}

int x = 15.Clamp(0, 10); // 10
```

______________________________________________________________________

## Fluent API Pattern

Extension methods that return the extended type (or a compatible type) can be chained, forming a readable fluent API:

```csharp
public class QueryBuilder
{
    private string _table = "";
    private readonly List<string> _conditions = [];
    private int? _limit;

    public string Build()
    {
        var sql = $"SELECT * FROM {_table}";
        if (_conditions.Count > 0)
            sql += " WHERE " + string.Join(" AND ", _conditions);
        if (_limit.HasValue)
            sql += $" LIMIT {_limit}";
        return sql;
    }

    // Expose state for extensions
    internal string Table { get => _table; set => _table = value; }
    internal List<string> Conditions => _conditions;
    internal int? Limit { get => _limit; set => _limit = value; }
}

public static class QueryBuilderExtensions
{
    // Returns the same instance — enables chaining
    public static QueryBuilder From(this QueryBuilder qb, string table)
    {
        qb.Table = table;
        return qb;
    }

    public static QueryBuilder Where(this QueryBuilder qb, string condition)
    {
        qb.Conditions.Add(condition);
        return qb;
    }

    public static QueryBuilder Take(this QueryBuilder qb, int limit)
    {
        qb.Limit = limit;
        return qb;
    }
}

// Fluent usage:
string sql = new QueryBuilder()
    .From("Orders")
    .Where("Status = 'Open'")
    .Where("Amount > 100")
    .Take(50)
    .Build();

// SELECT * FROM Orders WHERE Status = 'Open' AND Amount > 100 LIMIT 50
```

### Returning `this` vs. Returning a New Value

| Pattern               | When to Use                                           | Example                            |
| --------------------- | ----------------------------------------------------- | ---------------------------------- |
| Return same instance  | Mutable builder objects — chain configures the object | `qb.Where(...); return qb;`        |
| Return new value      | Immutable objects — each step produces a new value    | `record`-based pipelines           |
| Return different type | Pipeline stages that change type                      | `IQueryable<T>` → `IEnumerable<T>` |

______________________________________________________________________

## C# 14 `extension` Blocks (NEW in C# 14 / .NET 10)

> **Version requirement**: C# 14, .NET 10. This is a new language feature — it is not available in C# 13 or earlier.

C# 14 introduces a new `extension` keyword that groups extensions for a specific type into a block. This syntax is more readable than scattered static methods and, crucially, enables **extension properties** and **extension operators** — capabilities that classic extension methods cannot provide.

### Basic Syntax

```csharp
// No static class wrapper needed — the extension block IS the container
extension(string s)
{
    public bool IsEmail => s.Contains('@') && s.Contains('.');

    public string Truncate(int maxLength)
        => s.Length <= maxLength ? s : s[..maxLength] + "…";
}
```

Usage is identical to classic extension methods:

```csharp
string email = "user@example.com";
Console.WriteLine(email.IsEmail);           // True  (extension property)
Console.WriteLine(email.Truncate(8));       // "user@ex…"
```

### Extension Properties

Classic extension methods cannot add properties — only methods. Extension blocks can:

```csharp
extension(string s)
{
    // Instance property
    public bool IsPalindrome
    {
        get
        {
            var reversed = new string(s.Reverse().ToArray());
            return string.Equals(s, reversed, StringComparison.OrdinalIgnoreCase);
        }
    }

    // Read-write extension property (uncommon but valid)
    // NOTE: read-write extension properties require a backing store external
    // to the value (e.g., a ConditionalWeakTable). Most extension properties
    // are read-only computed properties.
}

Console.WriteLine("racecar".IsPalindrome); // True
Console.WriteLine("hello".IsPalindrome);   // False
```

### Extension Static Members

Extension blocks can also add static members to a type:

```csharp
extension(DateTime)
{
    // Static factory accessed as DateTime.Today is, but custom
    public static DateTime StartOfWeek(DayOfWeek startDay = DayOfWeek.Monday)
    {
        var today = DateTime.Today;
        int diff = ((int)today.DayOfWeek - (int)startDay + 7) % 7;
        return today.AddDays(-diff);
    }
}

DateTime monday = DateTime.StartOfWeek(); // extension static member
```

### Extension Operators

Extension blocks can define operators for types you do not own:

```csharp
extension(TimeSpan ts)
{
    // Allows: someTimeSpan * 3
    public static TimeSpan operator *(TimeSpan left, int factor)
        => TimeSpan.FromTicks(left.Ticks * factor);

    // Allows: 3 * someTimeSpan
    public static TimeSpan operator *(int factor, TimeSpan right)
        => TimeSpan.FromTicks(right.Ticks * factor);
}

TimeSpan delay = TimeSpan.FromSeconds(5);
TimeSpan tripled = delay * 3; // 15 seconds
```

### Differences from Classic Extension Methods

| Capability                | Classic (`static class`)      | C# 14 `extension` block |
| ------------------------- | ----------------------------- | ----------------------- |
| Instance methods          | Yes                           | Yes                     |
| Instance properties       | No                            | Yes                     |
| Static members            | No (only instance extensions) | Yes                     |
| Operators                 | No                            | Yes                     |
| Namespace import required | Yes                           | Yes                     |
| Generic host class        | No                            | No                      |
| Nested in another type    | No                            | No                      |
| Available since           | C# 3 / .NET 3.5               | C# 14 / .NET 10         |

### Current Limitations (C# 14 initial release)

- The `extension` block itself cannot introduce additional generic type parameters beyond those on the extended type. For example, `extension<TKey, TValue>(Dictionary<TKey, TValue> d)` is not supported in the initial release.
- Extension blocks do not support adding instance fields or auto-properties backed by fields (the extended type's layout cannot change).
- You cannot apply attributes to the extended type via an extension block.

______________________________________________________________________

## Common Extension Patterns

### 1. Predefined Type Extensions

Extend BCL types to add domain-agnostic helpers:

```csharp
public static class IntExtensions
{
    public static bool IsBetween(this int value, int min, int max)
        => value >= min && value <= max;

    public static int Times(this int count, Action action)
    {
        for (int i = 0; i < count; i++) action();
        return count;
    }
}

public static class EnumerableExtensions
{
    public static bool None<T>(this IEnumerable<T> source, Func<T, bool> predicate)
        => !source.Any(predicate);

    public static IEnumerable<(int Index, T Item)> Indexed<T>(this IEnumerable<T> source)
        => source.Select((item, i) => (i, item));
}

5.Times(() => Console.Write("* ")); // * * * * *

var items = new[] { "a", "b", "c" };
foreach (var (i, item) in items.Indexed())
    Console.WriteLine($"{i}: {item}");
```

### 2. Domain Model Extensions — Behavior Without Modifying DTOs

Separate behavior from data transfer objects by keeping extensions in a dedicated layer:

```csharp
// DTO — pure data, no methods
public record OrderDto(
    Guid Id,
    decimal Amount,
    string Status,
    DateTime CreatedAt);

// Behavior added via extensions, not by modifying OrderDto
namespace MyApp.Domain
{
    public static class OrderDtoExtensions
    {
        public static bool IsOpen(this OrderDto o) => o.Status == "Open";
        public static bool IsOverdue(this OrderDto o)
            => o.IsOpen() && DateTime.UtcNow - o.CreatedAt > TimeSpan.FromDays(30);
        public static decimal VatAmount(this OrderDto o, decimal rate = 0.20m)
            => o.Amount * rate;
    }
}
```

### 3. Layer-Specific Extensions — Mapping in a Separate Namespace

Mapping logic belongs in the application layer, not the domain model. Using a separate namespace keeps the import explicit:

```csharp
// Application layer — only imported where mapping is needed
namespace MyApp.Application.Mapping
{
    public static class OrderMappingExtensions
    {
        public static OrderViewModel ToViewModel(this OrderDto dto)
            => new(dto.Id, dto.Amount, dto.Status, dto.CreatedAt.ToLocalTime());

        public static IEnumerable<OrderViewModel> ToViewModels(
            this IEnumerable<OrderDto> dtos)
            => dtos.Select(d => d.ToViewModel());
    }
}

// Only files in the Application layer import this namespace:
using MyApp.Application.Mapping;

var viewModels = orders.ToViewModels();
```

______________________________________________________________________

## What Extension Methods Cannot Do

| Limitation                                             | Reason                                                                                                                  |
| ------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------- |
| Cannot access private members                          | Extensions are external callers — they see only `public`/`internal`/`protected` (when `this` is a derived type) members |
| Cannot override instance methods                       | Instance methods always win; an extension with the same signature is silently ignored                                   |
| Cannot add instance fields                             | The extended type's memory layout is fixed at compile time                                                              |
| Cannot be used as attributes                           | `[SomeExtension]` syntax is not available for attributes defined via extension methods                                  |
| Cannot be discovered by reflection as instance methods | `typeof(string).GetMethod("IsEmail")` returns `null` — reflection sees them as static methods on the extension class    |
| `this ref` not allowed on class types                  | `ref` extensions are limited to value types (structs)                                                                   |

______________________________________________________________________

## Key Rules Summary

| Rule                                              | Detail                                                              |
| ------------------------------------------------- | ------------------------------------------------------------------- |
| Static non-nested non-generic class               | Classic extension methods require this host                         |
| `this` on first parameter only                    | Subsequent parameters are ordinary                                  |
| Namespace import required                         | Extensions are invisible without the correct `using`                |
| Instance methods always win                       | Never use extensions to shadow instance members — it silently fails |
| `ref this` for in-place struct mutation           | Without `ref`, struct extensions receive a copy                     |
| C# 14 `extension` blocks for properties/operators | Classic methods cannot add properties or operators                  |
| Fluent APIs return the same instance              | Return `this` (or the type) to enable chaining                      |
