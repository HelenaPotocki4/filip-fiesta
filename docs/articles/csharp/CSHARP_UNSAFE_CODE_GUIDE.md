# C# Unsafe Code Guide

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, unsafe, pointers, fixed statement, stackalloc, function pointers, delegate\*, GC pinning, memory management, AllowUnsafeBlocks
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

C# is a memory-safe language by design. The garbage collector manages object lifetimes, the type system prevents out-of-bounds reads, and you can never hold a pointer to memory that has been freed. The `unsafe` keyword opts a code block, method, or class out of those guarantees. Inside an unsafe context you can declare pointer types, perform pointer arithmetic, pin managed objects, and allocate directly on the stack — the same capabilities you have in C or C++, with none of the safety rails.

Unsafe code is a specialized tool. The vast majority of .NET code never needs it. When you do reach for it, keep the scope minimal, document why, and verify with tests that the unsafe invariants hold.

______________________________________________________________________

## Enabling Unsafe Code

The compiler rejects `unsafe` constructs unless the project explicitly opts in.

### Project File

```xml
<PropertyGroup>
  <AllowUnsafeBlocks>true</AllowUnsafeBlocks>
</PropertyGroup>
```

This is a project-wide flag. If only a single file needs unsafe code, consider splitting it into its own small project and referencing it, so the rest of the solution stays fully safe.

### Unsafe Contexts

You can mark a block, method, or entire class as unsafe:

```csharp
// Preferred: minimal scope — only the block that needs it
void Parse(byte[] data)
{
    unsafe
    {
        fixed (byte* ptr = data)
        {
            // unsafe work here
        }
    }
}

// Method-level
unsafe void ParseMethod(byte* ptr, int length) { ... }

// Class-level (rarely appropriate — avoid)
unsafe class NativeBuffer { ... }
```

**Prefer block scope over method scope, and method scope over class scope.** The narrower the unsafe region, the smaller the surface area for memory bugs.

______________________________________________________________________

## Pointer Types

A pointer holds the memory address of a value. The type `T*` is a pointer to `T`.

### Unmanaged Type Constraint

`T` must be an **unmanaged type**: numeric types (`byte`, `short`, `int`, `long`, `float`, `double`, `decimal`), `bool`, `char`, `enum`, another pointer type, or a `struct` composed entirely of unmanaged fields. You cannot have a pointer to a `string`, an array, or any class because those are GC-managed objects that can move in memory.

### Basic Pointer Operations

| Operation     | Syntax                | Meaning                                  |
| ------------- | --------------------- | ---------------------------------------- |
| Address-of    | `&x`                  | Address of local variable `x`            |
| Dereference   | `*p`                  | Value at address `p`                     |
| Member access | `p->Field`            | `(*p).Field`                             |
| Arithmetic    | `p + n`, `p - n`      | Advance/retreat by `n * sizeof(T)` bytes |
| Comparison    | `p1 == p2`, `p1 < p2` | Compare addresses                        |
| Increment     | `p++`, `p--`          | Advance/retreat by `sizeof(T)` bytes     |

### Integer Pointer Example

```csharp
unsafe void Example()
{
    int x = 42;
    int* p = &x;
    Console.WriteLine(*p);   // 42
    *p = 100;
    Console.WriteLine(x);    // 100
}
```

### Struct Member Access via Pointer

```csharp
public struct Point { public int X; public int Y; }

unsafe void MovePoint()
{
    Point pt = new Point { X = 1, Y = 2 };
    Point* p = &pt;
    p->X += 10;
    p->Y += 10;
    Console.WriteLine($"({pt.X}, {pt.Y})");  // (11, 12)
}
```

### `sizeof` in Unsafe Context

Inside an unsafe block, `sizeof(T)` works for any unmanaged type, including user-defined structs:

```csharp
unsafe void PrintSizes()
{
    Console.WriteLine(sizeof(int));    // 4
    Console.WriteLine(sizeof(Point));  // 8 (two ints)
}
```

Outside an unsafe context, `sizeof` is only valid for the built-in primitive types.

______________________________________________________________________

## The `fixed` Statement

The GC is a moving collector — it may relocate objects in memory during a collection. If you take the address of a field inside a managed object, that address could become stale the moment the GC runs. The `fixed` statement **pins** an object for the duration of a block, preventing the GC from moving it:

```csharp
byte[] buffer = new byte[1024];
unsafe
{
    fixed (byte* ptr = buffer)
    {
        // ptr is stable for the entire fixed block
        for (int i = 0; i < buffer.Length; i++)
            ptr[i] = (byte)i;
    }
    // After this brace the GC may move buffer again
}
```

### What Can Be Fixed

- Arrays: `fixed (T* p = array)`
- Strings: `fixed (char* p = str)`
- Fields of structs (when the struct is a local variable or already fixed)
- Any variable of a type that has an implicit conversion to a pointer in a fixed context (e.g., `Span<T>` via `MemoryMarshal`)

### Rules

- A pointer obtained via `fixed` is only valid inside the `fixed` block. Storing it in a field and using it after the block ends is undefined behaviour.
- Pinning an object for too long can fragment the GC heap. Keep `fixed` blocks short.
- Multiple variables can be pinned in a single `fixed` statement: `fixed (byte* p1 = buf1, byte* p2 = buf2)`.

### Pinning Multiple Arrays

```csharp
unsafe void Copy(byte[] src, byte[] dst, int length)
{
    fixed (byte* pSrc = src, pDst = dst)
    {
        for (int i = 0; i < length; i++)
            pDst[i] = pSrc[i];
    }
}
```

______________________________________________________________________

## Fixed-Size Buffers in Structs

When interoperating with C structs that contain inline arrays (e.g., a 32-character name field), C# provides fixed-size buffer syntax:

```csharp
public unsafe struct Header
{
    public fixed char Name[32];  // 32 chars stored inline — not a reference
    public int Version;
    public int Flags;
}
```

`fixed char Name[32]` allocates exactly `32 * sizeof(char)` = 64 bytes inside the struct. There is no heap allocation and no indirection — the chars are physically embedded in the struct layout, matching a C `char name[32]` field exactly.

### Accessing a Fixed-Size Buffer

```csharp
unsafe void PrintHeaderName(Header h)
{
    fixed (char* p = h.Name)
    {
        Console.WriteLine(new string(p));
    }
}

unsafe void SetHeaderName(ref Header h, string name)
{
    fixed (char* p = h.Name)
    {
        int len = Math.Min(name.Length, 31);
        for (int i = 0; i < len; i++)
            p[i] = name[i];
        p[len] = '\0';  // null-terminate
    }
}
```

Fixed-size buffers require the containing struct to be `unsafe`. They are primarily an interop feature — outside of P/Invoke scenarios, prefer arrays or `Span<T>`.

______________________________________________________________________

## `stackalloc`

`stackalloc` allocates a block of memory on the current thread's call stack rather than the GC heap. Stack allocation is essentially free (it is just a stack-pointer decrement) and requires no GC involvement.

### Pointer Form (requires unsafe context)

```csharp
unsafe void ProcessBuffer()
{
    int* buffer = stackalloc int[128];
    for (int i = 0; i < 128; i++)
        buffer[i] = i * i;
}
```

### Span Form — C# 7.3+ (no unsafe required)

```csharp
void ProcessBuffer()
{
    Span<int> buffer = stackalloc int[128];  // safe, no unsafe keyword needed
    for (int i = 0; i < buffer.Length; i++)
        buffer[i] = i * i;
}
```

The `Span<T>` form is strongly preferred. It gives you bounds-checking, `foreach` support, and all `Span<T>` methods while still allocating on the stack.

### Rules and Limits

- The default stack size on Windows is 1 MB (4 MB on 64-bit Linux). Allocating more causes a `StackOverflowException`.
- **Never use `stackalloc` for large or variable-size buffers.** Use `ArrayPool<T>.Shared.Rent()` or a heap array instead.
- The memory is not zero-initialized by default in the pointer form (it is zero-initialized in the `Span<T>` form via the compiler).
- `stackalloc` is only valid inside a method body — not in field initializers or static constructors.
- The allocated memory is automatically reclaimed when the method returns; you cannot return a `stackalloc` pointer or `Span` from the method.

### Threshold Pattern

A common pattern is to use `stackalloc` for small buffers and fall back to the heap for large ones:

```csharp
void Encode(ReadOnlySpan<byte> input)
{
    const int StackLimit = 256;
    byte[]? rented = null;

    Span<byte> buffer = input.Length <= StackLimit
        ? stackalloc byte[input.Length]
        : (rented = System.Buffers.ArrayPool<byte>.Shared.Rent(input.Length));

    try
    {
        // use buffer
    }
    finally
    {
        if (rented is not null)
            System.Buffers.ArrayPool<byte>.Shared.Return(rented);
    }
}
```

______________________________________________________________________

## Function Pointers (`delegate*`) — C# 9

*Requires C# 9 / .NET 5 or later.*

Before C# 9, the only way to store a reference to a method was a `delegate`. Delegates are type-safe and GC-tracked, but every invocation involves a virtual dispatch and the delegate object itself is a heap allocation. For native interop and performance-critical inner loops, this overhead is unacceptable.

`delegate*<...>` is a true function pointer — a raw memory address with a calling convention. It lives on the stack, produces no heap allocation, and dispatches with a single indirect call instruction.

### Basic Syntax

```csharp
unsafe static int Add(int a, int b) => a + b;

unsafe void UseFunctionPointer()
{
    delegate*<int, int, int> fp = &Add;
    int result = fp(3, 4);  // 7 — no delegate allocation
    Console.WriteLine(result);
}
```

The type `delegate*<P1, P2, ..., TReturn>` lists parameters first and the return type last, matching C function pointer notation.

### Calling Conventions

| Syntax                               | Convention        | Use                                                  |
| ------------------------------------ | ----------------- | ---------------------------------------------------- |
| `delegate* managed<...>`             | Managed (default) | Calls into .NET managed code                         |
| `delegate* unmanaged[Cdecl]<...>`    | C declaration     | Most C libraries; caller cleans the stack            |
| `delegate* unmanaged[Stdcall]<...>`  | Standard call     | Win32 API (`WINAPI`)                                 |
| `delegate* unmanaged[Thiscall]<...>` | This call         | C++ non-static member functions                      |
| `delegate* unmanaged[Fastcall]<...>` | Fast call         | First two args in registers                          |
| `delegate* unmanaged<...>`           | Platform default  | Selects `Cdecl` on Linux/macOS, `Stdcall` on Windows |

Omitting the bracket form (`delegate*<...>`) defaults to `managed`.

### P/Invoke Callback with Zero Allocation

```csharp
// Native signature: typedef int (__cdecl *Comparator)(const void*, const void*);
// void qsort(void* base, size_t num, size_t size, Comparator cmp);

[DllImport("msvcrt.dll", CallingConvention = CallingConvention.Cdecl)]
static extern unsafe void qsort(
    void* ptr, nuint count, nuint size,
    delegate* unmanaged[Cdecl]<void*, void*, int> comparator);

unsafe static int CompareInts(void* a, void* b)
    => *(int*)a - *(int*)b;

unsafe void SortWithQSort(int[] data)
{
    fixed (int* p = data)
    {
        qsort(p, (nuint)data.Length, (nuint)sizeof(int), &CompareInts);
    }
}
```

### Function Pointer vs Delegate

|                            | `delegate`                         | `delegate*`                            |
| -------------------------- | ---------------------------------- | -------------------------------------- |
| Heap allocation            | Yes (delegate object)              | No                                     |
| Virtual dispatch           | Yes                                | No (single indirect call)              |
| Null-safe                  | Runtime `NullReferenceException`   | Undefined behaviour                    |
| Supports closures          | Yes (via compiler-generated class) | No                                     |
| Works with managed objects | Yes                                | Only with `managed` calling convention |
| C# requirement             | All versions                       | C# 9+                                  |

Use `delegate*` when writing P/Invoke glue or tight inner loops that must avoid allocations. Use `delegate` everywhere else.

______________________________________________________________________

## Pointer Arithmetic

`p + n` does not advance by `n` bytes — it advances by `n * sizeof(T)` bytes. The compiler scales the offset by the element size automatically.

```csharp
unsafe void TraverseArray()
{
    int[] data = { 10, 20, 30, 40, 50 };
    fixed (int* start = data)
    {
        int* p = start;
        int* end = start + data.Length;  // one past the last element

        while (p < end)
        {
            Console.Write(*p + " ");
            p++;  // advances 4 bytes (sizeof(int))
        }
    }
    // Output: 10 20 30 40 50
}
```

### Pointer Difference

Subtracting two pointers of the same type yields the number of elements between them (not bytes):

```csharp
unsafe void PointerDiff()
{
    int[] arr = new int[10];
    fixed (int* first = &arr[0], last = &arr[9])
    {
        long count = last - first;  // 9 (elements, not bytes)
        Console.WriteLine(count);
    }
}
```

### Dangers

Pointer arithmetic does no bounds checking. Reading or writing past the end of an allocated block is undefined behaviour and will silently corrupt memory or crash with an access violation:

```csharp
// BUG: wrong element type — iterating byte* over an int array
unsafe void BrokenTraversal(int[] data)
{
    fixed (int* p = data)
    {
        byte* bytePtr = (byte*)p;
        // This iterates data.Length bytes, not data.Length ints
        // It reads only the first quarter of the array's data
        for (int i = 0; i < data.Length; i++)
            Console.Write(bytePtr[i]);
    }
}
```

Always use the correct pointer type. When computing byte offsets manually, double-check the `sizeof` factor.

______________________________________________________________________

## `Span<T>` vs Raw Pointers

`Span<T>` (introduced in .NET Core 2.1 / C# 7.2) gives you contiguous-memory access with the performance of pointer arithmetic and the safety of managed code. Choose the right tool:

| Scenario                                              | Recommended                            |
| ----------------------------------------------------- | -------------------------------------- |
| Slicing arrays, strings, stack memory in managed code | `Span<T>` / `ReadOnlySpan<T>`          |
| `async` methods, stored fields, class members         | `Memory<T>` / `ReadOnlyMemory<T>`      |
| P/Invoke parameter typed as `T*`                      | Pointer (`fixed` + `T*`)               |
| C struct with inline array field                      | Fixed-size buffer (`fixed T field[N]`) |
| Zero-allocation callback for native code              | `delegate* unmanaged[...]<...>`        |
| Interop with COM or hardware registers                | Raw pointer                            |

Span and pointers are interoperable: you can get a `T*` from a `Span<T>` via `MemoryMarshal.GetReference` (combined with `fixed` or `Unsafe.AsPointer`), and you can wrap a `T*` in a `Span<T>` via `new Span<T>(ptr, length)`.

```csharp
// Wrapping a native pointer in Span<T> for safe indexed access
unsafe Span<byte> ToSpan(byte* ptr, int length)
    => new Span<byte>(ptr, length);
```

For everything that does not require direct P/Invoke pointer parameters or exact C struct layout, use `Span<T>`. It handles bounds checks, integrates with `foreach`, and works with all BCL APIs. See [C# Span\<T> and Memory\<T> Guide](CSHARP_SPAN_MEMORY_GUIDE.md) for the full Span API.

______________________________________________________________________

## Safety Rules Summary

1. **Never use a pointer to a managed object outside a `fixed` block.** After the fixed block ends, the GC may move the object and your pointer becomes dangling.
1. **Never store a pointer longer than its source lives.** A pointer to a local variable is invalid after the method returns. A pointer into a `stackalloc` buffer is invalid after the enclosing method returns.
1. **Never use `stackalloc` for large buffers.** Keep stack allocations under a few kilobytes. For anything larger, use `ArrayPool<T>` to avoid stack overflow.
1. **Always prefer `Span<T>` when pointer arithmetic is not strictly required.** `Span<T>` gives you the same performance characteristics with bounds checking and GC safety.
1. **Validate all lengths before indexing.** Unsafe code does not throw `IndexOutOfRangeException` — it silently reads or writes adjacent memory.
1. **Keep unsafe regions as small as possible.** Unsafe code is harder to review and harder to reason about under concurrent access. Isolate it in clearly named private methods.
1. **Document why unsafe was necessary.** Future maintainers need to know whether the unsafe code is load-bearing for correctness (interop struct layout) or just for performance (hot path). Add a comment.

______________________________________________________________________

## Version Reference

| Feature                                     | Minimum C#   | Minimum .NET  |
| ------------------------------------------- | ------------ | ------------- |
| Pointers, `fixed`, fixed-size buffers       | All versions | All versions  |
| `stackalloc` pointer form                   | All versions | All versions  |
| `Span<T> = stackalloc` (no `unsafe` needed) | C# 7.3       | .NET Core 2.1 |
| `delegate*<...>` function pointers          | C# 9         | .NET 5        |
| `unmanaged[Calling convention]` syntax      | C# 9         | .NET 5        |
