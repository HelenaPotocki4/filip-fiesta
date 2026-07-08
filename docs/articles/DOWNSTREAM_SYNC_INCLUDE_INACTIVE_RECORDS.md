# Downstream Sync Must Include Inactive Records for Deactivation Propagation

**Category**: Best Practice / Pattern
**Doc Type**: Knowledge
**Date Added**: 2026-04-30
**Status**: Active
**Tags**: sync, replication, downstream, is_active, deactivation, master-data

______________________________________________________________________

## Overview

When syncing master data downstream (BOS → POS, server → client), filtering to only `is_active = true` records means that deactivations on the source system **never reach** the downstream system — which keeps stale active copies forever.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

A common intuition when building downstream sync is: "only send active records, there's no point sending inactive ones." This is wrong for any system where records can be deactivated after the initial sync.

### When Does This Problem Occur?

- Any master data entity that can be activated/deactivated (payment methods, products, price lists, users, locations)
- Delta sync ("send only what changed since last sync") that filters inactive before sending
- Full sync that sends a snapshot of "current active state"

### Impact

- Downstream system retains stale `is_active = true` copies of deactivated records
- Deactivated records continue to appear in dropdowns, reports, and calculations
- No amount of re-syncing will fix it — the deactivation signal is never sent
- Data divergence grows over time and is hard to diagnose

______________________________________________________________________

## Solution

### Approach

Send **all** records to the downstream system. Include the `is_active` flag in the payload. Let the receiver apply the flag — if a record arrives with `is_active = false`, the receiver updates its local copy accordingly.

### Implementation

```python
# ❌ WRONG — deactivated records never propagate
def _serialize_payment_methods(self) -> list[dict]:
    methods = (
        self.db.query(PaymentMethodConfig)
        .filter(PaymentMethodConfig.is_active == True)  # ← deactivations lost
        .all()
    )
    return [self._payment_method_to_dict(m) for m in methods]

# ✅ CORRECT — all records sent; receiver applies is_active flag
def _serialize_payment_methods(self) -> list[dict]:
    """
    Returns ALL payment methods including inactive ones.
    Inactive records must be included so the POS can deactivate its local
    copies — omitting them would leave stale is_active=True rows downstream.
    """
    methods = self.db.query(PaymentMethodConfig).all()
    return [self._payment_method_to_dict(m) for m in methods]
```

### Receiver side (upsert)

```python
# POS receiver — upsert applies whatever is_active the payload contains
existing.is_active = rec.get("is_active", existing.is_active)
```

______________________________________________________________________

## Key Points

- **The payload IS the deactivation signal** — absence of a record is ambiguous (network issue? filtered out?), but `is_active: false` is unambiguous
- **Applies to full sync AND delta sync**: delta sync should include recently-deactivated records in the delta window
- **Sort / display filtering belongs in the UI**, not in the sync serializer
- **Soft-delete pattern is the same**: send records with `deleted_at` set; receiver marks local copy as deleted

______________________________________________________________________

## Use Cases

- ✅ Any entity with an `is_active` / `is_enabled` / `deleted_at` flag synced downstream
- ✅ Both full sync (snapshot) and delta sync (changed since timestamp) endpoints
- ✅ BOS → POS, server → edge node, central → branch patterns

## When NOT to Apply

- ❌ Hard-delete scenarios where records are physically removed and a tombstone/delete-event mechanism is used instead
- ❌ Confidential records where inactive status should hide the record from receivers entirely (requires access-level filtering, not is_active)

______________________________________________________________________

## References

- Discovered and fixed in: `src/services/sync_service.py` — `_serialize_payment_methods()`
- PR: https://github.com/fmoric/BOSRetail/pull/451
