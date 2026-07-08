# C# Span\<T> and Memory\<T> Guide

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, Span, Memory, ReadOnlySpan, ReadOnlyMemory, ref struct, stackalloc, MemoryMarshal, performance, zero-copy
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

`Span<T>` and `Memory<T>` are the foundation of zero-allocation programming in .NET. They let you slice arrays, strings, and native memory without copying data, and they underpin the high-performance I/O pipeline in ASP.NET Core, `System.Text.Json`, and the BCL parser APIs. This guide covers all four types, the `ref struct` restriction, `stackalloc`, `MemoryMarshal`, `ArrayPool<T>`, and the C# 13/14 language improvements that remove remaining friction.

______________________________________________________________________

## Why Span/Memory — The Allocation Problem

Before `Span<T>`, slicing a string or array required allocating a new object:

```csharp
string csv = "alice,bob,carol";

// Old approach — allocates three new strings on the heap
string[] parts = csv.Split(',');

// Also allocating: Substring
string first = csv.Substring(0, 5); // new string "alice"
```

Every allocation adds GC pressure. For hot paths — parsing, networking, serialization — this matters. `Span<T>` solves this by being a **stack-only view** into an existing block of contiguous memory. It carries a pointer and a length; no heap object is created.

```csharp
ReadOnlySpan<char> span = csv.AsSpan();
ReadOnlySpan<char> first = span.Slice(0, 5); // no allocation — points into csv
```

______________________________________________________________________

## The Four Types

| Type                | Mutable | Can live on heap | Typical use                                    |
| ------------------- | ------- | ---------------- | ---------------------------------------------- |
| `Span<T>`           | Yes     | No (ref struct)  | Read/write stack operations, in-place mutation |
| `ReadOnlySpan<T>`   | No      | No (ref struct)  | Read-only parsing, string slicing              |
| `Memory<T>`         | Yes     | Yes              | Read/write with `async`, stored fields         |
| `ReadOnlyMemory<T>` | No      | Yes              | Read-only with `async`, stored fields          |

**Rule of thumb**: prefer `Span<T>` / `ReadOnlySpan<T>` for synchronous methods. Switch to `Memory<T>` / `ReadOnlyMemory<T>` when you need to store the reference or cross an `await`.

______________________________________________________________________

## Creating Spans

### From an Array

```csharp
int[] arr = { 1, 2, 3, 4, 5 };

Span<int> all  = arr.AsSpan();          // entire array
Span<int> mid  = arr.AsSpan(1, 3);      // elements 1, 2, 3
Span<int> tail = arr.AsSpan(2..);       // elements 3, 4, 5

// Direct constructor (same result)
Span<int> direct = new Span<int>(arr, 1, 3);
```

### From a String

Strings are immutable, so you get `ReadOnlySpan<char>`:

```csharp
string s = "Hello, World!";

ReadOnlySpan<char> all   = s.AsSpan();
ReadOnlySpan<char> hello = s.AsSpan(0, 5);   // "Hello"
ReadOnlySpan<char> world = s.AsSpan(7, 5);   // "World"
ReadOnlySpan<char> tail  = s.AsSpan(7..);    // "World!"
```

### Zero-Copy String Slicing

```csharp
// Parse "2026-05-31" without allocating any substrings
ReadOnlySpan<char> date = "2026-05-31".AsSpan();
int year  = int.Parse(date[..4]);    // "2026"
int month = int.Parse(date[5..7]);   // "05"
int day   = int.Parse(date[8..]);    // "31"
```

`int.Parse` accepts `ReadOnlySpan<char>` directly — the entire operation is allocation-free.

### Slicing with `.Slice()` and Range Syntax

Both are equivalent:

```csharp
ReadOnlySpan<char> span = "Hello, World!".AsSpan();

ReadOnlySpan<char> a = span.Slice(7, 5);  // "World"
ReadOnlySpan<char> b = span[7..12];       // "World" — same thing
```

______________________________________________________________________

## ref struct Restriction

`Span<T>` and `ReadOnlySpan<T>` are declared as `ref struct`. This is a compile-time guarantee that the value never escapes to the heap, which is required for GC safety (the GC would not know how to trace an interior pointer stored in a heap object).

The restrictions are:

```csharp
// 1. Cannot be a field of a class or non-ref struct
class Cache
{
    private Span<byte> _buffer; // ERROR: ref struct field in class
}

// 2. Cannot be boxed
object obj = new Span<int>();   // ERROR: cannot box ref struct

// 3. Cannot be used in async methods
async Task ProcessAsync()
{
    Span<byte> buf = stackalloc byte[256]; // ERROR: cannot use in async
    await SomeWorkAsync();
}

// 4. Cannot be captured by lambdas
Span<int> data = arr.AsSpan();
Action act = () => Console.WriteLine(data[0]); // ERROR: captured by lambda

// 5. Cannot implement interfaces (before C# 13 — see below)
```

These restrictions exist because the GC moves objects on the heap. A `Span<T>` stores an interior pointer; if the containing object were moved, the pointer would become invalid. By confining `Span<T>` to the stack, the runtime guarantees the pointed-to data is stable for the duration of the span's scope.

**Async workaround**: use `Memory<T>` instead — it wraps an `ArraySegment<T>` or other reference type that the GC can track normally.

______________________________________________________________________

## ref Fields in ref struct (C# 11)

C# 11 allows `ref struct` types to contain `ref T` fields. This is the mechanism the BCL uses to implement `Span<T>` itself:

```csharp
// Simplified illustration of how Span<T> is implemented internally
public readonly ref struct Span<T>
{
    private readonly ref T _reference;  // ref field — points into array
    private readonly int _length;

    public Span(T[] array)
    {
        _reference = ref MemoryMarshal.GetArrayDataReference(array);
        _length = array.Length;
    }

    public ref T this[int index] => ref Unsafe.Add(ref _reference, index);
    public int Length => _length;
}
```

You can build custom lightweight wrappers using the same mechanism:

```csharp
// C# 11+: custom ref struct with ref field
public ref struct StringTokenizer
{
    private readonly ref readonly char _start; // ref readonly = ReadOnlySpan semantic
    private int _position;
    private readonly int _length;

    public StringTokenizer(ReadOnlySpan<char> input)
    {
        _start = ref MemoryMarshal.GetReference(input);
        _length = input.Length;
        _position = 0;
    }

    public bool TryReadToken(out ReadOnlySpan<char> token)
    {
        // Skip whitespace
        while (_position < _length && Unsafe.Add(ref _start, _position) == ' ')
            _position++;

        if (_position >= _length)
        {
            token = default;
            return false;
        }

        int start = _position;
        while (_position < _length && Unsafe.Add(ref _start, _position) != ' ')
            _position++;

        token = MemoryMarshal.CreateReadOnlySpan(
            ref Unsafe.Add(ref _start, start),
            _position - start);
        return true;
    }
}
```

______________________________________________________________________

## stackalloc

`stackalloc` allocates a block on the current stack frame — no GC involvement, no heap pressure. It is the fastest possible memory for short-lived scratch buffers.

```csharp
// Stack-allocate 128 ints (512 bytes) — no heap allocation
Span<int> buffer = stackalloc int[128];
buffer.Fill(0); // zero-initialise

// Conditional stack allocation — fall back to array for larger sizes
const int StackThreshold = 256;
Span<byte> buf = length <= StackThreshold
    ? stackalloc byte[StackThreshold]
    : new byte[length];
```

**Limits and rules:**

- The default stack per thread is ~1 MB. Large `stackalloc` calls risk `StackOverflowException`.
- The threshold pattern above (stack for small, heap for large) is the standard BCL idiom.
- `stackalloc` inside `try`/`catch` is allowed since C# 8.
- The `Span<T>` form of `stackalloc` is zero-initialized per the C# specification — no explicit `.Clear()` needed. The pointer form (`int* p = stackalloc int[N]`) is NOT zero-initialized by default.
- Stack space is automatically reclaimed when the method returns.

**When to prefer `ArrayPool<T>` over `stackalloc`**: when the buffer size is determined at runtime and could be large, use `ArrayPool<T>` (see below). Use `stackalloc` only when the size is a small compile-time constant or has a known small upper bound.

______________________________________________________________________

## MemoryMarshal

`System.Runtime.InteropServices.MemoryMarshal` provides low-level operations that the type system alone cannot express.

### Cast — Reinterpret Memory

```csharp
byte[] bytes = new byte[16];
Span<byte> byteSpan = bytes.AsSpan();

// Reinterpret 16 bytes as 4 ints (4 bytes each)
Span<int> intSpan = MemoryMarshal.Cast<byte, int>(byteSpan);
Console.WriteLine(intSpan.Length); // 4

// Read a float from byte buffer at offset 0
float value = MemoryMarshal.Read<float>(byteSpan);
```

### GetReference — Bypass Bounds Checks in Hot Loops

```csharp
// In a bounds-checked inner loop, every index access checks length.
// GetReference moves the check outside by giving you a direct ref.
Span<int> data = arr.AsSpan();
ref int first = ref MemoryMarshal.GetReference(data);

for (int i = 0; i < data.Length; i++)
{
    // Unsafe.Add is bounds-check-free — use only when i is proven safe
    Unsafe.Add(ref first, i) *= 2;
}
```

Only use `GetReference` + `Unsafe.Add` when you have already validated bounds. In normal code, indexed access with `span[i]` is preferred.

### CreateSpan — Build a Span from a ref

```csharp
// Build a Span<T> from a ref to the first element and an explicit length.
// Useful when you have a ref from MemoryMarshal.GetReference or a pinned pointer.
int[] source = { 10, 20, 30, 40, 50 };
ref int refFirst = ref source[0];
Span<int> three = MemoryMarshal.CreateSpan(ref refFirst, 3);
// three = { 10, 20, 30 }
```

______________________________________________________________________

## Memory\<T> and Async

Because `Span<T>` is a `ref struct` it cannot cross `await` boundaries. `Memory<T>` is a regular struct that wraps a reference to the underlying data, so the GC can track it. Use `Memory<T>` when you need to:

- store a span-like reference in a field,
- pass it across `await`, or
- store it in a collection.

```csharp
// Socket/pipe read: Memory<byte> is the modern async-compatible API
public static async Task<int> ReadExactlyAsync(
    Stream stream,
    Memory<byte> buffer,
    CancellationToken ct = default)
{
    int totalRead = 0;
    while (totalRead < buffer.Length)
    {
        int read = await stream.ReadAsync(
            buffer[totalRead..],   // slice — still Memory<byte>
            ct);
        if (read == 0)
            throw new EndOfStreamException();
        totalRead += read;
    }
    return totalRead;
}

// Usage
byte[] raw = new byte[1024];
await ReadExactlyAsync(stream, raw.AsMemory(), ct);
```

**Span from Memory**: call `.Span` to get a `Span<T>` inside a synchronous scope:

```csharp
Memory<byte> mem = buffer.AsMemory(0, 128);
Span<byte> span = mem.Span;  // valid within this synchronous block
```

______________________________________________________________________

## IMemoryOwner\<T> and ArrayPool\<T>

For large temporary buffers, allocating a `new byte[1024 * 1024]` on each request is expensive. `ArrayPool<T>` lets you rent and return arrays:

```csharp
using System.Buffers;

// Pattern 1: manual rent/return with try/finally
byte[] rented = ArrayPool<byte>.Shared.Rent(4096);
try
{
    Span<byte> buf = rented.AsSpan(0, 4096);
    // ... use buf ...
}
finally
{
    ArrayPool<byte>.Shared.Return(rented, clearArray: false);
}
```

`IMemoryOwner<T>` wraps a rented array and implements `IDisposable`, so you can use `using`:

```csharp
// Pattern 2: IMemoryOwner<T> via MemoryPool<T> — idiomatic, safe
using IMemoryOwner<byte> owner = MemoryPool<byte>.Shared.Rent(4096);
Memory<byte> mem = owner.Memory[..4096]; // trim to exact size
Span<byte> span  = mem.Span;
// ... fill span, write to network, etc. ...
// Dispose at end of using block returns the buffer to the pool
```

**Rules:**

- Never use a rented array after returning it — it may already be in use by another thread.
- `clearArray: true` in `ArrayPool.Return` zeroes the buffer before returning; use this for security-sensitive data (passwords, keys).
- Rented arrays are typically **larger** than requested. Always track the actual size you need separately.

______________________________________________________________________

## C# 13: `allows ref struct` Anti-Constraint

Before C# 13, you could not pass `Span<T>` to a generic method because the type parameter `T` was not constrained to allow `ref struct` types:

```csharp
// Before C# 13 — compile error: Span<T> is a ref struct
static T GetFirst<T>(ReadOnlySpan<T> span) => span[0]; // worked because span is concrete
static void Process<TBuffer>(TBuffer buffer) where TBuffer : ... // no way to accept Span
```

C# 13 adds the `allows ref struct` anti-constraint, enabling this:

```csharp
// C# 13+
static TResult Transform<TInput, TResult>(
    ReadOnlySpan<TInput> input,
    Func<TInput, TResult> selector)
    where TInput : allows ref struct  // <-- new in C# 13
{
    return selector(input[0]);
}

// You can now write generic utilities that accept Span<T> as a type argument
static void WriteAll<T>(Span<T> span, T value)
    where T : allows ref struct
{
    span.Fill(value);
}
```

The BCL updated cleanup-focused interfaces (`IDisposable`, `IAsyncDisposable`, and certain `System.Buffers` interfaces) to carry `allows ref struct`, which is what makes ref structs implementing interfaces actually useful in generic contexts. Note: `IEnumerable<T>` does **not** carry `allows ref struct` — a ref struct cannot implement `IEnumerable<T>`.

______________________________________________________________________

## C# 13: ref struct Implementing Interfaces

Before C# 13, `ref struct` types could not implement interfaces (the restriction existed because interface dispatch can box). C# 13 lifts this restriction, with the rule that **the implementation is never boxed**:

```csharp
// C# 13+: ref struct implementing an interface
public interface IBufferWriter<T>
{
    void Advance(int count);
    Span<T> GetSpan(int sizeHint = 0);
}

public ref struct StackBufferWriter<T> : IBufferWriter<T>
{
    private readonly Span<T> _buffer;
    private int _written;

    public StackBufferWriter(Span<T> buffer)
    {
        _buffer = buffer;
        _written = 0;
    }

    public void Advance(int count) => _written += count;

    public Span<T> GetSpan(int sizeHint = 0) =>
        _buffer[_written..];
}
```

The interface can only be used without boxing — i.e., in a generic context with `allows ref struct`:

```csharp
// Works — generic, no boxing path
static void WriteItems<TWriter, T>(ref TWriter writer, T[] items)
    where TWriter : IBufferWriter<T>, allows ref struct
{
    foreach (T item in items)
    {
        Span<T> dest = writer.GetSpan(1);
        dest[0] = item;
        writer.Advance(1);
    }
}

// ERROR — interface variable would require boxing
IBufferWriter<int> boxed = new StackBufferWriter<int>(stackalloc int[128]); // C# 13: compile error
```

______________________________________________________________________

## C# 14: Implicit Span Conversions

> **Note**: `T[]` → `Span<T>` implicit conversions (via `.AsSpan()`) and `ReadOnlySpan<char>` from string literals have worked since C# 7.2 / .NET Core 2.1. C# 14 extends the contexts where these conversions apply implicitly (e.g., in more overload resolution scenarios and assignment contexts that previously required an explicit `.AsSpan()` call).

```csharp
// Passing array to Span<T> parameter — works since C# 7.2 via implicit operator
static void Process(ReadOnlySpan<byte> data) { }
byte[] arr = { 0x01, 0x02 };
Process(arr);           // no .AsSpan() needed (implicit operator on ReadOnlySpan<byte>)

// UTF-8 string literal — C# 11+
Process("AB"u8);        // "..."u8 produces ReadOnlySpan<byte>

// C# 14 widens the conversion contexts — more places where T[] is implicitly
// accepted where Span<T> is expected without a manual .AsSpan() call.
```

Verify specific scenarios against the C# 14 language specification, as the exact set of widened contexts was refined during the C# 14 design cycle.

______________________________________________________________________

## Performance Comparison

The table below shows representative allocations for common operations. "0 alloc" means no heap allocation.

| Operation                   | Old Approach                   | Old Allocs            | Span Approach                        | Span Allocs |
| --------------------------- | ------------------------------ | --------------------- | ------------------------------------ | ----------- |
| Slice string                | `s.Substring(7, 5)`            | 1 string              | `s.AsSpan(7, 5)`                     | 0           |
| Parse int from string slice | `int.Parse(s.Substring(0, 4))` | 1 string              | `int.Parse(s.AsSpan(0, 4))`          | 0           |
| Copy array segment          | `Array.Copy(src, dst, len)`    | 0 (dst pre-allocated) | `src.AsSpan(0, len).CopyTo(dst)`     | 0           |
| Scratch byte buffer (small) | `new byte[256]`                | 1 array               | `stackalloc byte[256]`               | 0           |
| Scratch byte buffer (large) | `new byte[65536]`              | 1 array               | `ArrayPool<byte>.Shared.Rent(65536)` | 0 (reused)  |
| Read-only string comparison | `s1 == s2`                     | 0                     | `s1.AsSpan().SequenceEqual(s2)`      | 0           |
| Split CSV field             | `csv.Split(',')[0]`            | N+1 strings           | manual `IndexOf` + `AsSpan` slice    | 0           |

### Micro-benchmark: Integer Parsing

```csharp
// Allocating path — Substring creates a new string
static int ParseWithSubstring(string s, int start, int length)
    => int.Parse(s.Substring(start, length));

// Zero-allocation path — Span points into original string
static int ParseWithSpan(string s, int start, int length)
    => int.Parse(s.AsSpan(start, length));
```

For a tight loop parsing 1 M integers from a pre-loaded string, the span path typically shows 3-5x throughput improvement and zero GC collections versus thousands in the substring path.

______________________________________________________________________

## Summary Decision Tree

```text
Need to slice/read memory?
  ├─ Synchronous method (no async)?
  │   ├─ Read-only?  → ReadOnlySpan<T>
  │   └─ Read-write? → Span<T>
  └─ Async method or stored in field?
      ├─ Read-only?  → ReadOnlyMemory<T>
      └─ Read-write? → Memory<T>

Need scratch buffer?
  ├─ Size ≤ ~256 bytes and known at compile time? → stackalloc + Span<T>
  └─ Size larger or runtime-determined?           → ArrayPool<T>.Shared.Rent()
      └─ Need IDisposable cleanup?                → MemoryPool<T>.Shared.Rent()

Advanced reinterpretation?
  ├─ Cast byte[] ↔ int[]?                 → MemoryMarshal.Cast<TFrom, TTo>
  ├─ Build Span from ref?                 → MemoryMarshal.CreateSpan
  └─ Bypass bounds in proven-safe loop?   → MemoryMarshal.GetReference + Unsafe.Add
```

______________________________________________________________________

## See Also

- [C# Async/Await Guide](CSHARP_ASYNC_AWAIT_GUIDE.md) — async I/O patterns using `Memory<T>`
- [C# I/O & Serialization Guide](CSHARP_IO_SERIALIZATION_GUIDE.md) — `FileStream`, `Stream.ReadAsync(Memory<byte>)`
