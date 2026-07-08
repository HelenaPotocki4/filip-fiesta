# C# Generics & Collections Guide

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, Generics, Collections, List, Dictionary, HashSet, Queue, Stack, Array, IEnumerable, ICollection, IList, Constraints, Covariance
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Generic types and constraints, the full `List<T>` / `Dictionary` / `HashSet` / `Queue` / `Stack` API, iteration patterns, arrays, and the `IEnumerable<T>` / `ICollection<T>` / `IList<T>` interface hierarchy.

______________________________________________________________________

## Generic Types and Methods

```csharp
// Generic class — one type parameter
public class Container<T>
{
    private T _value;
    public Container(T value) => _value = value;
    public T Get() => _value;
}

// Multiple type parameters
Dictionary<string, int> scores = new() { ["Alice"] = 95 };

// Generic method — T inferred from argument
static void Print<T>(T value) => Console.WriteLine(value);
Print(42);       // T = int, inferred
Print("hello");  // T = string, inferred
```

______________________________________________________________________

## Type Constraints

```csharp
// Reference type only
class Repo<T> where T : class { }

// Value type only
class ValueBox<T> where T : struct { }

// Must have parameterless constructor
static T Create<T>() where T : new() => new T();

// Must implement interface
static T Max<T>(T a, T b) where T : IComparable<T>
    => a.CompareTo(b) >= 0 ? a : b;

// Must derive from base class AND implement interface AND have parameterless ctor
class EmployeeList<T> where T : notnull, Employee, IComparable<T>, new() { }

// Multiple parameters, separate constraints
class Test<T, U> where U : struct where T : Base, new() { }
```

| Constraint             | Meaning                                                   |
| ---------------------- | --------------------------------------------------------- |
| `where T : struct`     | Non-nullable value type                                   |
| `where T : class`      | Non-nullable reference type                               |
| `where T : notnull`    | Non-nullable value or reference type (warning, not error) |
| `where T : new()`      | Has public parameterless constructor (must be last)       |
| `where T : BaseClass`  | Must be or derive from `BaseClass`                        |
| `where T : IInterface` | Must implement interface                                  |
| `where T : U`          | Must be or derive from type parameter `U`                 |

`new()` must be the last constraint. `class`/`struct` must be the first if present.

______________________________________________________________________

## List\<T>

```csharp
var list = new List<int> { 3, 1, 4, 1, 5 };
// Or C# 12: List<int> list = [3, 1, 4, 1, 5];

// Adding
list.Add(9);
list.AddRange(new[] { 2, 6 });
list.Insert(0, 0);          // insert at index

// Removing
list.Remove(1);             // removes first 1; returns bool
list.RemoveAt(0);           // removes at index
list.RemoveAll(n => n > 5); // removes all matching; returns count

// Searching
bool has4 = list.Contains(4);
int idx = list.IndexOf(5);           // -1 if not found
int first = list.Find(n => n % 2 == 0);
List<int> evens = list.FindAll(n => n % 2 == 0);

// Sorting
list.Sort();                         // ascending, in-place
list.Sort((a, b) => b.CompareTo(a)); // descending

// Other
list.ForEach(n => Console.Write(n));
list.Reverse();
list.Clear();

Console.WriteLine(list.Count);
Console.WriteLine(list.Capacity);  // internal array size
```

`Add` is O(1) amortized. Set `Capacity` upfront to avoid reallocations. `Contains` is O(n); use `HashSet` for frequent membership tests.

______________________________________________________________________

## Dictionary\<TKey, TValue>

```csharp
var dict = new Dictionary<string, int>
{
    ["Alice"] = 95,
    ["Bob"]   = 87,
};

// Safe access — preferred
if (dict.TryGetValue("Carol", out int score))
    Console.WriteLine(score);

// Add or update via indexer
dict["Dave"] = 91;       // adds if absent, updates if present

// dict.Add throws ArgumentException if key exists
// dict.TryAdd returns false instead (no throw)
dict.TryAdd("Eve", 88);

// Remove
bool removed = dict.Remove("Bob");
dict.Remove("Bob", out int removedScore);  // retrieves value while removing

// Iteration
foreach (var (name, val) in dict)          // deconstruction syntax
    Console.WriteLine($"{name}: {val}");

foreach (var kvp in dict)
    Console.WriteLine($"{kvp.Key}: {kvp.Value}");

Console.WriteLine(dict.Count);
bool hasAlice = dict.ContainsKey("Alice"); // O(1) average
bool has95 = dict.ContainsValue(95);       // O(n) — linear scan
```

Lookup, add, remove are O(1) amortized. Enumeration order reflects insertion order in practice (implementation detail, not guaranteed by interface contract).

______________________________________________________________________

## HashSet\<T>

```csharp
var set = new HashSet<int> { 1, 2, 3, 4 };
// Or C# 12: HashSet<int> set = [1, 2, 3, 4];

// Modification — Add returns false if already present
bool added = set.Add(5);   // true
bool dup   = set.Add(1);   // false — no error, just no-op

set.Remove(3);
bool has2 = set.Contains(2); // O(1) average

// Set operations (all modify the receiver)
var b = new HashSet<int> { 3, 4, 5, 6 };
set.UnionWith(b);            // set = {1,2,3,4,5,6}
set.IntersectWith(b);        // keeps only elements in both
set.ExceptWith(b);           // removes elements in b
set.SymmetricExceptWith(b);  // keeps elements in one but not both

// Predicates
bool isSubset = set.IsSubsetOf(b);
bool overlaps = set.Overlaps(b);
bool equals  = set.SetEquals(b);

// Deduplication
var unique = new HashSet<string>(existingList);
```

______________________________________________________________________

## Queue\<T>

FIFO (first-in, first-out).

```csharp
var queue = new Queue<string>();
queue.Enqueue("Build");
queue.Enqueue("Test");
queue.Enqueue("Deploy");

Console.WriteLine(queue.Peek());     // "Build" (not removed)
Console.WriteLine(queue.Dequeue());  // "Build" (removed)
Console.WriteLine(queue.Count);      // 2

// Non-throwing variants
if (queue.TryDequeue(out string next))
    Console.WriteLine(next);         // "Test"
if (queue.TryPeek(out string front))
    Console.WriteLine(front);        // "Deploy"
```

______________________________________________________________________

## Stack\<T>

LIFO (last-in, first-out).

```csharp
var stack = new Stack<string>();
stack.Push("first");
stack.Push("second");
stack.Push("third");

Console.WriteLine(stack.Peek()); // "third"
Console.WriteLine(stack.Pop());  // "third" (removed)
Console.WriteLine(stack.Count);  // 2

if (stack.TryPop(out string val))
    Console.WriteLine(val);      // "second"
```

______________________________________________________________________

## Arrays

```csharp
// Single-dimensional
int[] a = new int[5];              // default-initialized to 0
int[] b = { 1, 2, 3, 4, 5 };     // initializer
int[] c = [1, 2, 3, 4, 5];       // C# 12 collection expression

Console.WriteLine(c.Length);      // 5

Array.Sort(c);
Array.Reverse(c);
int idx = Array.IndexOf(c, 3);   // -1 if not found

// Multi-dimensional (rectangular)
int[,] matrix = { { 1, 2, 3 }, { 4, 5, 6 } };
int val = matrix[0, 1];           // 2
Console.WriteLine(matrix.GetLength(0)); // rows = 2
Console.WriteLine(matrix.GetLength(1)); // cols = 3

// Jagged (array of arrays — each row can differ in length)
int[][] jagged = [[1, 3, 5], [0, 2], [11, 22, 33, 44]];
int first = jagged[0][0];         // 1
Console.WriteLine(jagged[2].Length); // 4
```

Single-dimensional arrays implement `IList<T>`, `ICollection<T>`, and `IEnumerable<T>`. Multi-dimensional arrays implement only the non-generic `IList`, `ICollection`, and `IEnumerable` (no generic variants).

______________________________________________________________________

## IEnumerable / ICollection / IList Interface Hierarchy

```text
IEnumerable<T>          — iteration only (foreach)
  └─ ICollection<T>     — + Count, Add, Remove, Contains, Clear
       └─ IList<T>       — + indexer, IndexOf, Insert, RemoveAt
```

**Use in method parameters:**

```csharp
// Maximum flexibility for callers — accepts any sequence
public void Print<T>(IEnumerable<T> items)
{
    foreach (var item in items) Console.WriteLine(item);
}

// Need to add/remove elements
public void Fill(ICollection<int> target, IEnumerable<int> source)
{
    foreach (var item in source)
        target.Add(item);
}

// Need indexed access
public int SumSlice(IList<int> items, int start, int length)
    => items.Skip(start).Take(length).Sum();
```

Prefer `IEnumerable<T>` in signatures unless you explicitly need `Count`, `Add`, or index access. Never expose `List<T>` directly in public API signatures — it forces concrete type coupling.

**Read-only equivalents**: `IReadOnlyList<T>`, `IReadOnlyCollection<T>`, `IReadOnlyDictionary<TKey, TValue>`.

______________________________________________________________________

## Covariance and Contravariance

Applies to **generic interfaces and delegates only** (not classes).

```csharp
// Covariance (out T) — IEnumerable<Derived> assignable to IEnumerable<Base>
List<Dog> dogs = [new Dog { Name = "Rex" }];
IEnumerable<Animal> animals = dogs;  // OK — IEnumerable<out T> is covariant

// Contravariance (in T) — Action<Base> assignable to Action<Derived>
Action<Animal> printAnimal = a => Console.WriteLine(a.Name);
Action<Dog> printDog = printAnimal;  // OK — Action<in T> is contravariant

// Invariant — List<T> is neither covariant nor contravariant
List<Animal> list = dogs; // COMPILE ERROR — List<T> is invariant
```

______________________________________________________________________

## Collection Selection Guide

| Need                          | Collection                           |
| ----------------------------- | ------------------------------------ |
| Ordered list, index access    | `List<T>`                            |
| Key-value lookup              | `Dictionary<TKey, TValue>`           |
| Unique values, set operations | `HashSet<T>`                         |
| FIFO processing               | `Queue<T>`                           |
| LIFO / undo stack             | `Stack<T>`                           |
| Fixed size                    | `T[]` array                          |
| Read-only sequence            | `IEnumerable<T>`                     |
| Thread-safe key-value         | `ConcurrentDictionary<TKey, TValue>` |

## Complexity Summary

| Operation    | `List<T>`   | `Dictionary` | `HashSet`   | `Queue`/`Stack` |
| ------------ | ----------- | ------------ | ----------- | --------------- |
| Add          | O(1) amort. | O(1) amort.  | O(1) amort. | O(1) amort.     |
| Lookup       | O(n)        | O(1) avg     | O(1) avg    | N/A             |
| Remove       | O(n)        | O(1) avg     | O(1) avg    | O(1)            |
| Index access | O(1)        | N/A          | N/A         | N/A             |

______________________________________________________________________

## `params` Collections (C# 13.0 / .NET 9)

`params` now works with any collection type — not just arrays:

```csharp
// Span overload — no heap allocation (preferred for hot paths)
static int Sum(params ReadOnlySpan<int> numbers)
{
    int total = 0;
    foreach (var n in numbers) total += n;
    return total;
}

// IEnumerable overload — accepts any sequence
static void PrintAll(params IEnumerable<string> items) { ... }

Sum(1, 2, 3, 4);              // works, no array created
PrintAll("a", "b", "c");      // works
PrintAll(["a", "b"]);         // collection expression also works
```

| `params` target   | Allocation           | Best for                  |
| ----------------- | -------------------- | ------------------------- |
| `T[]`             | Array always         | Backward compatibility    |
| `ReadOnlySpan<T>` | None (stackalloc)    | Performance-critical code |
| `IEnumerable<T>`  | Array (then wrapped) | Flexible public API       |
| `List<T>`         | List                 | When callee needs a list  |

______________________________________________________________________

## `allows ref struct` Anti-Constraint (C# 13.0 / .NET 9)

Normally, `Span<T>` cannot be used as a generic type argument because generic methods box their type parameters. The `allows ref struct` anti-constraint opts a generic parameter into accepting ref struct types:

```csharp
// Without allows ref struct: cannot pass Span<int>
static void Process<T>(T value) where T : struct { ... }

// With allows ref struct: Span<T> now accepted
static void ProcessSpan<T>(T value) where T : allows ref struct
{
    // can work with value as T; cannot box it
}

Span<int> span = stackalloc int[8];
ProcessSpan(span);  // now compiles
```

Also enables interfaces on ref structs (C# 13): a `ref struct` can implement `IDisposable` or other interfaces, but only through generics constrained with `allows ref struct` — never through a boxed interface variable.

______________________________________________________________________

## Generic Math / Static Abstract Interface Members (C# 11.0 / .NET 7)

Interfaces can declare `static abstract` or `static virtual` members, enabling generic math algorithms:

```csharp
// The BCL interface
public interface IAdditionOperators<TSelf, TOther, TResult>
    where TSelf : IAdditionOperators<TSelf, TOther, TResult>
{
    static abstract TResult operator +(TSelf left, TOther right);
}

// A generic sum method that works over any numeric type
static T Sum<T>(IEnumerable<T> source) where T : INumber<T>
{
    T result = T.Zero;
    foreach (var item in source) result += item;
    return result;
}

Console.WriteLine(Sum(new[] { 1, 2, 3 }));       // 6 (int)
Console.WriteLine(Sum(new[] { 1.5, 2.5, 3.0 })); // 7 (double)
```

Key `System.Numerics` generic math interfaces: `INumber<T>`, `INumberBase<T>`, `IAdditionOperators<TSelf,TOther,TResult>`, `IMultiplyOperators<TSelf,TOther,TResult>`, `IAdditiveIdentity<TSelf,TResult>`. Related interfaces introduced in .NET 7 but in the `System` namespace: `IParsable<T>`, `ISpanParsable<T>`. (`IComparable<T>` and `IFormattable` predate .NET 7 and are also in `System`.) All numeric BCL types (`int`, `double`, `decimal`, `float`, etc.) implement these.
