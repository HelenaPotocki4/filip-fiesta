# dict.get(key) Silently Clears Nullable Fields on Upsert Update Path

**Category**: Bug Fix / Pattern
**Doc Type**: Knowledge
**Date Added**: 2026-04-30
**Status**: Active
**Tags**: python, dict, upsert, update, sync, nullable, data-loss

______________________________________________________________________

## Overview

`dict.get("key")` returns `None` whether the key is **absent** from the dict OR present with a `None` value. On a record update path this silently overwrites existing data with `None`, destroying previously stored values without any error.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

When updating an existing ORM object from an external payload (sync, API, import), a naive `existing.field = rec.get("field")` will set `field = None` whenever the key is missing from the payload — even if the field had a valid non-null value before the update.

### When Does This Problem Occur?

- Upsert handlers that apply partial payloads to existing records
- Incremental sync where not every field is present in every payload
- Any situation where a nullable DB column should only be overwritten when the source explicitly provides a new value

### Impact

- Silent data loss — the field is cleared with no error, warning, or log entry
- Nullable FK columns pointing to other tables are silently severed (breaks joins, reports)
- Hard to diagnose: the record looks correct except for one NULL field

______________________________________________________________________

## Solution

### Approach

Always provide the existing value as the default when calling `dict.get()` on the update path:

```python
existing.field = rec.get("field", existing.field)
```

This preserves the current value when the key is absent and only overwrites when the key is explicitly present in the payload.

### Implementation

```python
# ❌ WRONG — silently clears field when key absent from rec
existing.payment_method_code = rec.get("payment_method_code")
# result: payment_method_code = None even if it was "CASH" before

# ✅ CORRECT — preserves existing value when key absent
existing.payment_method_code = rec.get("payment_method_code", existing.payment_method_code)
# result: unchanged if key absent; updated if key present (including to None if intentional)
```

### Full upsert pattern

```python
if existing:
    # Every field uses existing.field as fallback — no silent clears
    existing.description        = rec.get("description",        existing.description)
    existing.is_active          = rec.get("is_active",          existing.is_active)
    existing.payment_method_code = rec.get("payment_method_code", existing.payment_method_code)
    existing.sort_order         = rec.get("sort_order",         existing.sort_order)
    # Only update timestamp when source provides a valid one
    if updated_at is not None:
        existing.updated_at = updated_at
```

______________________________________________________________________

## Key Points

- **`dict.get(key)` ≠ "key is present with None value"** — it conflates absent and None
- **`dict.get(key, default)` is the safe form** for update paths
- **Insert path is different**: on insert you want the default value from the schema, not the (non-existent) existing record
- **Intentional NULL updates**: if the source legitimately wants to set a field to NULL, they must pass the key explicitly. With this pattern, `rec.get("field", existing.field)` will still set `None` when `"field": null` is present in the payload — which is correct behaviour.

______________________________________________________________________

## Examples

### Example: FK column silently cleared

```python
# BOS sends a partial payload without payment_method_code:
rec = {"code": "CASH", "description": "Cash", "is_active": True}

# ❌ WRONG
existing.payment_method_code = rec.get("payment_method_code")
# → payment_method_code is now None; FK to BC Table 289 is broken

# ✅ CORRECT
existing.payment_method_code = rec.get("payment_method_code", existing.payment_method_code)
# → payment_method_code unchanged; FK preserved
```

______________________________________________________________________

## Use Cases

- ✅ Any ORM upsert handler processing external/untrusted payloads
- ✅ Sync clients applying downstream records
- ✅ API PATCH endpoints applying partial updates

## When NOT to Apply

- ❌ **INSERT path** — use schema defaults or explicit required-field validation instead
- ❌ **Full-replace semantics** — if the contract is "this payload replaces the entire record", then `rec.get("field")` → `None` is correct

______________________________________________________________________

## References

- Discovered and fixed in: `src/pos/sync_client.py` — `_apply_payment_methods_sync()`, line 846
- PR: https://github.com/fmoric/BOSRetail/pull/451
