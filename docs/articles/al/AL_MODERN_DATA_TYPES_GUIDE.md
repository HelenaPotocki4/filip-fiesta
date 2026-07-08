# AL Modern Data Types Guide

**Category**: Best Practice
**Doc Type**: AL Language
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: AL Language, Business Central, TextBuilder, Dictionary, List, Media, MediaSet, NumberSequence, Performance, Modern AL

______________________________________________________________________

## Overview

Five modern AL data types replace older workarounds that are slower, harder to read, or have extension limitations. Apply these when writing new AL code or refactoring old patterns.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Legacy patterns — string `+=` concatenation in loops, temp tables for in-memory sets, Option fields, Blob for images, and custom number generation with row locks — are either slow, non-extensible, or unnecessarily complex compared to the modern equivalents.

### When Does This Problem Occur?

- Performance-sensitive code that builds strings in loops
- New field or table design decisions (Option vs Enum)
- Sequential number generation under concurrent load
- In-memory collection management without needing DB filters
- Image storage on records

### Impact

- String `+=` in loops is O(n²) due to repeated string copying — causes measurable slowdown with hundreds of iterations
- Option fields block third-party extensions from adding new values
- Custom counter tables with `LockTable()` create lock contention bottlenecks under concurrent load
- Blob fields for images require manual stream handling with no automatic thumbnailing

______________________________________________________________________

## Solution

### Approach

Identify which legacy pattern is in use and apply the corresponding modern replacement. Each of the five patterns below is a drop-in improvement with no architectural restructuring required.

### Implementation Steps

1. **TextBuilder** — replace any string `+=` concatenation, especially in loops.
1. **Dictionary of [K, V]** — replace temp tables used only as key-value caches.
1. **List of [T]** — replace temp tables used only as ordered collections.
1. **Enum** — replace all new Option fields; refactor existing Options where extensibility is needed.
1. **NumberSequence** — replace custom counter-table patterns where gap-free numbering is not required.

### Key Points

- Use TextBuilder for 5 or more concatenations, or any concatenation in a loop
- Always check `ContainsKey` before calling `Dictionary.Get()` — `Get()` on a missing key throws a runtime error
- Use List of [T] instead of a temp table when you only need ordered storage without filters, sorts, or field-level record access
- Temp tables remain the correct choice when you need `SetFilter`, `SetRange`, `FindSet`, or AL record operations
- NumberSequence allows gaps — do NOT use it when regulatory or audit requirements mandate gap-free numbering (use standard No. Series instead)
- Prefer `Media` for single images and `MediaSet` for multiple images; never use Blob for image storage in new code

______________________________________________________________________

## Examples

### Example 1: TextBuilder — Replacing String Concatenation

**Context**: A report body is assembled by concatenating one line per record in a loop. Using `+=` on large strings is O(n²) due to string copying.

```al
var
    TB: TextBuilder;
    Result: Text;
begin
    TB.Append('Hello');
    TB.Append(', ');
    TB.AppendLine('World');          // Appends text + newline
    TB.Append(Format(Rec."No."));
    Result := TB.ToText();
end;
```

**Explanation**: `TextBuilder` is O(n) — each append writes to an internal buffer without copying the accumulated string. `AppendLine` adds the text followed by a newline. `ToText()` produces the final string once. Use this for any loop that builds a string and for XML/JSON/CSV construction.

### Example 2: Dictionary of [K, V] — O(1) Key-Value Lookup Cache

**Context**: A loop over Sales Lines looks up item prices. Without a cache, each iteration hits the database. With a Dictionary, the DB is queried once per item and results are reused.

```al
var
    ItemCache: Dictionary of [Code[20], Decimal];
    ItemNo: Code[20];
    Price: Decimal;
begin
    // Safe lookup pattern — always check ContainsKey first
    if ItemCache.ContainsKey(ItemNo) then
        Price := ItemCache.Get(ItemNo)
    else begin
        // Fetch from DB and populate cache
        ItemCache.Add(ItemNo, Price);
    end;

    // Iterate all cached entries
    foreach ItemNo in ItemCache.Keys() do
        Price := ItemCache.Get(ItemNo);
end;
```

**Explanation**: `ContainsKey` must precede `Get` — calling `Get` on a missing key throws a runtime error with no recovery path. Dictionaries are in-memory only; they do not survive the procedure scope unless stored in a global or passed by reference.

### Example 3: List of [T] — Ordered In-Memory Collections

**Context**: A set of posting dates is collected, then iterated. No filtering or sorting by field is needed — only ordered traversal.

```al
var
    PostingDates: List of [Date];
    D: Date;
begin
    PostingDates.Add(WorkDate());
    PostingDates.Add(WorkDate() + 1);

    foreach D in PostingDates do
        ProcessDate(D);

    // Contains, Remove, Count
    if PostingDates.Contains(WorkDate()) then
        PostingDates.Remove(WorkDate());

    Message('Count: %1', PostingDates.Count());
end;
```

**Explanation**: Lists preserve insertion order and support `Contains`, `Remove`, and `Count`. When you need `SetFilter`, `SetRange`, or `FindSet` semantics, a temp table is the correct choice instead.

### Example 4: Enum vs Option — Always Prefer Enum for New Development

**Context**: A table field stores a shipping method. Option fields cannot be extended by other apps; Enum fields can.

```al
// BAD — Option field is not extensible by other extensions
field(50100; "Shipping Method"; Option)
{
    OptionMembers = Standard,Express,Overnight;
    OptionCaption = 'Standard,Express,Overnight';
}

// GOOD — Enum can be extended by enumextension from any app
field(50100; "Shipping Method"; Enum "Shipping Method")
{
    Caption = 'Shipping Method';
}
```

**Explanation**: An `enumextension` in a third-party app can add `Overnight2` or `SameDay` to the enum without modifying the base app. An Option field is permanently closed — there is no extension mechanism.

### Example 5: NumberSequence — Non-Blocking Sequential Numbers

**Context**: A high-volume bulk insert creates order records. Using a No. Series counter table causes row-lock contention under concurrent load. NumberSequence generates unique sequential integers without locking.

```al
var
    NextNo: BigInteger;
begin
    // Create sequence if it doesn't exist (safe to call repeatedly — idempotent)
    if not NumberSequence.Exists('MyApp_OrderSeq') then
        NumberSequence.Insert('MyApp_OrderSeq', 1000, 1, true);  // start=1000, step=1, cyclic=true

    // Returns next value; creates sequence automatically if it doesn't exist
    NextNo := NumberSequence.Next('MyApp_OrderSeq', 1);
end;
```

**Explanation**: `NumberSequence.Next` is non-blocking — the database sequence object does not hold row locks. Gaps are possible (a rolled-back transaction consumes a sequence value). Use this only when gap-free numbering is not a regulatory requirement. For audit-trail or legal numbering, use the standard No. Series codeunit instead.

### Example 6: Media and MediaSet vs Blob for Images

**Context**: A product table stores product images.

```al
// GOOD — single image
field(50110; "Product Image"; Media)
{
    Caption = 'Product Image';
}

// GOOD — multiple images (gallery)
field(50111; "Product Images"; MediaSet)
{
    Caption = 'Product Images';
}

// BAD — requires manual stream handling; no thumbnail generation
field(50112; "Product Image Blob"; Blob)
{
    Caption = 'Product Image';
}
```

**Explanation**: `Media` and `MediaSet` fields generate server-side thumbnails automatically, are cached on the client, and render in BC pages without custom stream code. `Blob` fields for images require manual `InStream`/`OutStream` handling and produce no thumbnails.

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- Use TextBuilder: any loop building a string; report body assembly; XML/JSON/CSV construction
- Use Dictionary: caching DB lookups in a loop; grouping or aggregation without temp table overhead
- Use List: collecting IDs, dates, or codes to process; passing ordered collections between procedures
- Use Enum: any field that holds a set of named values — replaces Option on all new fields
- Use NumberSequence: bulk insert scenarios where No. Series locking is a measured bottleneck

### When NOT to Apply This Knowledge

- Don't use List instead of a temp table when you need `SetFilter`, `SetRange`, `FindSet`, or field-level record operations
- Don't use NumberSequence when regulatory or audit requirements mandate gap-free numbering
- Don't use Media/MediaSet when the stored content is not an image (use Blob for arbitrary binary data)

______________________________________________________________________

## Related Knowledge

- `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md` — enum + interface pattern for polymorphism
- `AL_PERFORMANCE_TABLE_EXTENSION_SQL.md` — data type design affects query join cost
- `AL_LOCKING_PATTERNS.md` — NumberSequence vs LockTable for serial number generation

______________________________________________________________________

## References

- Microsoft Learn: "TextBuilder Data Type" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/textbuilder/textbuilder-data-type
- Microsoft Learn: "Dictionary Data Type" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/dictionary/dictionary-data-type
- Microsoft Learn: "NumberSequence Data Type" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/numbersequence/numbersequence-data-type
