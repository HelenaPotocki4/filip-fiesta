# SQLAlchemy NOT NULL Bypass: Use kwargs Pattern for Optional Fields with DB Defaults

**Category**: Bug Fix / Pattern
**Date Added**: 2026-04-30
**Status**: Active
**Tags**: sqlalchemy, database, not-null, default, integrity-error, python

______________________________________________________________________

## Overview

Passing `field=None` explicitly to a SQLAlchemy model constructor bypasses both the Python-level `default=func.now()` and the DB-level `DEFAULT` constraint, causing an `IntegrityError: NOT NULL constraint failed`. The fix is to omit the key entirely using `**kwargs`.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

SQLAlchemy model fields defined with `server_default` or `default=func.now()` are only triggered when the key is **absent** from the constructor call. If you explicitly pass `field=None`, SQLAlchemy interprets this as "set to NULL" and sends it to the database, ignoring the default.

### When Does This Problem Occur?

- Upserting records from an external payload (e.g. sync/API) where the field may be absent or unparseable
- Building model kwargs dynamically and including the key with a `None` value
- Any `NOT NULL` column that relies on a DB or Python default but can receive `None` from input data

### Impact

`IntegrityError: NOT NULL constraint failed: <table>.<column>` — the entire transaction rolls back. In a sync context this silently drops the entire batch.

______________________________________________________________________

## Solution

### Approach

Use `**kwargs` to build the constructor dict and only include the key when the value is not `None`.

### Implementation

```python
# ❌ WRONG — explicitly passing None bypasses the DB DEFAULT
method = PaymentMethodConfig(
    code=code,
    updated_at=None,   # ← triggers IntegrityError on NOT NULL column
)

# ✅ CORRECT — omit the key when value is None; DB default fires
kwargs: dict[str, Any] = {
    "code": code,
    # other required fields...
}
if updated_at is not None:
    kwargs["updated_at"] = updated_at

method = PaymentMethodConfig(**kwargs)
```

### Key Points

- **SQLAlchemy `default=func.now()`** only fires when the attribute is not set at all — `None` is a valid value that overrides the default
- **`server_default`** (DB-side default) behaves the same way: explicit `None` in Python sends NULL to the DB
- **Applies to all NOT NULL columns with defaults**: timestamps, counters, flags, etc.
- **Update path is different**: on an existing object, SQLAlchemy tracks dirty attributes; simply don't set the attribute if you want to preserve its current value

______________________________________________________________________

## Examples

### Example 1: Sync upsert with optional timestamp

```python
# Parsing an optional timestamp from an external payload
updated_at_raw = rec.get("updated_at")
updated_at = None
if updated_at_raw:
    try:
        updated_at = datetime.fromisoformat(updated_at_raw)
    except (ValueError, TypeError):
        logger.warning(f"Invalid updated_at: {updated_at_raw!r} — using DB default")

# Build kwargs — only include updated_at when we have a valid value
kwargs: dict[str, Any] = {
    "code": rec["code"],
    "description": rec.get("description", ""),
    "is_active": rec.get("is_active", True),
}
if updated_at is not None:
    kwargs["updated_at"] = updated_at

db.add(MyModel(**kwargs))
```

### Example 2: Update path — preserve existing value

```python
# On the update path, simply don't set the attribute when value is absent
if existing:
    existing.description = rec.get("description", existing.description)
    if updated_at is not None:
        existing.updated_at = updated_at
    # Do NOT do: existing.updated_at = updated_at  (would set None if missing)
```

______________________________________________________________________

## Use Cases

- ✅ Any model insert where one or more fields have DB/Python defaults and may receive `None` from untrusted input
- ✅ Sync upsert handlers processing external payloads
- ✅ API endpoint handlers creating records from request bodies

## When NOT to Apply

- ❌ Fields that are intentionally nullable — `None` is a valid value and should be stored
- ❌ Fields without any default that are always required — raise a validation error instead

______________________________________________________________________

## References

- Discovered and fixed in: `src/pos/sync_client.py` — `_apply_payment_methods_sync()`
- PR: https://github.com/fmoric/BOSRetail/pull/451
