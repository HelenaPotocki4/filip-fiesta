# C# Interop Guide

**Category**: ⭐ Best Practices
**Doc Type**: C# / .NET
**Tags**: C#, .NET, P/Invoke, DllImport, LibraryImport, COM interop, marshaling, MarshalAs, StructLayout, native, unmanaged, platform invoke
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Interop is the ability of managed C# code to call native (unmanaged) code — operating system APIs, C/C++ libraries, and COM objects — and to receive callbacks from that native code. The two primary mechanisms are **Platform Invocation (P/Invoke)** for calling exported C-style functions, and **COM interop** for calling Component Object Model objects.

You reach for interop when:

- Calling Win32 APIs not exposed by .NET BCL wrappers
- Using a native library that has no managed NuGet package
- Writing performance-critical platform code that needs direct OS primitives
- Integrating with legacy COM servers (Office automation, ActiveX controls, shell extensions)

Interop carries real risks: incorrect marshaling causes memory corruption, incorrect lifetime management causes use-after-free, and COM reference counting errors cause leaks or premature destruction. Keep interop declarations in a dedicated static class, document the native signature next to every declaration, and always test on both 32-bit and 64-bit targets.

______________________________________________________________________

## P/Invoke with `[DllImport]`

`[DllImport]` is the classic P/Invoke attribute, available since .NET Framework 1.0. The CLR uses reflection at runtime to build the marshaling thunk when it first calls the method.

```csharp
using System.Runtime.InteropServices;

internal static class NativeMethods
{
    [DllImport("user32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    internal static extern int MessageBox(
        IntPtr hWnd,
        string text,
        string caption,
        int type);
}
```

### Named Parameters

| Parameter           | Type                     | Purpose                                                                                                                                                               |
| ------------------- | ------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `DllName`           | `string` (positional)    | Library file — `"user32.dll"`, `"libc"`, `"libSystem"`. Extension optional on Windows; required on Linux/macOS.                                                       |
| `CharSet`           | `CharSet` enum           | Controls string marshaling: `Ansi` (LPSTR), `Unicode` (LPWSTR), `Auto` (platform-native). Defaults to `Ansi` — always set this explicitly.                            |
| `SetLastError`      | `bool`                   | When `true`, the CLR saves the Win32 error code after the call so `Marshal.GetLastWin32Error()` returns the correct value.                                            |
| `EntryPoint`        | `string`                 | Native function name when the C# method name differs: `EntryPoint = "MessageBoxW"`.                                                                                   |
| `ExactSpelling`     | `bool`                   | When `true`, disables the automatic A/W suffix search that `CharSet = Auto` would otherwise do.                                                                       |
| `CallingConvention` | `CallingConvention` enum | `StdCall` (Win32 default), `Cdecl` (most C libraries), `ThisCall` (C++ member functions), `FastCall` (rare). Defaults to `Winapi` which maps to `StdCall` on Windows. |

### Full Example with EntryPoint and CallingConvention

```csharp
[DllImport("msvcrt.dll",
    EntryPoint = "qsort",
    CallingConvention = CallingConvention.Cdecl,
    SetLastError = false)]
internal static extern void QSort(
    IntPtr baseAddr,
    nuint numElements,
    nuint elementSize,
    IntPtr comparator);
```

______________________________________________________________________

## `[LibraryImport]` — Source-Generated P/Invoke (.NET 7+)

`[LibraryImport]` was introduced in .NET 7 as the modern replacement for `[DllImport]`. Instead of building a marshaling thunk via reflection at runtime, a Roslyn source generator emits the marshaling code at compile time. The result is:

- **No reflection at runtime** — the generated code is plain C# calling `unsafe` interop primitives directly
- **Full AOT compatibility** — works with native AOT publish where reflection-based marshaling is unavailable
- **Earlier error detection** — marshaling mismatches surface as compile errors, not runtime `MarshalDirectiveException`

The method must be declared `static partial` — the source generator fills in the body:

```csharp
using System.Runtime.InteropServices;
using System.Runtime.InteropServices.Marshalling;

internal static partial class NativeMethods
{
    [LibraryImport("user32", EntryPoint = "MessageBoxW",
        StringMarshalling = StringMarshalling.Utf16,
        SetLastError = true)]
    internal static partial int MessageBox(
        IntPtr hWnd,
        string text,
        string caption,
        int type);
}
```

### `[LibraryImport]` vs `[DllImport]` — When to Use Which

| Scenario                              | Recommendation                                                             |
| ------------------------------------- | -------------------------------------------------------------------------- |
| .NET 7+ project, no AOT               | Prefer `[LibraryImport]` — cleaner, compile-time safety                    |
| .NET 7+, native AOT target            | Use `[LibraryImport]` — `[DllImport]` reflection marshaling is unavailable |
| .NET 6 or older                       | Use `[DllImport]` — `[LibraryImport]` does not exist                       |
| COM interop                           | `[DllImport]` / `[ComImport]` — `[LibraryImport]` does not handle COM      |
| Custom marshaler (`ICustomMarshaler`) | `[DllImport]` — `[LibraryImport]` uses `[NativeMarshalling]` instead       |

### String Marshalling in `[LibraryImport]`

`[LibraryImport]` replaces `CharSet` with the `StringMarshalling` property:

| Value                      | Meaning                                                               |
| -------------------------- | --------------------------------------------------------------------- |
| `StringMarshalling.Utf16`  | Equivalent to `CharSet = Unicode`                                     |
| `StringMarshalling.Utf8`   | Marshals to UTF-8 `char*` — useful for Linux/macOS APIs               |
| `StringMarshalling.Custom` | Requires `StringMarshallingCustomType` pointing to a custom marshaler |

______________________________________________________________________

## Marshaling Basics

Marshaling is the process of converting between managed .NET types and the unmanaged representations expected by the native function. The CLR (or the source generator) performs marshaling automatically for common types.

### Type Mapping Reference

| Managed type       | Unmanaged type             | Notes                                                                     |
| ------------------ | -------------------------- | ------------------------------------------------------------------------- |
| `int`              | `int` (32-bit)             | Direct copy — no marshaling needed                                        |
| `long`             | `long` (64-bit)            | Direct copy                                                               |
| `bool`             | `BOOL` (32-bit int)        | Default on P/Invoke; use `[MarshalAs(UnmanagedType.Bool)]` to be explicit |
| `bool`             | `BYTE` (1 byte)            | Use `[MarshalAs(UnmanagedType.U1)]`                                       |
| `string`           | `LPCWSTR` (Unicode)        | When `CharSet = Unicode` or `StringMarshalling.Utf16`                     |
| `string`           | `LPCSTR` (ANSI)            | When `CharSet = Ansi`                                                     |
| `byte[]`           | `BYTE*`                    | Marshaled as `LPArray`; null-terminates only with `[MarshalAs]`           |
| `ref int`          | `int*`                     | In/out pointer                                                            |
| `out int`          | `int*`                     | Output pointer — value written by native code                             |
| `IntPtr` / `nint`  | `void*` / platform pointer | Same size as a native pointer                                             |
| struct (blittable) | same struct                | No copying needed — layout must match                                     |

### Blittable vs Non-Blittable Types

A **blittable** type has the same binary layout in managed and unmanaged memory — the marshaler can pass a pointer to the managed memory directly without copying. `int`, `long`, `float`, `double`, and single-field structs of those types are blittable. `bool`, `string`, and `char` are **non-blittable** — they must be converted, which allocates.

When performance matters, design P/Invoke signatures to use blittable types wherever possible.

______________________________________________________________________

## `[MarshalAs]` Attribute

`[MarshalAs]` overrides the default marshaling behavior for a field, parameter, or return value. Apply it to parameters and return values in method signatures, or to fields in structs.

```csharp
[DllImport("kernel32.dll", SetLastError = true)]
[return: MarshalAs(UnmanagedType.Bool)]
internal static extern bool CloseHandle(IntPtr handle);
```

### Key `UnmanagedType` Values

| Value        | Native type              | Typical use                                |
| ------------ | ------------------------ | ------------------------------------------ |
| `Bool`       | `BOOL` (4 bytes)         | Win32 boolean return values                |
| `U1`         | `unsigned char` (1 byte) | 1-byte boolean flags                       |
| `I4` / `U4`  | `int` / `unsigned int`   | Explicit 32-bit override                   |
| `LPStr`      | `char*` (ANSI)           | ANSI C string                              |
| `LPWStr`     | `wchar_t*` (UTF-16)      | Wide C string                              |
| `LPTStr`     | `TCHAR*` (platform)      | Platform-dependent string                  |
| `LPArray`    | pointer to array         | C-style array parameter                    |
| `ByValArray` | inline array in struct   | Fixed-size array embedded inside a struct  |
| `ByValTStr`  | inline string in struct  | Fixed-size string embedded inside a struct |

### Inline Array in Struct

```csharp
[StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
public struct WIN32_FIND_DATA
{
    public uint FileAttributes;
    public FILETIME CreationTime;
    public FILETIME LastAccessTime;
    public FILETIME LastWriteTime;
    public uint FileSizeHigh;
    public uint FileSizeLow;
    public uint Reserved0;
    public uint Reserved1;

    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 260)]
    public string FileName;

    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 14)]
    public string AlternateFileName;
}
```

`SizeConst` is the element count, not the byte count. For `ByValTStr` it counts characters including the null terminator.

______________________________________________________________________

## `[StructLayout]` — Controlling Struct Memory Layout

By default, the CLR may reorder or pad struct fields for optimal managed performance. When passing a struct to native code, the layout must match exactly what the native code expects. `[StructLayout]` controls this.

```csharp
[StructLayout(LayoutKind.Sequential, Pack = 1)]
public struct POINT
{
    public int X;
    public int Y;
}

[StructLayout(LayoutKind.Sequential)]
public struct RECT
{
    public int Left;
    public int Top;
    public int Right;
    public int Bottom;
}
```

### `LayoutKind` Values

| Value        | Meaning                                                                                                                              |
| ------------ | ------------------------------------------------------------------------------------------------------------------------------------ |
| `Sequential` | Fields laid out in declaration order, with the specified `Pack` alignment. Mirrors a C struct. **Use this for all interop structs.** |
| `Explicit`   | Each field carries a `[FieldOffset(n)]` specifying its byte offset. Use for C unions or overlapping fields.                          |
| `Auto`       | CLR chooses layout for optimal performance. **Never use for interop — layout is undefined.**                                         |

### `Pack` Parameter

`Pack` sets the alignment boundary in bytes. Common values:

| `Pack` | Meaning                                |
| ------ | -------------------------------------- |
| `0`    | Platform default (usually 8 on 64-bit) |
| `1`    | No padding — fields are tightly packed |
| `4`    | 4-byte aligned                         |
| `8`    | 8-byte aligned                         |

Match `Pack` to what the native library was compiled with. Mismatched packing is a common source of hard-to-debug data corruption.

### Explicit Layout (Union)

```csharp
// C equivalent:
// union VARIANT_DATA { int i; float f; };
[StructLayout(LayoutKind.Explicit)]
public struct VariantData
{
    [FieldOffset(0)] public int IntValue;
    [FieldOffset(0)] public float FloatValue;   // Overlaps IntValue
}
```

______________________________________________________________________

## Passing Callbacks to Native Code

Native APIs frequently accept function pointers — comparators, event handlers, enumeration callbacks. C# provides two approaches.

### Delegate with `[UnmanagedFunctionPointer]` (Classic)

```csharp
// Win32: BOOL CALLBACK EnumWindowsProc(HWND hwnd, LPARAM lParam)
[UnmanagedFunctionPointer(CallingConvention.StdCall)]
private delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);

[DllImport("user32.dll")]
private static extern bool EnumWindows(EnumWindowsProc enumProc, IntPtr lParam);

// Usage
private static bool WindowCallback(IntPtr hWnd, IntPtr lParam)
{
    Console.WriteLine($"Window: 0x{hWnd:X}");
    return true; // continue enumeration
}

public static void ListAllWindows()
{
    // CRITICAL: keep the delegate alive for the duration of the native call.
    // Store it in a field if the native code can invoke it after this method returns.
    EnumWindowsProc callback = WindowCallback;
    EnumWindows(callback, IntPtr.Zero);
}
```

### `delegate*` — C# 9 Unmanaged Function Pointers

C# 9 introduced `delegate*<TParams, TReturn>` — a type-safe, zero-overhead function pointer that maps directly to a native function pointer. Use this in `unsafe` contexts for maximum performance:

```csharp
[DllImport("msvcrt.dll", CallingConvention = CallingConvention.Cdecl)]
private static extern unsafe void QSort(
    void* baseAddr,
    nuint numElements,
    nuint elementSize,
    delegate* unmanaged[Cdecl]<void*, void*, int> comparator);

private static unsafe int CompareInts(void* a, void* b)
    => *(int*)a - *(int*)b;

public static unsafe void SortArray(int[] data)
{
    fixed (int* ptr = data)
    {
        QSort(ptr, (nuint)data.Length, (nuint)sizeof(int), &CompareInts);
    }
}
```

`delegate* unmanaged[Cdecl]<void*, void*, int>` specifies the calling convention inline. Other options: `[Stdcall]`, `[Thiscall]`, `[Fastcall]`, `[SuppressGCTransition]`.

### Lifetime Management — Keep the Delegate Alive

The GC does not know that native code holds a reference to a managed delegate. If no managed code holds a reference to the delegate object, the GC can collect it and the native function pointer becomes a dangling pointer.

```csharp
// DANGEROUS — delegate may be collected before native code calls it
public void RegisterBadCallback()
{
    NativeLib.SetCallback(new MyCallback(OnNativeEvent)); // GC can collect this
}

// SAFE — field keeps the delegate alive
private MyCallback _callbackRef;

public void RegisterGoodCallback()
{
    _callbackRef = new MyCallback(OnNativeEvent);
    NativeLib.SetCallback(_callbackRef);
}
```

If the native library can invoke the callback on a background thread or at any point after registration, hold the delegate reference in a field with at least the lifetime of the native object. Use `GCHandle.Alloc(callback, GCHandleType.Normal)` for explicit lifetime control when the owning object lifetime is unclear.

______________________________________________________________________

## COM Interop

COM (Component Object Model) is Windows' binary interface standard. .NET provides a managed wrapper layer around COM objects via Runtime Callable Wrappers (RCW).

### Importing a COM Interface

Use `[ComImport]`, `[Guid]`, and `[InterfaceType]` to declare a COM interface that managed code can call:

```csharp
using System.Runtime.InteropServices;

[ComImport]
[Guid("00000001-0000-0000-C000-000000000046")]
[InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IClassFactory
{
    void CreateInstance(
        [MarshalAs(UnmanagedType.IUnknown)] object? pUnkOuter,
        ref Guid riid,
        [MarshalAs(UnmanagedType.IUnknown)] out object ppvObject);

    void LockServer([MarshalAs(UnmanagedType.Bool)] bool fLock);
}
```

The GUID must match the IID registered in the Windows registry. `InterfaceIsIUnknown` means the vtable starts with `QueryInterface`, `AddRef`, `Release` — standard for most COM interfaces. Use `InterfaceIsIDispatch` for late-binding dispatch interfaces.

### Runtime Callable Wrapper (RCW)

When you obtain a COM object (via `Type.GetTypeFromProgID`, `Activator.CreateInstance`, or a method returning `object`), the CLR automatically creates an RCW. The RCW:

- Holds one managed reference regardless of how many managed variables point to the COM object
- Translates `AddRef`/`Release` calls so the COM reference count stays synchronized with the managed reference count
- Is finalized by the GC, which calls `Release` on the underlying COM object

```csharp
// Get a running Excel instance via COM
Type? excelType = Type.GetTypeFromProgID("Excel.Application");
if (excelType is not null)
{
    dynamic excel = Activator.CreateInstance(excelType)!;
    excel.Visible = true;
    // ...
    Marshal.ReleaseComObject(excel);
}
```

### Explicit COM Release

The GC finalizer calls `Release` eventually, but for deterministic resource cleanup — especially when the COM server holds file handles or other resources — call `Marshal.ReleaseComObject()` explicitly:

```csharp
object comObj = GetComObject();
try
{
    // Use comObj
}
finally
{
    // Decrements the RCW's reference count by one.
    // When the count reaches zero, the underlying COM Release() is called.
    int remaining = Marshal.ReleaseComObject(comObj);
}
```

To unconditionally release regardless of the count, use `Marshal.FinalReleaseComObject(comObj)`. Be careful — after final release, any remaining managed references point to a dead RCW and will throw `InvalidComObjectException`.

### Getting a Running COM Server

```csharp
// Get the currently running Word instance
object wordApp = Marshal.GetActiveObject("Word.Application");
```

`Marshal.GetActiveObject` throws `COMException` if no instance is running. It is equivalent to the Win32 `GetActiveObject` API via the Running Object Table (ROT).

### `[ClassInterface]` for Exposing .NET Types to COM

To expose a .NET class as a COM server (so COM clients can call into managed code), apply `[ClassInterface]`:

```csharp
[ClassInterface(ClassInterfaceType.AutoDual)]
[ComVisible(true)]
public class ManagedComServer
{
    public string Greet(string name) => $"Hello, {name}!";
}
```

Register the assembly with `regasm.exe /tlb` or the `ComRegisterFunction` attribute for self-registration.

______________________________________________________________________

## Native AOT Constraints

Native AOT compiles a .NET application to a fully self-contained native binary with no JIT. Reflection-based marshaling is not available at runtime — all marshaling must be resolved at compile time.

| Feature                                  | Native AOT                             | Notes                                                                |
| ---------------------------------------- | -------------------------------------- | -------------------------------------------------------------------- |
| `[LibraryImport]`                        | Fully supported                        | Preferred approach — all marshaling generated at build time          |
| `[DllImport]` (blittable types)          | Supported                              | No marshaling needed, so no reflection required                      |
| `[DllImport]` with `SetLastError = true` | Supported                              | Does not require reflection                                          |
| `[DllImport]` with non-blittable types   | Limited                                | Custom marshaling via `[NativeMarshalling]` or refactor to blittable |
| COM interop (`[ComImport]`)              | Not supported                          | COM requires runtime type lookup — incompatible with AOT             |
| `Marshal.GetActiveObject()`              | Not supported                          | COM ROT access — unavailable in AOT                                  |
| `ICustomMarshaler`                       | Not supported                          | Reflection-based — use `[NativeMarshalling]` source-gen equivalent   |
| Delegate marshaling (unmanaged callback) | Supported via `[UnmanagedCallersOnly]` | Mark the callback method with `[UnmanagedCallersOnly]`               |

For native AOT, annotate callback methods with `[UnmanagedCallersOnly]` instead of using a delegate:

```csharp
// Native AOT-compatible callback
[UnmanagedCallersOnly(CallConvs = new[] { typeof(CallConvStdcall) })]
private static bool EnumWindowsCallback(IntPtr hWnd, IntPtr lParam)
{
    Console.WriteLine($"Window: 0x{hWnd:X}");
    return true;
}

// Pass as a function pointer — no delegate allocation
unsafe
{
    EnumWindows(&EnumWindowsCallback, IntPtr.Zero);
}
```

______________________________________________________________________

## Common Patterns

### Win32 Error Handling

```csharp
[DllImport("kernel32.dll", SetLastError = true)]
private static extern bool DeleteFile([MarshalAs(UnmanagedType.LPWStr)] string path);

public static void DeleteFileOrThrow(string path)
{
    if (!DeleteFile(path))
    {
        // Marshal.GetLastWin32Error() MUST be called immediately after the
        // P/Invoke call returns — before any other managed code runs.
        int error = Marshal.GetLastWin32Error();
        throw new System.ComponentModel.Win32Exception(error);
    }
}
```

### HRESULT Error Handling

COM methods return `int` HRESULTs. Use `Marshal.ThrowExceptionForHR()` to convert a failing HRESULT to the corresponding managed exception:

```csharp
[DllImport("ole32.dll")]
private static extern int CoInitializeEx(IntPtr pvReserved, uint dwCoInit);

public static void InitializeCom()
{
    const uint COINIT_APARTMENTTHREADED = 0x2;
    int hr = CoInitializeEx(IntPtr.Zero, COINIT_APARTMENTTHREADED);

    // S_FALSE (1) means already initialized — not an error
    if (hr != 0 && hr != 1)
        Marshal.ThrowExceptionForHR(hr);
}
```

### Pinning Managed Objects with `GCHandle`

When you need to pass a pointer to a managed object to native code that will read it asynchronously (after the P/Invoke call returns), you must **pin** the object to prevent the GC from moving it:

```csharp
public static void PinAndPass(byte[] data)
{
    GCHandle handle = GCHandle.Alloc(data, GCHandleType.Pinned);
    try
    {
        IntPtr ptr = handle.AddrOfPinnedObject();
        NativeLib.ProcessAsync(ptr, data.Length);
        // Do not free the handle until native code is done with ptr
    }
    finally
    {
        // Free in a finally block so the GC can move the object again.
        // Only call Free() after native code has finished using the pointer.
        handle.Free();
    }
}
```

`GCHandleType.Pinned` works only with blittable types. For non-blittable types, use `GCHandleType.Normal` to prevent collection without pinning, then marshal to a separate native buffer.

### `SafeHandle` for Resource Cleanup

`SafeHandle` is the recommended pattern for wrapping native handles (file handles, registry keys, window handles). It guarantees `CloseHandle` (or equivalent) is called even if the managed code throws:

```csharp
internal sealed class SafeFileHandle : SafeHandle
{
    private SafeFileHandle() : base(IntPtr.Zero, ownsHandle: true) { }

    public override bool IsInvalid => handle == IntPtr.Zero || handle == new IntPtr(-1);

    protected override bool ReleaseHandle()
    {
        return NativeMethods.CloseHandle(handle);
    }
}

internal static class NativeMethods
{
    [DllImport("kernel32.dll", SetLastError = true)]
    internal static extern SafeFileHandle CreateFile(
        [MarshalAs(UnmanagedType.LPWStr)] string fileName,
        uint desiredAccess,
        uint shareMode,
        IntPtr securityAttributes,
        uint creationDisposition,
        uint flagsAndAttributes,
        IntPtr templateFile);

    [DllImport("kernel32.dll", SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    internal static extern bool CloseHandle(IntPtr handle);
}
```

The BCL ships ready-to-use `SafeHandle` subclasses in `Microsoft.Win32.SafeHandles`: `SafeFileHandle`, `SafeRegistryHandle`, `SafeWaitHandle`, and others. Prefer those before writing your own.

______________________________________________________________________

## Quick Reference

### Attribute Cheat Sheet

| Attribute                               | Purpose                                                               |
| --------------------------------------- | --------------------------------------------------------------------- |
| `[DllImport("lib")]`                    | Declare a P/Invoke method (any .NET version)                          |
| `[LibraryImport("lib")]`                | Declare a source-generated P/Invoke method (.NET 7+)                  |
| `[MarshalAs(UnmanagedType.X)]`          | Override marshaling for a parameter, return value, or struct field    |
| `[StructLayout(LayoutKind.Sequential)]` | Fix struct layout to match native memory layout                       |
| `[FieldOffset(n)]`                      | Set byte offset for a field inside `LayoutKind.Explicit` struct       |
| `[UnmanagedFunctionPointer(conv)]`      | Declare a delegate type that maps to a native function pointer        |
| `[UnmanagedCallersOnly]`                | Mark a static method as directly callable from native code (AOT-safe) |
| `[ComImport]`                           | Declare a COM interface                                               |
| `[Guid("...")]`                         | Attach an IID/CLSID to a COM type                                     |
| `[InterfaceType(ComInterfaceType.X)]`   | Specify COM interface vtable shape                                    |

### `Marshal` Class Quick Reference

| Method                              | Purpose                                                             |
| ----------------------------------- | ------------------------------------------------------------------- |
| `Marshal.GetLastWin32Error()`       | Read Win32 error code saved after `SetLastError = true` P/Invoke    |
| `Marshal.ThrowExceptionForHR(hr)`   | Convert an HRESULT failure to a managed exception                   |
| `Marshal.ReleaseComObject(o)`       | Decrement RCW reference count and release underlying COM object     |
| `Marshal.FinalReleaseComObject(o)`  | Unconditional COM release — invalidates all managed references      |
| `Marshal.GetActiveObject("ProgID")` | Get a running COM server from the Running Object Table              |
| `Marshal.PtrToStringUni(ptr)`       | Convert a `LPWSTR` to a managed `string`                            |
| `Marshal.StringToHGlobalUni(s)`     | Allocate an unmanaged Unicode string copy (free with `FreeHGlobal`) |
| `Marshal.FreeHGlobal(ptr)`          | Free memory allocated with `StringToHGlobalUni` / `AllocHGlobal`    |

______________________________________________________________________

## See Also

- `CSHARP_UNSAFE_CODE_GUIDE.md` — pointers, `fixed`, `stackalloc`, and function pointers in unsafe contexts
- `CSHARP_SPAN_MEMORY_GUIDE.md` — `Span<T>` and `Memory<T>` for safe high-performance buffer work
- `CSHARP_ATTRIBUTES_REFLECTION_GUIDE.md` — attribute syntax, custom attributes, and reflection APIs
- `CSHARP_SOURCE_GENERATORS_GUIDE.md` — source generator infrastructure used by `[LibraryImport]`
