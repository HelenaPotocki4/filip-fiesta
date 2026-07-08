# AL Record.Find() Method Patterns

**Source**: https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/record/record-find-method\
**Runtime**: Available since 1.0

______________________________________________________________________

## Syntax

```al
[Ok := ] Record.Find([Which: Text])
```

______________________________________________________________________

## Which Parameter Reference

| Value | Meaning                                          |
| ----- | ------------------------------------------------ |
| `=`   | Exact match on key values (default when omitted) |
| `>`   | First record **greater than** key values         |
| `<`   | First record **less than** key values            |
| `+`   | **Last** record in table (standalone only)       |
| `-`   | **First** record in table (standalone only)      |

Combinations allowed: `=>`, `=<`, `><`, `>=`, `<=`

______________________________________________________________________

## Critical Rules

### 1. Key Fields Must Be Assigned Before Using `=`, `>`, `<`

If `Which` contains `=`, `>`, or `<`, **all fields of the current key AND the primary key must be assigned** before calling `Find`. Missing key field values = unpredictable results.

```al
// ✅ CORRECT
ItemRec."No." := '1100';
if ItemRec.Find('=') then ...

// ❌ WRONG - No key value set, undefined behavior
if ItemRec.Find('=') then ...
```

### 2. `Find` Respects Active Filters — `Get` Does Not

| Method      | Filters                    | Use When                                          |
| ----------- | -------------------------- | ------------------------------------------------- |
| `Find('=')` | ✅ Respects active filters | You have filters set and want to find within them |
| `Get(PK)`   | ❌ Ignores all filters     | You know the primary key exactly                  |

```al
// Find - respects filters
ItemRec.SetRange("Vendor No.", 'V001');
if ItemRec.Find('=') then ...  // searches within filter

// Get - ignores filters
if ItemRec.Get('1100') then ...  // goes directly to PK, no filter
```

### 3. Find on Empty Table in OnNewRecord — Silent Failure

**⚠️ DANGEROUS**: Calling `Find` on an empty table inside `OnNewRecord` trigger throws a server exception, but the **BC client silently suppresses it** — no error shown to user, AL execution just stops.

```al
// ❌ WRONG - Silent failure on empty table
trigger OnNewRecord(BelowxRec: Boolean)
begin
    MyRecord.Find('-');  // If table empty: server throws, client suppresses
end;

// ✅ CORRECT - Always guard
trigger OnNewRecord(BelowxRec: Boolean)
begin
    if not MyRecord.Find('-') then
        Error('No records found in MyRecord table.');
end;
```

______________________________________________________________________

## Common Patterns

### First Record

```al
if MyRecord.Find('-') then ...
```

### Last Record

```al
if MyRecord.Find('+') then ...
```

### Exact Match (with filters)

```al
MyRecord.SetRange("Field", Value);
if MyRecord.Find('=') then ...
// equivalent to:
if MyRecord.FindFirst() then ...  // with filters set
```

### Next Greater (pagination / boundary check)

```al
MyRecord."No." := '1000';
if MyRecord.Find('>') then ...  // first record with No. > '1000'
```

### Combined: Equal or Greater

```al
MyRecord."No." := '1000';
if MyRecord.Find('=>') then ...  // '1000' if it exists, otherwise next
```

______________________________________________________________________

## Find vs FindFirst / FindLast / FindSet

| Method      | Equivalent                 | Notes                                                             |
| ----------- | -------------------------- | ----------------------------------------------------------------- |
| `Find('-')` | `FindFirst()`              | First record respecting filters                                   |
| `Find('+')` | `FindLast()`               | Last record respecting filters                                    |
| `Find('=')` | `FindFirst()` with key set | Exact key match within filters                                    |
| `FindSet()` | —                          | Loads records for iteration; use with `repeat...until Next() = 0` |

**Prefer `FindFirst()` / `FindLast()`** over `Find('-')` / `Find('+')` for readability in modern AL code.

______________________________________________________________________

## Sort Order Note

Find uses the **current key** for sort order. If the current key is not the primary key and multiple records share the same current-key values, the primary key is used as a tiebreaker for the search path.

______________________________________________________________________

## References

- [Record.Find Method](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/record/record-find-method)
- [Record.Get Method](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/record/record-get-method)
- [AL Database Methods and Performance](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/administration/optimize-sql-al-database-methods-and-performance-on-server)
