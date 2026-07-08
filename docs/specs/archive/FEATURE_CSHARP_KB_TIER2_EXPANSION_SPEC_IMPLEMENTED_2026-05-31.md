# FEATURE: C# Knowledge Base Tier-2 Expansion

**Status**: In Progress
**Priority**: Medium
**Estimated**: ~8h
**Created**: 2026-05-31
**Branch**: `feature/csharp-kb-tier2`

---

## Overview

The C# KB has 10 foundational articles (PR #231, merged 2026-05-31). Research against https://learn.microsoft.com/en-us/dotnet/csharp/ identified 10 entirely absent topic domains and significant C# 12/13/14 feature gaps in existing articles.

**This spec adds 10 new articles and updates 5 existing ones (total KB: 212 → 222).**

---

## New Articles (10) — all in `docs/articles/csharp/`

### HIGH Priority

| # | Filename | Scope | Versions |
|---|----------|-------|----------|
| 1 | `CSHARP_NULLABLE_REFERENCE_TYPES_GUIDE.md` | Nullable context, annotations, null-state flow analysis, null-forgiving `!`, nullable analysis attributes (`[NotNullWhen]`, `[MaybeNull]`, `[MemberNotNull]`, etc.), migration, pitfalls | C# 8–12 |
| 2 | `CSHARP_EXTENSION_METHODS_GUIDE.md` | Classic `this`-parameter syntax, binding priority, ref extensions on structs, C# 14 `extension` blocks (properties, static, operators) | C# 3, C# 14 |
| 3 | `CSHARP_SPAN_MEMORY_GUIDE.md` | `Span<T>`/`ReadOnlySpan<T>`/`Memory<T>`/`ReadOnlyMemory<T>`, ref struct rules, ref fields, `MemoryMarshal`, `stackalloc`, C# 13 `allows ref struct`, C# 14 implicit span conversions | C# 7.2–14 |
| 4 | `CSHARP_ATTRIBUTES_REFLECTION_GUIDE.md` | Attribute syntax/targets, custom attributes, `AttributeUsage`, reflection APIs, caller info attributes, `[Experimental]` (C# 12), `[OverloadResolutionPriority]` (C# 13) | All versions |

### MEDIUM Priority

| # | Filename | Scope | Versions |
|---|----------|-------|----------|
| 5 | `CSHARP_ASYNC_STREAMS_GUIDE.md` | `IAsyncEnumerable<T>`, `await foreach`, `[EnumeratorCancellation]`, `WithCancellation()`, `IAsyncDisposable`, vs sync iterators, C# 13 ref locals in iterators | C# 8, C# 13 |
| 6 | `CSHARP_OPERATOR_OVERLOADING_GUIDE.md` | `operator` keyword, pairing rules, `implicit`/`explicit` conversions, C# 14 compound assignment (`operator +=`), C# 14 instance `++`/`--` | C# 1, C# 14 |
| 7 | `CSHARP_SOURCE_GENERATORS_GUIDE.md` | `IIncrementalGenerator`, syntax/semantic model, output registration, practical examples, Roslyn analyzer basics, interceptors (C# 12) | C# 9, .NET 6, C# 12 |
| 8 | `CSHARP_UNSAFE_CODE_GUIDE.md` | `unsafe` context, pointer types/arithmetic, `fixed` statement, fixed-size buffers, `stackalloc`, function pointers (`delegate*<T>`), calling conventions | C# 1, C# 9 |

### LOW Priority

| # | Filename | Scope | Versions |
|---|----------|-------|----------|
| 9 | `CSHARP_INTEROP_GUIDE.md` | P/Invoke (`[DllImport]`), `[LibraryImport]` (.NET 7+), marshaling, COM interop (RCW), native AOT constraints | C# 1, .NET 7 |
| 10 | `CSHARP_EXPRESSION_TREES_GUIDE.md` | `Expression<TDelegate>`, tree node types, building trees, `ExpressionVisitor`, compiling/executing, limitations, EF Core use cases | C# 3 |

---

## Existing Articles to Update (5)

| File | Additions |
|------|-----------|
| `CSHARP_MODERN_FEATURES_GUIDE.md` | C# 12: `ref readonly` params, inline arrays (`[InlineArray]`), alias any type; C# 13: `field` keyword (preview), `System.Threading.Lock`, `\e` escape, `params` Span/IEnumerable; C# 14: `field` (final), null-conditional assignment, `nameof` unbound generics |
| `CSHARP_OOP_GUIDE.md` | C# 12 primary constructors on non-record class/struct; partial properties/constructors/events (C# 13/14); `field` keyword in property accessors |
| `CSHARP_GENERICS_COLLECTIONS_GUIDE.md` | C# 13 `params` Span<T>/IEnumerable<T>/interface; `allows ref struct` anti-constraint; generic math/static abstract interface members (C# 11) |
| `CSHARP_DELEGATES_EVENTS_LAMBDAS.md` | C# 12 optional lambda parameters; C# 13 method group natural type improvements |
| `CSHARP_STRING_HANDLING_GUIDE.md` | C# 13 `\e` escape sequence |

---

## Registration

### `docs/articles/INDEX.md`
- Add 10 rows after line 255 (after last C# article row)
- Update stats: Best Practices 118 → **128**, Total 212 → **222**

### `docs/CONTENT_MAP.md`
- Add 10 rows to **🔷 C# Language Reference** section (after line 378)
- Update count: `all 212 articles` → `all 222 articles`

---

## Validation

```powershell
(Get-ChildItem docs/articles/csharp/).Count  # Expect 20
python -X utf8 .github/scripts/validate-knowledge-references.py  # Expect 0 missing
```
