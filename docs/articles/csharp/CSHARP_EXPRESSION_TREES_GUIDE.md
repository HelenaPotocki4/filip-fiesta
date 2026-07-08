# C# Expression Trees Guide

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, Expression, expression trees, LINQ, IQueryable, ExpressionVisitor, System.Linq.Expressions, EF Core, dynamic queries
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Expression trees represent code as data at runtime. Instead of compiling a lambda to IL that executes immediately, assigning the lambda to `Expression<TDelegate>` produces a tree of nodes that can be inspected, traversed, modified, or translated into another language — SQL being the most common target. LINQ providers such as EF Core use this mechanism to convert `.Where(x => x.Age > 18)` into a SQL `WHERE age > 18` clause. Introduced in C# 3 / .NET 3.5 as part of LINQ.

______________________________________________________________________

## Lambda to Delegate vs Lambda to Expression Tree

The same lambda syntax produces two fundamentally different artefacts depending on the declared target type.

```csharp
// Compiled to IL — executes immediately like any method
Func<int, int> squared = x => x * x;
int result = squared(5);   // 25

// Stored as a tree of node objects — NOT compiled, NOT executable until .Compile()
Expression<Func<int, int>> exprSquared = x => x * x;
```

When the compiler sees `Expression<TDelegate>` as the target type, it generates code that **builds a tree** of `System.Linq.Expressions` objects rather than emitting IL for the body. The tree is a description of what the lambda does, not an executable implementation.

**Key consequences:**

- `Func<int, int>` — opaque; you cannot inspect what it does, only call it.
- `Expression<Func<int, int>>` — transparent; you can walk every node, rewrite the tree, or send it to a translator (e.g., a LINQ-to-SQL provider).
- Compiling `Expression<TDelegate>` back to a delegate (`lambda.Compile()`) is expensive — cache the result.

______________________________________________________________________

## The Tree Node Types

All node types live in `System.Linq.Expressions`. Every node derives from the abstract `Expression` class, which exposes a `NodeType` property (`ExpressionType` enum) and a `Type` property (the CLR type of the expression's value).

| Node type                                    | Represents                                   | Example                      |
| -------------------------------------------- | -------------------------------------------- | ---------------------------- |
| `LambdaExpression` / `Expression<TDelegate>` | The whole lambda — root of the tree          | `x => x + 1`                 |
| `BinaryExpression`                           | Two-operand operations                       | `a + b`, `a == b`, `a && b`  |
| `UnaryExpression`                            | One-operand operations                       | `-a`, `!a`, `(int)a`         |
| `ConstantExpression`                         | A literal value                              | `42`, `"hello"`, `null`      |
| `ParameterExpression`                        | A lambda parameter or local variable         | `x` in `x => x * x`          |
| `MemberExpression`                           | Property or field access                     | `x.Name`, `x.Age`            |
| `MethodCallExpression`                       | A method invocation                          | `s.ToUpper()`, `Math.Abs(n)` |
| `NewExpression`                              | Constructor call                             | `new Point(1, 2)`            |
| `ConditionalExpression`                      | Ternary conditional                          | `condition ? a : b`          |
| `BlockExpression`                            | Sequence of expressions (runtime-built only) | `{ var x = 1; x + 1; }`      |

Calling `ToString()` on any expression returns a readable textual form:

```csharp
Expression<Func<int, int>> e = x => x * x + 1;
Console.WriteLine(e);   // x => ((x * x) + 1)
```

______________________________________________________________________

## Inspecting an Expression Tree

Because every node is a plain object, you can cast and inspect it directly.

```csharp
Expression<Func<string, bool>> expr = s => s.Length > 5;

// expr.Body is a BinaryExpression with NodeType == GreaterThan
var body  = (BinaryExpression)expr.Body;
var left  = (MemberExpression)body.Left;      // s.Length
var right = (ConstantExpression)body.Right;   // 5

Console.WriteLine(body.NodeType);       // GreaterThan
Console.WriteLine(left.Member.Name);    // Length
Console.WriteLine(right.Value);         // 5
```

**Parameters** are accessed via `lambda.Parameters`:

```csharp
ParameterExpression param = expr.Parameters[0];
Console.WriteLine(param.Name);  // s
Console.WriteLine(param.Type);  // System.String
```

______________________________________________________________________

## Building Expression Trees Manually

The static `Expression` class exposes factory methods for every node type. You compose nodes bottom-up, then wrap in a `Lambda`.

### Simple example — `x => x * x`

```csharp
var param  = Expression.Parameter(typeof(int), "x");
var body   = Expression.Multiply(param, param);
var lambda = Expression.Lambda<Func<int, int>>(body, param);

var compiled = lambda.Compile();
Console.WriteLine(compiled(5));  // 25
```

### Complex example — `x => x.Age > 18 && x.Name.StartsWith("A")`

```csharp
// Parameter: Person x
var x       = Expression.Parameter(typeof(Person), "x");

// x.Age > 18
var ageProp = Expression.Property(x, nameof(Person.Age));
var ageTest = Expression.GreaterThan(ageProp, Expression.Constant(18));

// x.Name.StartsWith("A")
var nameProp     = Expression.Property(x, nameof(Person.Name));
var startsMethod = typeof(string).GetMethod(nameof(string.StartsWith),
                       new[] { typeof(string) })!;
var nameTest     = Expression.Call(nameProp, startsMethod,
                       Expression.Constant("A"));

// age > 18 && name.StartsWith("A")
var combined = Expression.AndAlso(ageTest, nameTest);
var lambda   = Expression.Lambda<Func<Person, bool>>(combined, x);

var compiled = lambda.Compile();
Console.WriteLine(compiled(new Person { Age = 25, Name = "Alice" }));  // True
Console.WriteLine(compiled(new Person { Age = 25, Name = "Bob" }));    // False
```

**Useful factory methods:**

| Factory method                                         | Produces                           |
| ------------------------------------------------------ | ---------------------------------- |
| `Expression.Parameter(type, name)`                     | `ParameterExpression`              |
| `Expression.Constant(value)`                           | `ConstantExpression`               |
| `Expression.Property(instance, name)`                  | `MemberExpression`                 |
| `Expression.Field(instance, name)`                     | `MemberExpression`                 |
| `Expression.Call(instance, method, args)`              | `MethodCallExpression`             |
| `Expression.Add / Subtract / Multiply / Divide`        | `BinaryExpression`                 |
| `Expression.AndAlso / OrElse`                          | `BinaryExpression` (short-circuit) |
| `Expression.Equal / NotEqual / GreaterThan / LessThan` | `BinaryExpression`                 |
| `Expression.Not / Negate / Convert`                    | `UnaryExpression`                  |
| `Expression.Condition(test, ifTrue, ifFalse)`          | `ConditionalExpression`            |
| `Expression.Lambda<TDelegate>(body, params)`           | `Expression<TDelegate>`            |

______________________________________________________________________

## Compiling and Executing

`Compile()` turns an expression tree back into a delegate by emitting IL at runtime via `System.Reflection.Emit`.

```csharp
Expression<Func<int, int>> expr = x => x * 2 + 1;
Func<int, int> fn = expr.Compile();
Console.WriteLine(fn(10));  // 21
```

**Compilation is expensive** — treat it like `new Thread(...)`. Cache compiled delegates, not expression trees.

```csharp
// Pattern: compile once, reuse many times
public static class CompiledPredicates<T>
{
    private static readonly Dictionary<string, Func<T, bool>> _cache = new();

    public static Func<T, bool> GetOrAdd(
        string key,
        Expression<Func<T, bool>> expr)
    {
        if (!_cache.TryGetValue(key, out var fn))
        {
            fn = expr.Compile();
            _cache[key] = fn;
        }
        return fn;
    }
}
```

For thread-safe caching prefer `ConcurrentDictionary<TKey, TValue>` or a lazy-initialised static field.

______________________________________________________________________

## ExpressionVisitor

`ExpressionVisitor` implements the visitor pattern for expression trees. Override `VisitXxx` methods for the node types you care about; call `base.VisitXxx` to recurse into unchanged subtrees. The visitor produces a new tree (trees are immutable).

```csharp
public class ParameterReplacer : ExpressionVisitor
{
    private readonly ParameterExpression _from;
    private readonly ParameterExpression _to;

    public ParameterReplacer(ParameterExpression from, ParameterExpression to)
    {
        _from = from;
        _to   = to;
    }

    protected override Expression VisitParameter(ParameterExpression node)
        => node == _from ? _to : base.VisitParameter(node);
}
```

Usage:

```csharp
Expression<Func<int, bool>> original = x => x > 10;

var newParam   = Expression.Parameter(typeof(int), "value");
var rewritten  = new ParameterReplacer(original.Parameters[0], newParam)
                     .Visit(original.Body);
var newLambda  = Expression.Lambda<Func<int, bool>>(rewritten, newParam);

Console.WriteLine(newLambda);  // value => (value > 10)
```

**Common uses:**

- Replacing a parameter so two trees can be merged.
- Rewriting member access (`x.FullName` → `x.FirstName + " " + x.LastName`).
- Extracting sub-trees for analysis.
- LINQ provider internals — translating .NET expressions into SQL AST nodes.

______________________________________________________________________

## Combining Expression Predicates

A common need when building dynamic queries: merge two `Expression<Func<T, bool>>` predicates with `&&` or `||`. You cannot write `leftExpr && rightExpr` directly because `&&` on expression objects is not overloaded. The parameter identity problem is the subtlety — both trees must reference the **same** `ParameterExpression` instance, otherwise `AndAlso` node will hold two separate parameters and the compiled lambda will be invalid.

```csharp
public static class PredicateBuilder
{
    /// <summary>Combines two predicates with a logical AND.</summary>
    public static Expression<Func<T, bool>> And<T>(
        Expression<Func<T, bool>> left,
        Expression<Func<T, bool>> right)
    {
        var param     = left.Parameters[0];
        var rightBody = new ParameterReplacer(right.Parameters[0], param)
                            .Visit(right.Body);
        return Expression.Lambda<Func<T, bool>>(
            Expression.AndAlso(left.Body, rightBody), param);
    }

    /// <summary>Combines two predicates with a logical OR.</summary>
    public static Expression<Func<T, bool>> Or<T>(
        Expression<Func<T, bool>> left,
        Expression<Func<T, bool>> right)
    {
        var param     = left.Parameters[0];
        var rightBody = new ParameterReplacer(right.Parameters[0], param)
                            .Visit(right.Body);
        return Expression.Lambda<Func<T, bool>>(
            Expression.OrElse(left.Body, rightBody), param);
    }
}
```

Example:

```csharp
Expression<Func<Person, bool>> isAdult = p => p.Age >= 18;
Expression<Func<Person, bool>> isLocal  = p => p.City == "Zagreb";

Expression<Func<Person, bool>> combined =
    PredicateBuilder.And(isAdult, isLocal);

// combined: p => ((p.Age >= 18) AndAlso (p.City == "Zagreb"))
```

The `ParameterReplacer` from the previous section is the helper that fixes the parameter identity mismatch.

______________________________________________________________________

## EF Core and IQueryable

### Why EF Core needs expression trees

When you call `dbSet.Where(x => x.Age > 18)` on `IQueryable<T>`, EF Core receives an `Expression<Func<T, bool>>`, not a compiled delegate. EF Core's LINQ provider walks the tree with its own `ExpressionVisitor` subclass and translates it into a SQL `WHERE` clause.

```csharp
// Produces SQL: SELECT * FROM People WHERE Age > 18
List<Person> adults = await dbContext.People
    .Where(p => p.Age > 18)
    .ToListAsync();
```

### IQueryable\<T> vs IEnumerable\<T>

|                      | `IEnumerable<T>`      | `IQueryable<T>`             |
| -------------------- | --------------------- | --------------------------- |
| Where predicate type | `Func<T, bool>`       | `Expression<Func<T, bool>>` |
| Filtering runs       | In memory (C#)        | On the database (SQL)       |
| EF Core              | All rows loaded first | Only matching rows fetched  |

**Never pass `Func<T, bool>` to EF Core where `Expression<Func<T, bool>>` is expected** — the overload that accepts `Func<T, bool>` calls `AsEnumerable()` internally, fetching every row and filtering in memory.

```csharp
Func<Product, bool> predicate = p => p.Price > 100;

// WRONG — loads all Products into memory, then filters
var expensive = dbContext.Products.Where(predicate).ToList();

// RIGHT — translated to SQL WHERE Price > 100
Expression<Func<Product, bool>> exprPredicate = p => p.Price > 100;
var expensive = dbContext.Products.Where(exprPredicate).ToList();
```

### How EF Core processes the tree

1. You chain LINQ operators on `IQueryable<T>` — each call wraps the previous tree in a new `MethodCallExpression` node.
1. When you call `ToList()` / `ToListAsync()` (or iterate), EF Core's `IQueryProvider.Execute` fires.
1. The query compiler calls its internal `ExpressionVisitor` hierarchy, walking the full tree.
1. The visitor emits parameterised SQL (or the target DB dialect) and binds constants as query parameters.
1. The SQL is sent to the database; results are materialised back to CLR objects.

______________________________________________________________________

## Dynamic Query Building

Expression trees enable type-safe, composable query construction at runtime — without string concatenation and without loading all rows.

```csharp
public IQueryable<Product> BuildProductQuery(
    ApplicationDbContext db,
    string?  nameFilter,
    decimal? minPrice,
    decimal? maxPrice,
    string?  category)
{
    IQueryable<Product> query = db.Products;

    if (!string.IsNullOrWhiteSpace(nameFilter))
        query = query.Where(p => p.Name.Contains(nameFilter));

    if (minPrice.HasValue)
        query = query.Where(p => p.Price >= minPrice.Value);

    if (maxPrice.HasValue)
        query = query.Where(p => p.Price <= maxPrice.Value);

    if (!string.IsNullOrWhiteSpace(category))
        query = query.Where(p => p.Category == category);

    return query;
}
```

Each `.Where()` call appends a `MethodCallExpression` node to the tree. EF Core reads the fully assembled tree at `ToList()` time and produces a single SQL statement with all conditions. No intermediate result sets are created.

For more advanced cases — building `ORDER BY` or `SELECT` clauses from runtime data — use `Expression.Lambda` with `Expression.Property` to resolve member names by string at runtime:

```csharp
public static IQueryable<T> OrderByProperty<T>(
    IQueryable<T> source,
    string propertyName,
    bool descending = false)
{
    var param    = Expression.Parameter(typeof(T), "x");
    var property = Expression.Property(param, propertyName);
    var lambda   = Expression.Lambda(property, param);

    string methodName = descending ? "OrderByDescending" : "OrderBy";
    var method = typeof(Queryable).GetMethods()
        .First(m => m.Name == methodName && m.GetParameters().Length == 2)
        .MakeGenericMethod(typeof(T), property.Type);

    return (IQueryable<T>)method.Invoke(null, new object[] { source, lambda })!;
}
```

______________________________________________________________________

## Limitations

Expression trees are intentionally a stable substrate for query translation. They do not track new C# language features.

**Not supported in expression trees:**

- **`async` lambdas** — `async x => await ...` cannot be assigned to `Expression<TDelegate>`.
- **Statement lambdas** — `x => { var y = x + 1; return y; }` requires a `BlockExpression`, which the compiler will not generate from a statement lambda assigned to `Expression<T>`. You must build `BlockExpression` manually at runtime.
- **Pattern matching** — `is`, `switch` expressions with patterns.
- **Tuple deconstruction** — `var (a, b) = ...`.
- **Dynamic** — expressions involving `dynamic` typed values.
- **Most newer C# constructs** — null-coalescing assignment (`??=`), range operators (`[^1]`, `..`), `with` expressions, etc.
- **Mutations** — expression trees are immutable. To "modify" a tree, run it through an `ExpressionVisitor` that returns new nodes; the original tree is unchanged.

**Practical consequence:** EF Core's LINQ translation surface is narrower than in-memory LINQ. If you write a lambda that uses an unsupported C# construct in a LINQ query targeting `IQueryable<T>`, you will get a runtime `InvalidOperationException` at query execution time, not a compile-time error. Prefer simple property-access and method-call patterns in translated queries.

```csharp
// Fine — translates to SQL
var q1 = dbContext.Orders.Where(o => o.Total > 100 && o.Status == "Active");

// FAILS at runtime — EF Core cannot translate a local function call
static bool IsExpensive(Order o) => o.Total > 500;
var q2 = dbContext.Orders.Where(o => IsExpensive(o)); // NotSupportedException
```

Use `AsEnumerable()` or `ToList()` first if you need in-memory filtering with arbitrary C# logic, accepting the cost of fetching the rows first.

______________________________________________________________________

## Quick Reference

```text
Expression tree shape for: x => x.Age > 18 && x.Name.StartsWith("A")

LambdaExpression
└─ Parameters: [ParameterExpression x : Person]
└─ Body: BinaryExpression (AndAlso)
   ├─ Left: BinaryExpression (GreaterThan)
   │  ├─ Left:  MemberExpression (Age on x)
   │  └─ Right: ConstantExpression (18)
   └─ Right: MethodCallExpression (StartsWith on x.Name)
      ├─ Object: MemberExpression (Name on x)
      └─ Arguments[0]: ConstantExpression ("A")
```

**Summary of common tasks:**

| Task                | API                                                                  |
| ------------------- | -------------------------------------------------------------------- |
| Inspect tree nodes  | Cast `expr.Body` to concrete types, read properties                  |
| Print a tree        | `expression.ToString()`                                              |
| Build a tree        | `Expression.Parameter / Constant / Property / Call / Lambda / ...`   |
| Execute a tree      | `expr.Compile()` → call the resulting delegate                       |
| Traverse or rewrite | Subclass `ExpressionVisitor`, override `VisitXxx`                    |
| Combine predicates  | `PredicateBuilder.And / Or` via `ParameterReplacer`                  |
| Dynamic EF query    | Chain `.Where(expr)` on `IQueryable<T>`; EF translates at `ToList()` |
