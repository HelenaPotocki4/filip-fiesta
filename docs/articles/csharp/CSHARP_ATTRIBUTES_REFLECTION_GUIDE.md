# C# Attributes and Reflection Guide

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, Attributes, Reflection, custom attributes, AttributeUsage, Type, Assembly, MethodInfo, caller info, [Obsolete], [Conditional]
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Attributes are declarative metadata attached to types, members, parameters, or assemblies. They are embedded in IL and read at runtime (or build time) via reflection or source generators. This article covers attribute syntax, custom attribute creation, the `AttributeUsage` contract, important compiler-recognized attributes, caller information attributes, and the reflection APIs for inspecting and invoking members at runtime.

______________________________________________________________________

## What Attributes Are

An attribute is an instance of a class derived from `System.Attribute` stored as metadata in the IL alongside the element it decorates. The C# compiler reads the attribute at compile time; the data is baked into the assembly. Consumers use `System.Reflection` (or Roslyn analyzers) to read that data at runtime (or analysis time).

**Elements that can be decorated:**

- Assemblies and modules (`[assembly:]`, `[module:]`)
- Classes, structs, records, enums, interfaces, delegates
- Constructors, methods, properties, fields, events
- Method return values (`[return:]`)
- Parameters and type parameters

______________________________________________________________________

## Attribute Syntax

### Basic forms

```csharp
[Serializable]                          // no arguments
[Obsolete("Use NewMethod instead")]     // positional argument
[Obsolete("message", error: false)]     // named argument
```

The `Attribute` suffix on the class name is optional. The compiler tries both spellings.

```csharp
// Both refer to ObsoleteAttribute
[Obsolete("..")]
[ObsoleteAttribute("..")]
```

### Multiple attributes on the same target

```csharp
[Serializable]
[Obsolete("Legacy type")]
public class LegacyData { }

// Or combined in one set of brackets (comma-separated)
[Serializable, Obsolete("Legacy type")]
public class LegacyData { }
```

### Positional vs named parameters

```csharp
// Positional: mapped by constructor parameter order
[Author("Alice")]

// Named: mapped by public property or field name on the attribute class
[Author("Alice", Year = 2024)]
```

Positional parameters are constructor parameters. Named parameters map to public writable properties (or fields) on the attribute class and can appear in any order.

### Attribute target specifiers

When an attribute could apply to multiple targets, use an explicit specifier:

```csharp
[assembly: CLSCompliant(true)]
[module:  CLSCompliant(true)]
[return:  MarshalAs(UnmanagedType.Bool)]  // on a method return value
[param:   NotNull]                        // on a parameter (rarely needed — implied)
[field:   NonSerialized]                  // on a compiler-generated backing field
[property:JsonIgnore]                     // explicit target for property
[method:  MethodImpl(MethodImplOptions.AggressiveInlining)]
[event:   DebuggerBrowsable(DebuggerBrowsableState.Never)]
[type:    Serializable]
```

Specifiers appear inside the square brackets before the attribute name.

______________________________________________________________________

## Custom Attributes

### Defining a custom attribute

```csharp
[AttributeUsage(AttributeTargets.Class | AttributeTargets.Method,
                AllowMultiple = false,
                Inherited = true)]
public sealed class AuthorAttribute : Attribute
{
    // Positional parameter → constructor parameter
    public string Name { get; }

    // Named parameter → public writable property
    public int Year { get; set; }

    public AuthorAttribute(string name) => Name = name;
}
```

### Applying it

```csharp
[Author("Alice", Year = 2024)]
public class MyService
{
    [Author("Bob")]
    public void Process() { }
}
```

### Conventions for custom attributes

- Seal the attribute class unless you intend inheritance.
- Name the class with the `Attribute` suffix.
- Store positional (required) data in read-only properties set by the constructor.
- Store optional data in writable properties (named parameters at the call site).
- Keep attributes lightweight — they are instantiated on every reflective read; avoid expensive logic in constructors.

______________________________________________________________________

## AttributeUsage

`[AttributeUsage]` is itself an attribute that controls where and how often a custom attribute may be applied.

```csharp
[AttributeUsage(
    validOn:      AttributeTargets.Class | AttributeTargets.Method,
    AllowMultiple: false,
    Inherited:     true)]
public sealed class AuthorAttribute : Attribute { ... }
```

### `AttributeTargets` values

| Value              | Applies to                          |
| ------------------ | ----------------------------------- |
| `Assembly`         | Assembly as a whole (`[assembly:]`) |
| `Module`           | Module (`[module:]`)                |
| `Class`            | Class declarations                  |
| `Struct`           | Struct declarations                 |
| `Enum`             | Enum declarations                   |
| `Constructor`      | Constructor methods                 |
| `Method`           | Methods                             |
| `Property`         | Properties                          |
| `Field`            | Fields                              |
| `Event`            | Events                              |
| `Interface`        | Interface declarations              |
| `Parameter`        | Method parameters                   |
| `Delegate`         | Delegate type declarations          |
| `ReturnValue`      | Method return values                |
| `GenericParameter` | Type parameters                     |
| `All`              | All of the above                    |

Values can be combined with `|`.

### `AllowMultiple`

When `false` (default), applying the same attribute type twice on the same element is a compile error. Set to `true` to allow multiple instances.

```csharp
[AttributeUsage(AttributeTargets.Method, AllowMultiple = true)]
public sealed class CategoryAttribute : Attribute
{
    public string Name { get; }
    public CategoryAttribute(string name) => Name = name;
}

[Category("Auth")]
[Category("Admin")]
public void DeleteUser(int id) { }
```

### `Inherited`

When `true` (default), a subclass or overriding method inherits the attribute from its base. When `false`, subclasses do not inherit it.

```csharp
[AttributeUsage(AttributeTargets.Class, Inherited = false)]
public sealed class InternalOnlyAttribute : Attribute { }

[InternalOnly]
public class Base { }

public class Derived : Base { }
// Derived does NOT carry [InternalOnly] — Inherited = false
```

Note: `Inherited = true` is the default. For `AttributeTargets.Class`, this means that when you call `GetCustomAttributes(inherit: true)` on a subclass's `Type`, the base class attribute is included. For interface attributes, the CLR does **not** propagate attributes from an interface to its implementing class regardless of `Inherited`.

______________________________________________________________________

## Compiler-Recognized Attributes

### `[Obsolete]`

Marks a member as deprecated. The compiler emits a warning (or error) at every call site.

```csharp
// Warning at call sites
[Obsolete("Use Process2 instead.")]
public void Process() { }

// Error at call sites — blocks compilation
[Obsolete("Removed. Use NewService.", error: true)]
public void LegacyMethod() { }
```

### `[Conditional]`

A method decorated with `[Conditional("SYMBOL")]` is only called if the named preprocessor symbol is defined at the **call site's** compilation. The method body is always compiled, but call sites in assemblies that lack the symbol are elided by the compiler.

```csharp
using System.Diagnostics;

public class Logger
{
    [Conditional("DEBUG")]
    public static void Log(string message) =>
        Console.WriteLine($"[DEBUG] {message}");
}

// Call site — compiled only when DEBUG is defined
Logger.Log("Starting operation");
```

Restrictions: the method must return `void`, and it cannot be an override.

### `[DllImport]`

Declares a P/Invoke binding to a native library function. See the interop article for full coverage.

```csharp
using System.Runtime.InteropServices;

[DllImport("user32.dll", SetLastError = true)]
private static extern bool SetForegroundWindow(IntPtr hWnd);
```

### `[Serializable]` / `[NonSerialized]`

Legacy `BinaryFormatter` markers. `[Serializable]` opts a class into binary serialization; `[NonSerialized]` on a field excludes it. Avoid `BinaryFormatter` in new code — it is disabled by default in .NET 5+ due to security issues.

### `[Flags]`

Signals that an enum's values represent bit flags that may be combined with `|`.

```csharp
[Flags]
public enum FilePermissions
{
    None    = 0,
    Read    = 1,
    Write   = 2,
    Execute = 4,
    All     = Read | Write | Execute
}

var perms = FilePermissions.Read | FilePermissions.Write;
Console.WriteLine(perms);           // "Read, Write" (ToString uses [Flags])
Console.WriteLine(perms.HasFlag(FilePermissions.Read)); // True
```

### `[DebuggerDisplay]` / `[DebuggerStepThrough]`

```csharp
// Controls how the object appears in the debugger watch window
[DebuggerDisplay("Name={Name}, Count={items.Count}")]
public class Basket
{
    public string Name { get; init; } = "";
    private List<string> items = [];
}

// Debugger steps over this method rather than into it
[DebuggerStepThrough]
private void SetupInternals() { /* boilerplate */ }
```

### `[Experimental]` (C# 12 / .NET 8)

Marks an API as experimental. Callers must suppress the diagnostic explicitly, similar to `[Obsolete(error: true)]` but with a dedicated ID.

```csharp
using System.Diagnostics.CodeAnalysis;

[Experimental("MYLIB001")]
public class AlphaFeature { }

// Caller must suppress or they get warning MYLIB001
#pragma warning disable MYLIB001
var x = new AlphaFeature();
#pragma warning restore MYLIB001
```

### `[OverloadResolutionPriority]` (C# 13 / .NET 9)

Allows library authors to bias the compiler's overload resolution without breaking binary compatibility. Higher integer values are preferred.

```csharp
public class Formatter
{
    public void Format(ReadOnlySpan<char> text)
    {
        // efficient span-based path
    }

    [OverloadResolutionPriority(-1)]
    public void Format(string text) => Format(text.AsSpan());
}

// Compiler prefers the span overload automatically
var f = new Formatter();
f.Format("hello");  // calls Format(ReadOnlySpan<char>)
```

______________________________________________________________________

## Caller Information Attributes (`System.Runtime.CompilerServices`)

These attributes go on optional parameters. The compiler fills in the argument at the call site — no reflection is involved at runtime.

### `[CallerMemberName]`

```csharp
using System.Runtime.CompilerServices;

void Log(string message,
         [CallerMemberName] string memberName = "")
{
    Console.WriteLine($"[{memberName}] {message}");
}

// Called from method 'ProcessOrder':
Log("Starting");   // prints: [ProcessOrder] Starting
```

### `[CallerFilePath]`

```csharp
void Log(string msg, [CallerFilePath] string file = "")
    => Console.WriteLine($"{Path.GetFileName(file)}: {msg}");
```

### `[CallerLineNumber]`

```csharp
void Log(string msg, [CallerLineNumber] int line = 0)
    => Console.WriteLine($"Line {line}: {msg}");
```

### `[CallerArgumentExpression]` (C# 10 / .NET 6)

Captures the text of the argument expression passed to another parameter.

```csharp
using System.Runtime.CompilerServices;

static void Assert(bool condition,
                   [CallerArgumentExpression("condition")] string? expr = null,
                   [CallerMemberName] string? member = null,
                   [CallerLineNumber] int line = 0)
{
    if (!condition)
        throw new InvalidOperationException(
            $"Assertion failed: '{expr}' in {member} at line {line}");
}

int x = 5;
Assert(x > 10);
// throws: Assertion failed: 'x > 10' in MyMethod at line 42
```

`ArgumentNullException.ThrowIfNull` in .NET 6+ uses this internally to produce `"Value cannot be null. (Parameter 'myVar')"` without requiring `nameof`.

### Combining all four for a logger

```csharp
public static class Log
{
    public static void Info(
        string message,
        [CallerMemberName]         string member = "",
        [CallerFilePath]           string file   = "",
        [CallerLineNumber]         int    line   = 0)
    {
        Console.WriteLine(
            $"INFO [{Path.GetFileName(file)}:{line} {member}] {message}");
    }
}

// Usage — no arguments needed beyond the message
Log.Info("Order saved");
// INFO [OrderService.cs:87 SaveOrder] Order saved
```

______________________________________________________________________

## Reflection — Reading Types at Runtime

### Getting a `Type` object

```csharp
// From a known type at compile time
Type t1 = typeof(MyService);

// From an instance at runtime
object obj = new MyService();
Type t2 = obj.GetType();

// From a full name at runtime
Type? t3 = Type.GetType("MyNamespace.MyService, MyAssembly");
```

`typeof(T)` is resolved at compile time and is slightly faster. `GetType()` returns the runtime type — useful for polymorphic code where the actual type is unknown.

### Inspecting members

```csharp
using System.Reflection;

Type type = typeof(MyService);

// Methods
MethodInfo[] methods = type.GetMethods();               // public instance only (default)
MethodInfo? processMethod = type.GetMethod("Process");

// Properties
PropertyInfo[] props = type.GetProperties();
PropertyInfo? nameProp = type.GetProperty("Name");

// Fields (often private)
FieldInfo[] fields = type.GetFields(
    BindingFlags.Instance | BindingFlags.NonPublic);

// Constructors
ConstructorInfo[] ctors = type.GetConstructors();
```

### `BindingFlags`

Control what members are returned:

| Flag               | Effect                                                    |
| ------------------ | --------------------------------------------------------- |
| `Public`           | Include public members                                    |
| `NonPublic`        | Include non-public (private, protected, internal) members |
| `Instance`         | Include instance members                                  |
| `Static`           | Include static members                                    |
| `DeclaredOnly`     | Only members declared on this type, not inherited         |
| `FlattenHierarchy` | Include inherited `static` members                        |

Without flags, `GetMethods()` returns public instance methods and public inherited methods.

```csharp
// Get all instance members declared on this type — public and private
MethodInfo[] all = type.GetMethods(
    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly);
```

### Reading custom attributes via reflection

```csharp
Type type = typeof(MyService);

// All attributes of a given type, searching base types too
IEnumerable<AuthorAttribute> authors =
    type.GetCustomAttributes<AuthorAttribute>(inherit: true);

foreach (var attr in authors)
    Console.WriteLine($"Author: {attr.Name}, Year: {attr.Year}");

// Single attribute (throws if more than one, returns null if none)
AuthorAttribute? single =
    type.GetCustomAttribute<AuthorAttribute>(inherit: true);

// Quick existence check
bool isDeclared = type.IsDefined(typeof(AuthorAttribute), inherit: false);

// On a method
MethodInfo? m = type.GetMethod("Process");
ObsoleteAttribute? obs = m?.GetCustomAttribute<ObsoleteAttribute>();
```

`GetCustomAttributes` and `GetCustomAttribute` are extension methods from `System.Reflection.CustomAttributeExtensions` — available since .NET 4.5 and on all modern targets.

______________________________________________________________________

## Reflection — Invoking at Runtime

### Creating instances

```csharp
// Parameterless constructor
object instance = Activator.CreateInstance(typeof(MyService))!;

// Constructor with parameters
object instance2 = Activator.CreateInstance(
    typeof(MyService),
    "argument1", 42)!;

// Generic version
MyService? svc = Activator.CreateInstance<MyService>();
```

### Invoking methods

```csharp
Type type = typeof(Calculator);
object calc = Activator.CreateInstance(type)!;

MethodInfo? add = type.GetMethod("Add");

// Invoke: first arg is the instance (null for static), second is parameter array
object? result = add?.Invoke(calc, new object[] { 3, 4 });
Console.WriteLine(result);  // 7

// Static method
MethodInfo? parse = typeof(int).GetMethod("Parse", new[] { typeof(string) });
int parsed = (int)parse!.Invoke(null, new object[] { "42" })!;
```

`MethodInfo.Invoke` boxes value types and returns `object?`. Cast the result to the expected type.

### Accessing properties via reflection

```csharp
Type type = typeof(Person);
object person = Activator.CreateInstance(type)!;

PropertyInfo? nameProp = type.GetProperty("Name");

// Set
nameProp?.SetValue(person, "Alice");

// Get
string? name = (string?)nameProp?.GetValue(person);
Console.WriteLine(name);  // Alice

// Private property — requires BindingFlags
PropertyInfo? secret = type.GetProperty("Secret",
    BindingFlags.Instance | BindingFlags.NonPublic);
secret?.SetValue(person, "hidden");
```

### Generic methods

Reflection on generic methods requires constructing the closed type:

```csharp
MethodInfo openMethod = typeof(Enumerable).GetMethod("Empty")!;
MethodInfo closedMethod = openMethod.MakeGenericMethod(typeof(int));
IEnumerable<int> empty = (IEnumerable<int>)closedMethod.Invoke(null, null)!;
```

### Simple plugin loader pattern

```csharp
// Load all types that implement IPlugin from an assembly
Assembly asm = Assembly.LoadFrom("Plugins/MyPlugin.dll");

IEnumerable<IPlugin> plugins = asm
    .GetExportedTypes()
    .Where(t => typeof(IPlugin).IsAssignableFrom(t) && !t.IsAbstract)
    .Select(t => (IPlugin)Activator.CreateInstance(t)!);

foreach (var plugin in plugins)
    plugin.Execute();
```

______________________________________________________________________

## Assembly Reflection

### Getting assemblies

```csharp
// The assembly that contains the currently executing code
Assembly executing = Assembly.GetExecutingAssembly();

// The assembly that started the process (entry point)
Assembly? entry = Assembly.GetEntryAssembly();

// The assembly containing a specific type
Assembly containingAsm = typeof(MyService).Assembly;
```

### Enumerating types in an assembly

```csharp
Assembly asm = Assembly.GetExecutingAssembly();

// All types (including internal)
Type[] allTypes = asm.GetTypes();

// Only public types
Type[] exportedTypes = asm.GetExportedTypes();

// Filter by attribute
IEnumerable<Type> taggedTypes = asm
    .GetExportedTypes()
    .Where(t => t.IsDefined(typeof(AuthorAttribute), inherit: false));
```

### Loading assemblies at runtime

```csharp
// By display name — searches probing paths (GAC, app directory, etc.)
Assembly byName = Assembly.Load("MyLibrary, Version=1.0.0.0, Culture=neutral");

// By file path — bypasses the probing mechanism
Assembly byPath = Assembly.LoadFrom(@"C:\plugins\MyPlugin.dll");

// Load into a collectible AssemblyLoadContext (unloadable) — .NET Core / .NET 5+
using System.Runtime.Loader;

var ctx = new AssemblyLoadContext("PluginContext", isCollectible: true);
Assembly plugin = ctx.LoadFromAssemblyPath(@"C:\plugins\MyPlugin.dll");
// ... use plugin types ...
ctx.Unload();  // releases the assembly
```

`Assembly.LoadFrom` uses a load context that resolves dependencies relative to the loaded assembly path. For isolated plugin scenarios on .NET 5+, prefer `AssemblyLoadContext` so the assembly can be unloaded when no longer needed.

______________________________________________________________________

## Performance Notes

Reflection is significantly slower than direct calls due to:

1. Type safety checks on every `Invoke`
1. Boxing of value-type arguments and return values
1. Security demands (partially trusted code)
1. No JIT inlining across reflected calls

### Cache `Type` and `MethodInfo` objects

```csharp
// Expensive: resolves MethodInfo on every call
void BadPath(object obj) =>
    obj.GetType().GetMethod("Execute")!.Invoke(obj, null);

// Better: resolve once, reuse
private static readonly MethodInfo _executeMethod =
    typeof(IPlugin).GetMethod("Execute")!;

void GoodPath(object obj) =>
    _executeMethod.Invoke(obj, null);
```

### Use compiled expression trees for hot paths

```csharp
using System.Linq.Expressions;

// Build a compiled delegate from reflection — one allocation, fast repeated calls
MethodInfo method = typeof(Calculator).GetMethod("Add")!;
ParameterExpression instanceParam = Expression.Parameter(typeof(Calculator), "instance");
ParameterExpression aParam = Expression.Parameter(typeof(int), "a");
ParameterExpression bParam = Expression.Parameter(typeof(int), "b");

var lambda = Expression.Lambda<Func<Calculator, int, int, int>>(
    Expression.Call(instanceParam, method, aParam, bParam),
    instanceParam, aParam, bParam);

Func<Calculator, int, int, int> compiled = lambda.Compile();

var calc = new Calculator();
int result = compiled(calc, 3, 4);  // fast — no boxing on each call
```

### Source generators — zero-cost alternative

For attributes and code generation that is known at compile time, Roslyn source generators (Incremental Generators) produce plain C# code with no runtime reflection overhead. `System.Text.Json` serialization, `Microsoft.Extensions.Logging` source generators, and `[GeneratedRegex]` are all examples. Prefer source generators over runtime reflection when the type information is available at build time.

______________________________________________________________________

## Key Rules

| Rule                                        | Detail                                                                                                                             |
| ------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| Attribute suffix is optional                | `[Author]` and `[AuthorAttribute]` are equivalent                                                                                  |
| Positional vs named                         | Constructor params = positional; writable properties = named parameters                                                            |
| `AllowMultiple = false`                     | Applying the same attribute twice is a compile error unless set to `true`                                                          |
| `Inherited = true`                          | Subclasses inherit attribute via `GetCustomAttributes(inherit: true)`; interface attributes are **not** propagated to implementors |
| `[Conditional]` elides call sites           | Body is compiled; callers without the symbol are silently removed                                                                  |
| `typeof(T)` vs `GetType()`                  | `typeof` is compile-time; `GetType()` returns the actual runtime type                                                              |
| `BindingFlags` required for private members | `GetMethod("x")` without flags returns only public members                                                                         |
| `MethodInfo.Invoke` boxes value types       | Cache `MethodInfo` objects; use expression trees for high-frequency invocation                                                     |
| `AssemblyLoadContext` for plugins           | Enables unloading on .NET 5+ — `Assembly.LoadFrom` is not unloadable                                                               |
| Source generators over reflection           | Zero-cost at runtime; prefer when type information is compile-time known                                                           |
