# C# Exceptions Guide

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, Exceptions, try, catch, finally, throw, IDisposable, using, custom exceptions, ExceptionDispatchInfo
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

`try`/`catch`/`finally` structure, exception hierarchy, catch filters, rethrowing, custom exceptions, the `using` statement/declaration, `IDisposable`, and `ExceptionDispatchInfo`.

______________________________________________________________________

## try / catch / finally

```csharp
try
{
    // code that may throw
}
catch (FileNotFoundException ex)
{
    // most specific first
    Console.WriteLine($"File not found: {ex.FileName}");
}
catch (IOException ex)
{
    // less specific
    Console.WriteLine($"IO error: {ex.Message}");
}
catch (Exception ex)
{
    // base catch — least specific
    LogError(ex);
    throw;  // rethrow — preserves original stack trace
}
finally
{
    // always runs — whether exception thrown or not
    Cleanup();
}
```

**Execution order:**

1. `try` body
1. First matching `catch` block
1. `finally` (always, regardless of exception or return)

A `try` requires at least one `catch` or `finally`. Multiple `catch` blocks are evaluated top-to-bottom — most specific types must appear first.

______________________________________________________________________

## Exception Hierarchy

```text
System.Exception
  ├── SystemException               — CLR/runtime (do not inherit from this)
  │     ├── NullReferenceException  — null dereference (do not throw intentionally)
  │     ├── InvalidOperationException
  │     ├── NotImplementedException
  │     ├── NotSupportedException
  │     ├── ArgumentException
  │     │     ├── ArgumentNullException
  │     │     └── ArgumentOutOfRangeException
  │     ├── InvalidCastException
  │     ├── OverflowException
  │     └── IOException               — thrown by user code; custom subclasses are fine
  │           ├── FileNotFoundException
  │           └── DirectoryNotFoundException
  └── ApplicationException          — obsolete, do not use as base
```

Do NOT throw `NullReferenceException`, `IndexOutOfRangeException`, `StackOverflowException`, or `AccessViolationException` from application code — these are reserved by the runtime. Do NOT throw plain `System.Exception` or `System.SystemException`.

______________________________________________________________________

## Catch Filters (`when`)

```csharp
// Differentiate same exception type by condition
int GetItem(int[] arr, int index)
{
    try { return arr[index]; }
    catch (IndexOutOfRangeException e) when (index < 0)
        => throw new ArgumentOutOfRangeException("index cannot be negative.", e);
    catch (IndexOutOfRangeException e)
        => throw new ArgumentOutOfRangeException("index exceeds array size.", e);
}

// Observe without catching (LogException returns false)
try { RiskyOperation(); }
catch (Exception e) when (LogException(e))
{
    // Never reached — just logging
}

static bool LogException(Exception e)
{
    Logger.Log(e);
    return false; // do not catch
}
```

Key benefit: the filter runs before the stack is unwound, preserving the full call stack in debugger and logs.

______________________________________________________________________

## Throwing

```csharp
// throw new — argument validation
static void Copy(object source)
{
    _ = source ?? throw new ArgumentNullException(nameof(source));
}

// throw new — object state
public void Write(string data)
{
    if (!_stream.CanWrite)
        throw new InvalidOperationException("Stream is read-only.");
}

// Wrap with inner exception (original becomes InnerException)
catch (IOException e)
{
    throw new InvalidOperationException("Config read failed.", e);
}
```

**`throw` vs `throw ex` — preserve stack trace:**

```csharp
catch (Exception ex)
{
    Log(ex);
    throw;     // preserves original stack trace — CORRECT
    // throw ex;  // resets stack trace to this line — WRONG (CA2200)
}
```

**Static helpers (.NET 6+) — preferred over manual throw:**

```csharp
ArgumentNullException.ThrowIfNull(obj);
ArgumentException.ThrowIfNullOrEmpty(str);
ArgumentException.ThrowIfNullOrWhiteSpace(str);
ArgumentOutOfRangeException.ThrowIfNegative(count);
ObjectDisposedException.ThrowIf(_disposed, this);
```

______________________________________________________________________

## Custom Exceptions

```csharp
[Serializable]
public class TransferFundsException : Exception
{
    // Standard three-constructor pattern
    public TransferFundsException() : base() { }
    public TransferFundsException(string message) : base(message) { }
    public TransferFundsException(string message, Exception inner) : base(message, inner) { }

    // Extra properties when programmatically useful
    public Account? From { get; init; }
    public Account? To   { get; init; }
    public decimal Amount { get; init; }
}

// Throw with property initializers
throw new TransferFundsException("Insufficient funds.", innerException)
{
    From = sourceAccount,
    To = destinationAccount,
    Amount = amount
};
```

Rules:

- Inherit directly from `Exception` (not `ApplicationException` — obsolete)
- Name ends with `Exception`
- Implement all three constructors
- Add `[Serializable]` attribute

______________________________________________________________________

## using Statement — IDisposable

Guarantees `Dispose()` is called when the block exits, even if an exception is thrown. The compiler generates a `try`/`finally`.

```csharp
// Classic using statement
using (StreamReader reader = File.OpenText("data.txt"))
{
    string? line;
    while ((line = reader.ReadLine()) != null)
        Process(line);
} // reader.Dispose() called here

// Multiple resources — disposed in reverse order
using (var a = new ResourceA())
using (var b = new ResourceB())
{
    // b.Dispose() called first, then a.Dispose()
}
```

**`using` declaration (C# 8+)** — no braces; disposes at end of enclosing scope:

```csharp
static IEnumerable<string> ReadLines(string path)
{
    using StreamReader reader = File.OpenText(path); // disposed when iterator is fully consumed or enumerator is disposed
    string? line;
    while ((line = reader.ReadLine()) != null)
        yield return line;
}

// Async disposal
await using var resource = new AsyncResource();
```

The `using` variable is read-only — cannot be reassigned or passed as `ref`/`out`.

______________________________________________________________________

## IDisposable Pattern

**Sealed class (owns only managed IDisposable members):**

```csharp
public sealed class Service : IDisposable
{
    private readonly IDisposable _connection;
    public Service() => _connection = new DbConnection();
    public void Dispose() => _connection.Dispose();
}
```

**Base class with managed + unmanaged resources:**

```csharp
public class ManagedWrapper : IDisposable
{
    private int _isDisposed;
    private Stream? _stream = new MemoryStream();

    public void Dispose()
    {
        Dispose(true);
        GC.SuppressFinalize(this);
    }

    protected virtual void Dispose(bool disposing)
    {
        if (Interlocked.CompareExchange(ref _isDisposed, 1, 0) == 0)
        {
            if (disposing)
            {
                _stream?.Dispose();
                _stream = null;
            }
            // Free unmanaged resources here (regardless of disposing)
        }
    }

    // Add finalizer only when holding unmanaged IntPtr resources directly
    ~ManagedWrapper() => Dispose(false);
}
```

**Derived class:**

```csharp
public class DerivedService : ManagedWrapper
{
    private bool _isDisposed;
    private Stream? _extra = new MemoryStream();

    protected override void Dispose(bool disposing)
    {
        if (!_isDisposed)
        {
            _isDisposed = true;
            if (disposing) { _extra?.Dispose(); _extra = null; }
        }
        base.Dispose(disposing); // always call base
    }
}
```

Rules:

- `Dispose()` must be idempotent — safe to call multiple times
- `disposing = true` when called by user code; `false` when called by finalizer
- Only dispose managed resources when `disposing` is `true`
- `GC.SuppressFinalize` prevents redundant finalizer call after `Dispose`

______________________________________________________________________

## Exception Properties

| Property         | Type          | Description                             |
| ---------------- | ------------- | --------------------------------------- |
| `Message`        | `string`      | Human-readable description              |
| `InnerException` | `Exception?`  | Original exception that caused this one |
| `StackTrace`     | `string?`     | Call stack at throw site                |
| `Data`           | `IDictionary` | Key-value supplemental data             |
| `HResult`        | `int`         | HRESULT code (COM interop)              |

```csharp
// Unwinding an exception chain
Exception? ex = thrownException;
while (ex != null)
{
    Console.WriteLine(ex.Message);
    ex = ex.InnerException;
}

// Adding diagnostic data
var ex2 = new InvalidOperationException("Operation failed.");
ex2.Data["UserId"] = userId;
throw ex2;
```

______________________________________________________________________

## ExceptionDispatchInfo

Captures full exception state (including stack trace) for rethrowing across contexts (another thread, outside the `catch` block).

```csharp
ExceptionDispatchInfo? edi = null;

try
{
    LoadFile("data.txt");
}
catch (FileNotFoundException e)
{
    edi = ExceptionDispatchInfo.Capture(e); // save full state
}

// ... other work ...
Console.WriteLine("Continuing...");

if (edi != null)
    edi.Throw(); // rethrows with original + augmented stack trace
// Stack trace shows: original throw site + "--- End of stack trace from previous location ---" + rethrow site
```

`await` uses `ExceptionDispatchInfo` internally to preserve stack traces when marshaling exceptions back from tasks.

______________________________________________________________________

## When to Catch vs Let Bubble

**Catch when:**

- You have a specific recovery action (e.g., prompt for new filename on `FileNotFoundException`)
- You need to wrap and rethrow with more context
- You need cleanup before propagating (`throw;`)

**Do NOT catch when:**

- You can't meaningfully handle it and can't restore a known-good state
- It's a programming error (`NullReferenceException`, `IndexOutOfRangeException`) — fix the code
- You're catching `Exception` broadly without rethrowing

**Prefer pre-checks over catch:**

```csharp
// Prefer this
if (conn.State != ConnectionState.Closed)
    conn.Close();

// Over exception-as-control-flow
try { conn.Close(); } catch (InvalidOperationException) { }
```

**Use `TryXxx` methods in hot paths:**

```csharp
if (int.TryParse(input, out int result)) { /* use result */ }
if (dict.TryGetValue(key, out var value)) { /* use value */ }
```

______________________________________________________________________

## Key Rules

| Rule                   | Detail                                                                        |
| ---------------------- | ----------------------------------------------------------------------------- |
| `throw` vs `throw ex`  | Bare `throw` preserves stack trace; `throw ex` resets it (CA2200)             |
| Catch order            | Most derived types first; base types last                                     |
| `using` variable       | Read-only — cannot reassign; dispose at scope end                             |
| Dispose idempotency    | `Dispose()` must be safe to call more than once                               |
| Finalizer: when needed | Only when directly holding unmanaged `IntPtr` resources — prefer `SafeHandle` |
| Custom exception base  | Derive from `Exception` directly, not `ApplicationException`                  |
