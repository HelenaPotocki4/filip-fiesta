# AL Collections — Advanced Guide

**Category**: ⭐ Best Practices
**Doc Type**: AL Language
**Tags**: AL Language, Business Central, List, Dictionary, Array, Collections, iteration, generic types, performance, nested collections
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Full operation reference for AL's `List of [T]`, `Dictionary of [K,V]`, and fixed `Array`. For the *selection rationale* (when to choose each type over legacy patterns), see [AL Modern Data Types Guide](AL_MODERN_DATA_TYPES_GUIDE.md).

______________________________________________________________________

## List of [T]

`List of [T]` is a strongly typed, ordered, dynamic collection. **1-based index.**

### Declaration

```al
var
    Names: List of [Text];
    EntryNos: List of [Integer];
    Records: List of [Record Customer];
```

### Full Method Reference

```al
// Add
List.Add(Value: T)                          // append at end
List.AddRange(Values: List of [T])          // append entire other list
List.Insert(Index: Integer; Value: T)       // insert at 1-based position

// Read
List.Get(Index: Integer; var Value: T)      // get by 1-based index (by ref)
List.Count(): Integer                       // number of elements
List.Contains(Value: T): Boolean            // membership test
List.IndexOf(Value: T): Integer             // 1-based index, or 0 if not found
List.LastIndexOf(Value: T): Integer         // last occurrence, or 0

// Modify
List.Set(Index: Integer; Value: T)          // replace by 1-based index
List.Remove(Value: T): Boolean              // remove first occurrence by value
List.RemoveAt(Index: Integer)               // remove by 1-based index
List.RemoveRange(Index: Integer; Count: Integer)  // remove range

// Slice
List.GetRange(Index: Integer; Count: Integer; var SubList: List of [T])

// Convert
List.ToArray(): Array                       // to fixed array
```

### Iteration Patterns

```al
var
    Names: List of [Text];
    Name: Text;
    i: Integer;
begin
    // foreach — preferred; read-only during iteration
    foreach Name in Names do
        Process(Name);

    // for loop — use when you need the index or modify during iteration
    for i := 1 to Names.Count() do begin
        Names.Get(i, Name);
        if ShouldProcess(Name) then
            ProcessWithIndex(i, Name);
    end;
end;
```

> **Do not add or remove elements during a `foreach` loop** — this causes a runtime error.

### Copying a List

```al
var
    Source: List of [Text];
    Copy: List of [Text];
begin
    Source.AddRange(OtherList);   // Copy.AddRange(Source) creates a shallow copy
    Copy.AddRange(Source);
end;
```

`List` is a **reference type** — assignment copies the reference, not the elements. Use `AddRange` to create an independent copy.

______________________________________________________________________

## Dictionary of [K,V]

`Dictionary of [K,V]` is an unordered key-value store optimized for O(1) lookup. Keys must be unique.

### Declaration

```al
var
    PriceMap: Dictionary of [Code[20], Decimal];
    CountByType: Dictionary of [Text, Integer];
```

### Full Method Reference

```al
// Write
Dict.Add(Key: K; Value: V)                  // add; error if key already exists
Dict.Set(Key: K; Value: V)                  // add or replace

// Read
Dict.Get(Key: K; var Value: V): Boolean     // returns false if missing (safe)
Dict.ContainsKey(Key: K): Boolean           // check before Get
Dict.Count(): Integer

// Remove
Dict.Remove(Key: K): Boolean                // true if key existed

// Enumerate
Dict.Keys(): List of [K]                    // all keys
Dict.Values(): List of [V]                  // all values
```

### Safe Lookup Pattern

```al
// Safe — always check before Get
if not PriceMap.ContainsKey(ItemNo) then
    PriceMap.Add(ItemNo, DefaultPrice);

PriceMap.Get(ItemNo, Price);

// Alternative — avoid duplicate-key error with Set
PriceMap.Set(ItemNo, NewPrice);    // upsert (add or replace)
```

> **Never call `Add` without checking `ContainsKey` first** — `Add` throws a runtime error if the key already exists.

### Iteration

```al
var
    Keys: List of [Code[20]];
    Key: Code[20];
    Value: Decimal;
begin
    Keys := PriceMap.Keys();
    foreach Key in Keys do begin
        PriceMap.Get(Key, Value);
        ProcessPrice(Key, Value);
    end;
end;
```

Do not modify the dictionary (add/remove) while iterating its `Keys()` list.

### Nested Collections

```al
var
    GroupMap: Dictionary of [Text, List of [Integer]];
    EntryList: List of [Integer];
    Group: Text;
begin
    // Safely initialize nested list
    Group := 'Sales';
    if not GroupMap.ContainsKey(Group) then begin
        Clear(EntryList);           // reset local var
        GroupMap.Add(Group, EntryList);
    end;

    GroupMap.Get(Group, EntryList);
    EntryList.Add(EntryNo);
    // Note: List is reference type — no need to re-Set after mutation
end;
```

Because `List` is a reference type, mutating the retrieved `EntryList` automatically updates the value in `GroupMap` — no `Set` call is needed after `Add`.

______________________________________________________________________

## Array

Fixed-size, multi-dimensional, 1-based index.

### Declaration

```al
var
    LineAmounts: array[10] of Decimal;
    Grid: array[3, 3] of Integer;
    Names: array[50] of Text[100];
```

Maximum size: 1,000,000 elements across all dimensions.

### Operations

```al
// Set
LineAmounts[1] := 100.00;
LineAmounts[2] := 200.00;
Grid[1, 1] := 5;

// Read
Amount := LineAmounts[i];

// Length
Len := ArrayLen(LineAmounts);        // total elements
Dim1 := ArrayLen(Grid, 1);           // size of first dimension (3)
Dim2 := ArrayLen(Grid, 2);           // size of second dimension (3)

// Clear all elements to default value
Clear(LineAmounts);
```

### Iteration

```al
for i := 1 to ArrayLen(LineAmounts) do
    Total += LineAmounts[i];
```

______________________________________________________________________

## Performance Characteristics

| Operation              | List           | Dictionary | Array       |
| ---------------------- | -------------- | ---------- | ----------- |
| Index access           | O(1)           | —          | O(1)        |
| Key lookup             | O(n)           | O(1)       | —           |
| Insert at end          | O(1) amortized | O(1)       | O(1)        |
| Insert at middle       | O(n)           | —          | N/A (fixed) |
| Contains / ContainsKey | O(n)           | O(1)       | —           |
| Iteration              | O(n)           | O(n)       | O(n)        |
| Memory overhead        | Dynamic        | Dynamic    | Fixed       |

**Choose Dictionary over List** when you need repeated lookups by a key (customer number, item code, etc.). A `List` `.Contains()` scan is O(n) — for 10,000 items, a Dictionary lookup is ~10,000× faster.

______________________________________________________________________

## Clearing Collections

```al
Clear(MyList);        // removes all elements, resets to empty list
Clear(MyDict);        // removes all entries
Clear(MyArray);       // resets all elements to their default value (0, '', false)
```

______________________________________________________________________

## Quick Reference

| Scenario                          | Best Choice                         |
| --------------------------------- | ----------------------------------- |
| Ordered sequence, need index      | `List of [T]`                       |
| Fast lookup by key                | `Dictionary of [K,V]`               |
| Fixed-size numeric buffer         | `Array`                             |
| Accumulate then iterate           | `List of [T]`                       |
| Count occurrences                 | `Dictionary of [Text, Integer]`     |
| Group records by category         | `Dictionary of [Text, List of [T]]` |
| Pass to method that expects array | `Array`                             |
