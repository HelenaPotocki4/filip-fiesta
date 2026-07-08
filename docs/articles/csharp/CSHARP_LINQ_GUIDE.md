# C# LINQ Guide

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, LINQ, IEnumerable, IQueryable, Where, Select, GroupBy, Join, OrderBy, Aggregate, Deferred Execution
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Language-Integrated Query (LINQ) to Objects — query and method syntax, deferred vs immediate execution, projection, filtering, ordering, grouping, joining, and aggregation. Covers `IEnumerable<T>` only; EF Core / `IQueryable<T>` is a separate concern.

______________________________________________________________________

## Query Syntax vs Method Syntax

Both forms are semantically equivalent — the compiler converts query expressions to method calls. They can be mixed freely.

```csharp
int[] scores = [97, 92, 81, 60];

// Query syntax
IEnumerable<int> q1 = from score in scores
                      where score > 80
                      select score;

// Method syntax
IEnumerable<int> q2 = scores.Where(score => score > 80);
```

**Operators that only have method syntax** (no query keyword): `Count`, `Sum`, `Min`, `Max`, `Average`, `Take`, `Skip`, `Distinct`, `Union`, `Intersect`, `Except`, `Any`, `All`, `Contains`, `ToList`, `ToArray`, `ToDictionary`.

______________________________________________________________________

## Deferred vs Immediate Execution

```csharp
int[] numbers = [0, 1, 2, 3, 4, 5, 6];

// Query defined — NOT yet executed
var query = from n in numbers where n % 2 == 0 select n;

// Query executes HERE, on each MoveNext()
foreach (int n in query) Console.Write(n); // 0 2 4 6
```

**Deferred operators** (return `IEnumerable<T>`): `Where`, `Select`, `SelectMany`, `Take`, `Skip`, `TakeWhile`, `SkipWhile`, `Distinct`, `Union`, `Intersect`, `Except`, `Join`, `GroupJoin`, `DefaultIfEmpty`, `Cast`, `OfType`.

Non-streaming deferred (must read all source first): `OrderBy`, `OrderByDescending`, `ThenBy`, `ThenByDescending`, `GroupBy`, `Reverse`.

**Immediate operators** (execute on call): `ToList`, `ToArray`, `ToDictionary`, `Count`, `Sum`, `Min`, `Max`, `Average`, `Aggregate`, `First`, `FirstOrDefault`, `Last`, `Single`, `Any`, `All`, `Contains`.

```csharp
// Force execution and cache results
List<int> evens = numbers.Where(n => n % 2 == 0).ToList();
```

______________________________________________________________________

## Filtering: Where and OfType

```csharp
var words = new[] { "the", "quick", "brown", "fox" };

// Where
var short3 = words.Where(w => w.Length == 3); // "the", "fox"

// OfType — filters by type
object[] mixed = [1, "hello", 2.5, "world", 42];
var strings = mixed.OfType<string>(); // "hello", "world"
```

______________________________________________________________________

## Projection: Select and SelectMany

```csharp
// Select — one-to-one transform
var upper = words.Select(w => w.ToUpper()); // "THE", "QUICK", ...
var first = words.Select(w => w[0]);         // 't', 'q', ...

// Anonymous type projection
var pairs = words.Select(w => new { Word = w, Length = w.Length });

// Select with index
var indexed = words.Select((w, i) => $"{i}: {w}");

// SelectMany — flatten sequences
string[] phrases = ["red green", "blue white"];
var split = phrases.SelectMany(p => p.Split(' ')); // "red","green","blue","white"
```

______________________________________________________________________

## Ordering

```csharp
var names = new[] { "Charlie", "Alice", "Bob", "Dave" };

// Primary sort
var asc  = names.OrderBy(n => n);                          // ascending
var desc = names.OrderByDescending(n => n);                // descending

// Compound sort
var sorted = names
    .OrderBy(n => n.Length)           // primary: by length
    .ThenBy(n => n);                  // secondary: alphabetical

// Query syntax
var q = from n in names
        orderby n.Length, n
        select n;
```

`ThenBy`/`ThenByDescending` must chain after `OrderBy`/`OrderByDescending`. Calling `OrderBy().OrderBy()` replaces the sort rather than adding a secondary key.

______________________________________________________________________

## Grouping

```csharp
var numbers = new[] { 1, 2, 3, 4, 5, 6, 7, 8 };

// GroupBy returns IEnumerable<IGrouping<TKey, TElement>>
var groups = numbers.GroupBy(n => n % 2 == 0 ? "even" : "odd");
foreach (var g in groups)
{
    Console.Write($"{g.Key}: ");
    foreach (int n in g) Console.Write(n + " ");
    Console.WriteLine();
}

// Query syntax with into (continuation) for further operations
var byLength =
    from word in words
    group word by word.Length into grp
    orderby grp.Key
    select grp;

// Compound key using anonymous type
var grouped = students.GroupBy(s => new { s.Year, IsHonors = s.Gpa > 3.5 });
```

`ToLookup()` is an immediate-execution alternative — builds a one-to-many dictionary upfront for repeated keyed access.

______________________________________________________________________

## Joining

### Inner Join — `Join()`

```csharp
// Method syntax
var result = students.Join(
    departments,
    s  => s.DepartmentId,
    d  => d.Id,
    (s, d) => new { StudentName = s.Name, DeptName = d.Name });

// Query syntax
var q = from s in students
        join d in departments on s.DepartmentId equals d.Id
        select new { s.Name, DeptName = d.Name };
```

### Left Outer Join — GroupJoin + DefaultIfEmpty

```csharp
var leftJoin =
    from s in students
    join d in departments on s.DepartmentId equals d.Id into gj
    from dept in gj.DefaultIfEmpty()
    select new { s.Name, DeptName = dept?.Name ?? "(none)" };
```

.NET 10 (preview) proposes `LeftJoin()` and `RightJoin()` directly on `Enumerable` — use `GroupJoin` + `DefaultIfEmpty` on earlier versions.

### Composite Key Join

```csharp
join s in students on
    new { First = t.FirstName, Last = t.LastName }
    equals new { s.FirstName, s.LastName }
```

Property names and order must match exactly.

______________________________________________________________________

## Aggregation

```csharp
int[] nums = [3, 1, 4, 1, 5, 9, 2, 6];

int count = nums.Count();                      // 8
int count2 = nums.Count(n => n > 4);          // 3
int sum    = nums.Sum();                       // 31
int min    = nums.Min();                       // 1
int max    = nums.Max();                       // 9
double avg = nums.Average();                   // 3.875

// Aggregate (fold/reduce)
// No seed — uses first element as accumulator (throws on empty)
string reversed = new[] { "the", "quick", "brown" }
    .Aggregate((acc, next) => next + " " + acc); // "brown quick the"

// With seed
int sumEvens = nums.Aggregate(0, (total, n) => n % 2 == 0 ? total + n : total);

// With seed + result selector
string longest = new[] { "apple", "banana", "cherry", "kiwi" }
    .Aggregate(
        "apple",
        (longest, next) => next.Length > longest.Length ? next : longest,
        result => result.ToUpper()); // "BANANA"
```

______________________________________________________________________

## Partitioning

```csharp
var nums = Enumerable.Range(0, 10);

nums.Take(3);                          // 0,1,2
nums.Skip(7);                          // 7,8,9
nums.TakeWhile(n => n < 5);           // 0,1,2,3,4
nums.SkipWhile(n => n < 5);           // 5,6,7,8,9
nums.Chunk(3);                         // [0,1,2],[3,4,5],[6,7,8],[9]
```

______________________________________________________________________

## Element Operators

```csharp
int[] arr = [1, 2, 3, 4, 5];

arr.First();                    // 1 — throws if empty
arr.First(n => n > 3);         // 4 — throws if no match
arr.FirstOrDefault(n => n > 9); // 0 — default(int) when no match
arr.Last();                     // 5
arr.Single(n => n == 3);        // 3 — throws if 0 or 2+ matches
arr.ElementAt(2);               // 3
```

______________________________________________________________________

## Set Operations

```csharp
int[] a = [1, 2, 3, 4];
int[] b = [3, 4, 5, 6];

a.Distinct();        // [1,2,3,4] (removes dupes)
a.Union(b);          // [1,2,3,4,5,6]
a.Intersect(b);      // [3,4]
a.Except(b);         // [1,2]

// …By variants (.NET 6+) — compare by key
people.DistinctBy(p => p.Name);
people.ExceptBy(excludeNames, p => p.Name);
```

______________________________________________________________________

## Quantifiers

```csharp
var nums = new[] { 1, 2, 3, 4, 5 };

bool any = nums.Any(n => n > 4);      // true
bool all = nums.All(n => n > 0);      // true
bool has3 = nums.Contains(3);         // true
bool empty = Enumerable.Empty<int>().Any(); // false
```

______________________________________________________________________

## `let` and `into` in Query Syntax

```csharp
// let — introduce a range variable to avoid recomputing
var q = from s in students
        let percentile = GetPercentile(s)
        group new { s.Name } by percentile into pctGroup
        orderby pctGroup.Key
        select pctGroup;

// into — continuation after group/select
var q2 = from word in words
         group word.ToUpper() by word.Length into grp
         orderby grp.Key
         select new { Length = grp.Key, Words = grp };
```

______________________________________________________________________

## Anonymous Types in Projections

```csharp
// Project to anonymous type — use var
var pairs = students.Select(s => new { s.Name, s.Score });
foreach (var p in pairs)
    Console.WriteLine($"{p.Name}: {p.Score}");

// As join key — property names must match
join s in students on new { s.FirstName, s.LastName }
    equals new { t.FirstName, t.LastName }
```

Anonymous type properties are read-only. The compiler synthesizes `Equals`, `GetHashCode`, `ToString`.

______________________________________________________________________

## Key Rules

| Rule                     | Detail                                                                              |
| ------------------------ | ----------------------------------------------------------------------------------- |
| Deferred execution       | Query runs when enumerated, not when defined — source changes are reflected         |
| Non-streaming operators  | `OrderBy`, `GroupBy`, `Reverse` must read all source before yielding                |
| `ThenBy` chaining        | Must chain after `OrderBy`; calling `OrderBy().OrderBy()` replaces sort             |
| `Single` vs `First`      | `Single` throws if more than one element matches — use when exactly one is expected |
| LINQ + deferred mutation | Do not modify the source collection during deferred enumeration                     |
