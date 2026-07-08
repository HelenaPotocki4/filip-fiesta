# FEATURE: C# Language Knowledge Base — Foundational Tier

**Status**: Implemented
**Priority**: Medium
**Estimated**: ~6h
**Created**: 2026-05-31
**Branch**: `feature/csharp-knowledge-base`

---

## Overview

The KB has comprehensive Python (19 articles) and AL (68 articles) coverage but zero C# articles. C# is directly adjacent to the AL/BC developer context — shared .NET runtime, similar type system, common patterns for Azure Functions, .NET libraries, and tooling. This spec adds 10 foundational C# language-reference articles mirroring the Python Tier 1 expansion.

---

## Articles to Create

| # | Filename | Topic | Category |
|---|----------|-------|----------|
| 1 | `CSHARP_LANGUAGE_FUNDAMENTALS.md` | Value vs reference types, null, operators, control flow, `is`/`as`, pattern matching in `if`/`switch` | Best Practices |
| 2 | `CSHARP_OOP_GUIDE.md` | Classes/structs/records/interfaces, access modifiers, properties/indexers, inheritance, abstract/sealed/virtual/override | Best Practices |
| 3 | `CSHARP_GENERICS_COLLECTIONS_GUIDE.md` | Generic type parameters + constraints; List/Dictionary/HashSet/Queue/Stack; IEnumerable/ICollection; iteration patterns | Best Practices |
| 4 | `CSHARP_LINQ_GUIDE.md` | Query vs method syntax, deferred execution, Select/Where/GroupBy/Join/Aggregate; LINQ to Objects only | Best Practices |
| 5 | `CSHARP_ASYNC_AWAIT_GUIDE.md` | Task/ValueTask, async/await, CancellationToken, ConfigureAwait, Task.WhenAll/WhenAny, common pitfalls | Best Practices |
| 6 | `CSHARP_EXCEPTIONS_GUIDE.md` | try/catch/finally, exception hierarchy, custom exceptions, exception filters (`when`), `using` statement | Best Practices |
| 7 | `CSHARP_IO_SERIALIZATION_GUIDE.md` | File/StreamReader/Writer, System.Text.Json (JsonSerializer, JsonDocument, JsonNode), encoding | Best Practices |
| 8 | `CSHARP_DELEGATES_EVENTS_LAMBDAS.md` | Action/Func/Predicate, delegate declaration, multicast, events + EventHandler<T>, lambda expressions | Best Practices |
| 9 | `CSHARP_STRING_HANDLING_GUIDE.md` | string vs StringBuilder, $"" interpolation, string methods, formatting, Regex, verbatim literals | Best Practices |
| 10 | `CSHARP_MODERN_FEATURES_GUIDE.md` | Records, init-only setters, nullable reference types, switch expressions, primary constructors (C# 12), required members | Best Practices |

---

## Constraints & Boundaries

1. **Article 4 (LINQ)** — LINQ to Objects only; no EF Core / database LINQ (separate concern).
2. **Article 3 (Collections)** — covers how to use collections; selection rationale inline; no separate "when to choose" article needed.
3. **Article 8 (Delegates/Events)** — language-level feature only; no WPF/WinForms/MAUI event model specifics.
4. **Article 9 (Strings)** — `Span<char>` brief mention for perf context only; focus on everyday string operations.
5. **Article 10 (Modern Features)** — covers C# 8–12; note minimum .NET version where relevant; no .NET Framework–only behavior.

---

## Registration

### `docs/articles/INDEX.md`
- Add all 10 rows to **Best Practices** section
- Update stats: Best Practices 101 → 111, Total 195 → 205
- Row format: `| C#: <Topic Title> | C#, .NET, <tags> | 2026-05-31 | [CSHARP_FILENAME.md](csharp/CSHARP_FILENAME.md) |`

### `docs/CONTENT_MAP.md`
- Add new section `## 🔷 C# Language Reference` between the last Python article row and the `## 💡 Teachable Moments` heading
- Table format: double-link style matching the Python section
- Update `Last Updated` date and article count (195 → 205)

### `docs/specs/pending/INDEX.md`
- Add Medium Priority row, Status: `Planned`
- Remove/annotate the Low Priority C# placeholder row

---

## Validation

```powershell
# Expect 10 C# articles
(Get-ChildItem docs/articles/csharp/CSHARP_*.md).Count

# Expect 0 missing references
python -X utf8 .github/scripts/validate-knowledge-references.py

# Expect warnings-only (3 pre-existing)
python -X utf8 .github/scripts/validate-template-config.py
```
