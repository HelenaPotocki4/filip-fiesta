# C# Nullable Reference Types Guide

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, Nullable Reference Types, null safety, flow analysis, [NotNullWhen], [MaybeNull], [MemberNotNull], nullable context, NRT, null-forgiving operator
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Nullable Reference Types (NRT) is a compile-time static-analysis feature introduced in C# 8.0 (.NET Core 3.0). It adds a two-tier annotation system to reference types — `string` vs `string?` — and activates a flow-analysis engine that tracks null state at every point in the code. Unlike `int?` (a runtime `Nullable<T>` struct), NRT has no runtime footprint; it is purely a compiler feature that surfaces warnings instead of `NullReferenceException` at runtime.

**Version history:**

- C# 8.0 (.NET Core 3.0) — NRT annotations, null-state analysis, null-forgiving operator `!`
- C# 8.0 — initial `System.Diagnostics.CodeAnalysis` attributes: `[NotNullWhen]`, `[MaybeNull]`, `[AllowNull]`, `[DisallowNull]`, `[NotNull]`, `[DoesNotReturn]`, `[DoesNotReturnIf]`
- C# 9.0 (.NET 5) — `[MemberNotNull]`, `[MemberNotNullWhen]` added
- .NET 6+ new projects — `<Nullable>enable</Nullable>` in project templates by default

______________________________________________________________________

## Nullable Context

### Project-Wide Setting

Enable or configure in `.csproj`:

```xml
<PropertyGroup>
  <!-- Options: enable | warnings | annotations | disable -->
  <Nullable>enable</Nullable>
</PropertyGroup>
```

| Value         | Annotations active           | Analysis active                 |
| ------------- | ---------------------------- | ------------------------------- |
| `enable`      | Yes                          | Yes (warnings emitted)          |
| `warnings`    | No (T and T? both oblivious) | Yes (warnings on existing code) |
| `annotations` | Yes                          | No (no warnings)                |
| `disable`     | No                           | No                              |

- **`enable`** — the standard choice for greenfield projects and projects that have fully migrated.
- **`warnings`** — useful during migration: analysis fires on existing code without requiring annotation of every parameter first.
- **`annotations`** — document intent (T vs T?) without yet enforcing analysis.
- **`disable`** — pre-C# 8 behaviour (all reference types are "oblivious").

### Per-File Directives

Override the project setting for a single file using preprocessor directives:

```csharp
#nullable enable      // activates both annotations and analysis in this file
#nullable disable     // turns off both for this file
#nullable restore     // reverts to the project-level setting
#nullable enable warnings   // analysis only, no annotation requirement
#nullable enable annotations  // annotations only, no warnings
```

These directives nest correctly and can appear mid-file to suppress warnings in a specific block:

```csharp
#nullable enable

public string ProcessInput(string input)
{
    // analysis active here
    return input.Trim();
}

#nullable disable
// Legacy code — not yet migrated; suppress NRT warnings
private string _legacyField;
#nullable restore
```

______________________________________________________________________

## Variable Annotations

### Reference Types: `T` vs `T?`

With nullable context enabled, every reference-type variable has one of three states in the annotation system:

| Annotation | Meaning           | Compiler assumption                                             |
| ---------- | ----------------- | --------------------------------------------------------------- |
| `string`   | Non-nullable      | Must never hold null; compiler warns on null assignment         |
| `string?`  | Nullable          | May hold null; compiler warns on dereference without null check |
| Oblivious  | No context active | No warnings either way (legacy behaviour)                       |

```csharp
string required = "hello";   // non-nullable — compiler warns if null assigned
string? optional = null;     // nullable — must check before use

optional = "world";          // OK — assigning non-null to nullable
required = null;             // CS8600 warning: Cannot assign null to non-nullable
```

### Value Types vs Reference Types

Value types (`int`, `bool`, `double`, `struct`) have always had `Nullable<T>` via `T?`:

```csharp
int  count  = 0;    // value type — cannot be null
int? count2 = null; // Nullable<int> — runtime struct, can be null

// NRT adds the same syntax to reference types but it is COMPILE-TIME ONLY:
string  name  = "Alice";  // non-nullable reference type annotation
string? name2 = null;     // nullable reference type annotation
```

The key distinction: `int?` is a `Nullable<int>` struct at runtime. `string?` is just `string` at runtime — the `?` annotation is erased after compilation.

### Oblivious State

Code compiled without a nullable context treats all reference types as "oblivious". Oblivious types generate no warnings regardless of how they flow into annotated code. This is important during migration — annotated code that calls unannotated assemblies will not see warnings from the unannotated side.

______________________________________________________________________

## Null-State Analysis

### How It Works

The compiler assigns one of two null states to each expression at each point in the code:

- **not-null** — the compiler can prove the value is non-null
- **maybe-null** — the value might be null

Any dereference of a `maybe-null` expression generates CS8602 (Dereference of a possibly null reference).

### Flow Patterns

The compiler updates null state across all standard control flow constructs:

**`if` null check:**

```csharp
string? name = GetName();

Console.WriteLine(name.Length); // CS8602 — maybe-null

if (name != null)
{
    Console.WriteLine(name.Length); // OK — not-null inside branch
}

// After the if block: state is back to maybe-null
```

**`??` null-coalescing:**

```csharp
string? input = GetInput();
string result = input ?? "default"; // result is not-null regardless
Console.WriteLine(result.Length);   // OK
```

**`?.` null-conditional:**

```csharp
string? name = GetName();
int? length = name?.Length; // returns int? — may be null if name is null
// name is still maybe-null after ?.
```

**`is null` / `is not null` pattern:**

```csharp
string? value = GetValue();

if (value is null)
{
    // value is known null here — dereference would be CS8602
    return;
}

Console.WriteLine(value.Length); // OK — flow reached here implies not-null
```

**Pattern matching:**

```csharp
object? obj = GetObject();

if (obj is string s)
{
    Console.WriteLine(s.Length); // OK — 's' is not-null, typed as string
}

switch (obj)
{
    case string s when s.Length > 0:
        Console.WriteLine(s); // OK
        break;
    case null:
        Console.WriteLine("null");
        break;
}
```

**`throw` as flow guard:**

```csharp
string? name = GetName();

if (name is null)
    throw new ArgumentNullException(nameof(name));

Console.WriteLine(name.Length); // OK — throw guarantees name is not-null here
```

**`ArgumentNullException.ThrowIfNull` (C# 11 / .NET 7+):**

```csharp
void Process(string? name)
{
    ArgumentNullException.ThrowIfNull(name); // annotated [NotNull] on the parameter
    Console.WriteLine(name.Length);          // OK — compiler knows name is not-null
}
```

**Assignment inside condition:**

```csharp
string? line;
while ((line = reader.ReadLine()) != null)
{
    Console.WriteLine(line.Length); // OK — loop condition guards not-null
}
```

______________________________________________________________________

## Null-Forgiving Operator `!`

### What It Does

The postfix `!` operator (null-forgiving or "dammit" operator) forces the compiler to treat an expression as not-null at that point. It has no runtime effect — no null check is inserted, no exception is thrown.

```csharp
string? maybeNull = GetValue();
string definitelyNotNull = maybeNull!; // compiler accepts; runtime may still throw
```

### When to Use

**After external validation that the compiler cannot trace:**

```csharp
// JSON deserialization — result is typed string? but the schema guarantees it
var config = JsonSerializer.Deserialize<Config>(json)!;

// Regex group known to exist from pattern structure
var match = Regex.Match(input, @"(\d+)");
if (match.Success)
{
    string digits = match.Groups[1].Value; // Value is string — already not-null
}
```

**In unit tests where null is intentionally passed to test null-handling:**

```csharp
[Fact]
public void Process_NullInput_ThrowsArgumentNullException()
{
    var sut = new MyService();
    Assert.Throws<ArgumentNullException>(() => sut.Process(null!));
    //                                                        ^ suppresses CS8625
}
```

**Constructor fields initialized by a helper called from the constructor (see `[MemberNotNull]` below):**

```csharp
public class Config
{
    public string ConnectionString { get; private set; } = null!;
    // initialized in Load() called from constructor
}
```

### When NOT to Use

**Do not use `!` to silence a real null risk.** Every `!` that suppresses a legitimate warning is a deferred `NullReferenceException`.

```csharp
// BAD — hides the fact that GetName() can return null
string name = GetName()!;
Console.WriteLine(name.Length); // NullReferenceException at runtime if GetName() returns null
```

**`string.IsNullOrEmpty` does not help the compiler without `[NotNullWhen]`:**

```csharp
string? s = GetValue();

if (!string.IsNullOrEmpty(s))
{
    // Without [NotNullWhen], compiler still sees s as maybe-null here
    Console.WriteLine(s.Length); // CS8602 in older SDKs; in .NET 6+ BCL this is annotated correctly
}
```

The BCL method `string.IsNullOrEmpty` IS annotated with `[NotNullWhen(false)]` in .NET 6+, so this example is safe with a modern SDK. The pattern matters when writing your own helper methods — see `[NotNullWhen]` below.

______________________________________________________________________

## Nullable Analysis Attributes

These attributes are in `System.Diagnostics.CodeAnalysis` and teach the compiler about method contracts that flow analysis alone cannot infer.

### `[NotNullWhen(bool returnValue)]`

The annotated `out` parameter or the method's target (`this`/input) is guaranteed not-null when the return value equals `returnValue`.

```csharp
using System.Diagnostics.CodeAnalysis;

// Custom validator — returns true only if s is non-null and non-empty
static bool TryGetName([NotNullWhen(true)] out string? name)
{
    name = ReadInput();
    return name != null;
}

if (TryGetName(out var result))
{
    Console.WriteLine(result.Length); // OK — NotNullWhen(true) guarantees result is not-null
}
```

**`[NotNullWhen(false)]` — the inverse pattern:**

```csharp
// Returns false only when s is null or empty → when returns false, s is null
static bool IsNullOrEmpty([NotNullWhen(false)] string? s)
    => string.IsNullOrEmpty(s);

string? value = GetValue();
if (!IsNullOrEmpty(value))
{
    Console.WriteLine(value.Length); // OK — when IsNullOrEmpty returns false, value is not-null
}
```

This is exactly how `string.IsNullOrEmpty` is annotated in the BCL.

### `[MaybeNull]`

The return value or out parameter may be null even though the type annotation says it is non-nullable. Used primarily for generic methods where the return type is `T` (non-nullable) but the actual value may be null when `T` is a reference type and nothing was found.

```csharp
[return: MaybeNull]
public T GetOrDefault<T>(string key)
{
    return _cache.TryGetValue(key, out var val) ? (T)val : default!;
}

// Caller:
string result = GetOrDefault<string>("key"); // compiler warns: result may be null
if (result != null)
    Console.WriteLine(result.Length);
```

### `[NotNull]`

The annotated `out` or `ref` parameter is guaranteed to be non-null after the method returns (even if the input type was nullable). Also applies to return values.

```csharp
// Always initializes the out parameter to a non-null value
static void EnsureList([NotNull] ref List<string>? list)
{
    list ??= new List<string>();
}

List<string>? items = null;
EnsureList(ref items);
items.Add("hello"); // OK — compiler knows items is not-null after EnsureList
```

### `[MemberNotNull(string memberName)]`

Guarantees that the named instance member is not-null after the method returns. Useful for initialization helpers called from constructors or lazy-init patterns.

```csharp
public class Connection
{
    private string _connectionString;
    private DbConnection _db;

    public Connection(string connectionString)
    {
        Initialize(connectionString); // compiler accepts because Initialize annotates members
    }

    [MemberNotNull(nameof(_connectionString), nameof(_db))]
    private void Initialize(string connectionString)
    {
        _connectionString = connectionString;
        _db = new DbConnection(connectionString);
    }

    public void Open()
    {
        _db.Open(); // OK — Initialize guarantees _db is not-null
    }
}
```

Without `[MemberNotNull]`, the compiler would warn that `_connectionString` and `_db` may be uninitialized at the end of the constructor.

### `[MemberNotNullWhen(bool returnValue, string memberName)]`

The named member is not-null when the method returns the specified value. Useful for `IsInitialized`-style properties or `TryEnsure` methods.

```csharp
public class LazyLoader
{
    private string? _data;

    [MemberNotNullWhen(true, nameof(_data))]
    public bool IsLoaded => _data != null;

    public void Process()
    {
        if (!IsLoaded)
            throw new InvalidOperationException("Not loaded");

        Console.WriteLine(_data.Length); // OK — MemberNotNullWhen tells compiler _data is not-null
    }
}
```

### `[AllowNull]` and `[DisallowNull]`

These control the **input** contract separately from the property or parameter's declared type.

`[AllowNull]` — a non-nullable parameter or property setter may accept null from callers (the implementation handles it internally):

```csharp
private string _name = "";

[AllowNull]
public string Name
{
    get => _name;
    set => _name = value ?? ""; // null → empty string internally
}

obj.Name = null; // no warning even though Name is declared string (not string?)
```

`[DisallowNull]` — a nullable parameter or return type must never receive null from callers even though the type says it can:

```csharp
// Property that can return null internally but must never be set to null
private string? _cache;

[DisallowNull]
public string? Cache
{
    get => _cache;
    set => _cache = value; // value must not be null (caller gets warning if they pass null)
}
```

### `[DoesNotReturn]`

The method never returns normally (always throws or exits the process). Tells the compiler to treat code following the call as unreachable.

```csharp
[DoesNotReturn]
static void Throw(string message)
    => throw new InvalidOperationException(message);

string? value = GetValue();
if (value is null)
    Throw("Value must not be null");

Console.WriteLine(value.Length); // OK — compiler knows Throw never returns
```

### `[DoesNotReturnIf(bool condition)]`

The method does not return when the annotated `bool` parameter equals `condition`. Used for assert-style methods.

```csharp
static void Assert([DoesNotReturnIf(false)] bool condition, string message)
{
    if (!condition)
        throw new InvalidOperationException(message);
}

string? name = GetName();
Assert(name != null, "name must not be null");
Console.WriteLine(name.Length); // OK — if Assert returned, condition was true → name != null
```

This is how `Debug.Assert` is annotated in the BCL.

______________________________________________________________________

## Known Pitfalls

### Default Struct Initialization

A struct's fields are zero/null-initialized by the runtime regardless of NRT annotations. The compiler cannot prevent this — it only warns at assignment sites, not at zero-init time.

```csharp
public struct Config
{
    public string Name { get; set; } // annotated non-nullable
}

// Struct can be zero-initialized; Name will be null at runtime
Config c = default; // no compiler warning
Console.WriteLine(c.Name.Length); // NullReferenceException at runtime
```

Mitigation: use a parameterized struct constructor, or initialize in `static readonly` fields.

### Uninitialized Arrays

Creating an array of a non-nullable reference type allocates the array with all elements set to null at runtime, even though the element type annotation says otherwise.

```csharp
string[] names = new string[10];
// All 10 elements are null at runtime despite the 'string' (not 'string?') type
Console.WriteLine(names[0].Length); // NullReferenceException at runtime

// The compiler will NOT warn on: names[0].Length — it trusts the annotation
```

Always initialize array elements immediately after creation, or use `string?[]` to make the intent explicit.

### Null-Forgiving Leaks

Using `!` suppresses the warning at the point of use but does not introduce a null check. If the underlying value is actually null, the `NullReferenceException` moves to a different callsite — often harder to diagnose.

```csharp
// BAD: "I know it won't be null" — but it can be
private string _field = null!;

public void Use()
{
    Console.WriteLine(_field.Length); // may throw NRE — the ! just delayed the failure
}
```

### Reflection and Serialization Bypass

Serialization libraries (System.Text.Json, Newtonsoft.Json), dependency injection containers, and reflection all set fields and properties without going through annotated constructors or setters. Required or non-nullable members may be null at runtime after deserialization.

```csharp
public class UserDto
{
    public string Name { get; set; } = ""; // non-nullable annotation
    public string Email { get; set; } = ""; // non-nullable annotation
}

// If the JSON is {"Name": "Alice"} — Email will be "" from the initializer
// But if no initializer: Email would be null despite the annotation
var user = JsonSerializer.Deserialize<UserDto>("""{"Name":"Alice"}""");
// user.Email is "" here — safe — but only because of the = "" initializer
```

Always provide field initializers or use nullable types with null checks for properties populated by serializers.

______________________________________________________________________

## Migration Strategy for Existing Codebases

### Step 1: Start with `warnings` Mode

Enable analysis without requiring annotations. This shows where null flows but does not force annotating every parameter first.

```xml
<Nullable>warnings</Nullable>
```

This lets you see the scope of the problem before committing to annotations.

### Step 2: Enable Per-File with `#nullable enable`

Work file-by-file: add `#nullable enable` at the top, fix the warnings in that file, then move on. Start with low-dependency utility files and work toward higher-level components.

```csharp
#nullable enable

// Now annotate and fix warnings only in this file
```

### Step 3: Address Warning Categories Systematically

Process warnings in order of lowest to highest impact:

1. **Parameters** — annotate method parameters `string?` vs `string`. Easiest because the scope is local.
1. **Return types** — change return types from `string` to `string?` where null can be returned.
1. **Properties** — annotate class properties; add `= ""` or `= null!` initializers as appropriate.
1. **Fields** — annotate private fields; use `= null!` for fields initialized in a helper method (add `[MemberNotNull]`).
1. **Generics** — handle `T` vs `T?` in generic methods; add constraints or `[MaybeNull]` where needed.

### Step 4: Switch to `enable` Mode

Once all files in a module are annotated and warning-free under `#nullable enable`, switch the project to `<Nullable>enable</Nullable>` and remove the per-file directives.

### Step 5: Add CI Enforcement

Treat nullable warnings as errors to prevent regression:

```xml
<PropertyGroup>
  <Nullable>enable</Nullable>
  <WarningsAsErrors>nullable</WarningsAsErrors>
</PropertyGroup>
```

______________________________________________________________________

## Practical Patterns

### Null Guard at Method Entry

```csharp
public void ProcessOrder(Order? order)
{
    ArgumentNullException.ThrowIfNull(order); // .NET 7+ — also updates null state
    // order is not-null from here
    Console.WriteLine(order.Id);
}
```

### Constructor Initialization

Non-nullable properties must be initialized before the constructor completes. The two standard approaches:

```csharp
// Option 1: field initializer
public class Service
{
    public string Name { get; } = "Default";
    public List<string> Items { get; } = new();
}

// Option 2: constructor parameter
public class Service
{
    public string Name { get; }
    public List<string> Items { get; }

    public Service(string name)
    {
        Name = name;
        Items = new List<string>();
    }
}
```

### Nullable Properties in Records

```csharp
public record UserProfile(
    string Username,           // required, non-nullable
    string? DisplayName,       // optional — may be null
    string Email               // required, non-nullable
)
{
    // Computed property — safe because Username is non-nullable
    public string Initial => Username[0].ToString();
}

var profile = new UserProfile("alice", null, "alice@example.com");
Console.WriteLine(profile.DisplayName?.ToUpper() ?? "(no display name)");
```

### Nullable in Generics

Generic type parameters without a constraint are treated as "oblivious" in nullable context. Use constraints and attributes to communicate contracts:

```csharp
// T is constrained to non-nullable (class constraint)
public T GetRequired<T>(string key) where T : class
{
    return _store.TryGetValue(key, out var val) ? (T)val : throw new KeyNotFoundException(key);
}

// T may be null when T is a reference type (no constraint, returns T?)
[return: MaybeNull]
public T GetOrDefault<T>(string key)
{
    return _store.TryGetValue(key, out var val) ? (T)val : default!;
}

// Explicit nullable constraint for T
public T? FindFirst<T>(IEnumerable<T> source, Func<T, bool> predicate) where T : class
{
    foreach (var item in source)
        if (predicate(item)) return item;
    return null;
}
```

### Lazy Initialization with `[MemberNotNull]`

```csharp
public class ReportGenerator
{
    private string? _title;
    private StringBuilder? _body;

    public ReportGenerator() { }

    [MemberNotNull(nameof(_title), nameof(_body))]
    private void EnsureInitialized()
    {
        _title ??= "Untitled Report";
        _body  ??= new StringBuilder();
    }

    public void AddLine(string text)
    {
        EnsureInitialized();
        _body.AppendLine(text); // OK — EnsureInitialized guarantees _body is not-null
    }
}
```

### Try-Pattern with `[NotNullWhen]`

```csharp
public class Cache<TValue> where TValue : class
{
    private readonly Dictionary<string, TValue> _store = new();

    public bool TryGet(string key, [NotNullWhen(true)] out TValue? value)
    {
        return _store.TryGetValue(key, out value);
    }
}

var cache = new Cache<string>();
if (cache.TryGet("key", out var result))
{
    Console.WriteLine(result.Length); // OK — NotNullWhen(true) ensures result is not-null
}
```

______________________________________________________________________

## Key Rules Summary

| Rule                                  | Detail                                                                                                 |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| NRT is compile-time only              | No runtime null checks — `string?` is `string` at runtime                                              |
| Arrays are not initialized            | `new string[10]` — all elements are null despite `string[]` type                                       |
| Struct `default` bypasses annotations | Fields in `default(T)` are null regardless of annotations                                              |
| `!` defers, not prevents, NRE         | Null-forgiving moves the exception — does not remove it                                                |
| `IsNullOrEmpty` alone is not enough   | Without `[NotNullWhen]`, the compiler cannot update null state from an arbitrary method's return value |
| Serialization bypasses constructors   | Always provide field initializers for properties populated by serializers                              |
| `[MemberNotNull]` for init helpers    | Needed when constructor delegates initialization to a private method                                   |
| `warnings` mode for migration         | Enables analysis without forcing annotations — good first migration step                               |
| `WarningsAsErrors` for enforcement    | Treat nullable warnings as errors in CI to prevent regression                                          |
