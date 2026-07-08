# Pattern: Preserve Existing State via Back-Calculation (None Default)

**Category**: Pattern
**Language**: Universal (Python examples)
**Extracted From**: `sales_service._recalculate_sale_totals` fix — PR #449

______________________________________________________________________

## Problem

A function recalculates a derived total and accepts an optional override parameter.
When the override is absent, the function used to default to `0` or some reset value —
silently destroying existing state set by a previous operation.

**Classic symptom**: User applies a discount, then adds another item, and the discount
disappears because the recalculate function zeroed it out.

```python
# ❌ WRONG — "0" as default destroys existing state
def _recalculate_totals(self, record_id: int, sale_discount: Decimal = Decimal("0.00")):
    # … always applies 0 discount unless caller explicitly passes a value
```

______________________________________________________________________

## Solution: Use `None` as Default, Back-Calculate When Absent

```python
# ✅ CORRECT — None signals "preserve whatever is already there"
def _recalculate_totals(self, record_id: int, override_discount: Decimal | None = None) -> None:
    record = self.db.get(Sale, record_id)

    # Sum up all item-level discounts
    item_discounts = sum(
        item.discount_amount or Decimal("0.00")
        for item in record.items
    )

    if override_discount is not None:
        # Caller explicitly set a new value — use it
        record_discount = override_discount
    else:
        # Back-calculate from existing total: preserve the record-level portion
        record_discount = max(
            Decimal("0.00"),
            (record.total_discount or Decimal("0.00")) - item_discounts,
        )

    # … continue recalculation with record_discount
```

______________________________________________________________________

## When to Apply

Use this pattern whenever:

- A function recalculates aggregates that include a **user-set sub-total** (discount,
  tax override, surcharge, etc.)
- The function is called from multiple code paths — some that change the user-set value
  (e.g. `apply_discount`) and some that do not (e.g. `add_item`, `update_price`)
- Callers that don't change the value should NOT need to look up and re-pass the current value

______________________________________________________________________

## Caller Patterns

```python
# Path A: User is changing the discount — pass explicit value
def apply_discount(self, sale_id: int, amount: Decimal):
    sale.discount_amount = amount
    self._recalculate_totals(sale_id, override_discount=amount)   # explicit

# Path B: Adding an item — preserve whatever discount already exists
def add_item_to_sale(self, sale_id: int, product_id: int, qty: int):
    # … add item logic …
    self._recalculate_totals(sale_id)   # no override → back-calc preserves discount
```

______________________________________________________________________

## Key Rule

> **`None` means "I don't know, figure it out from existing data."\
> `0` means "I know the value is zero."\
> Never use `0` as a stand-in for "no override".**

______________________________________________________________________

## Real-World Location

`src/services/sales_service.py` — `_recalculate_sale_totals(sale_id, sale_level_discount=None)`
Lines 767–888 (PR #449 fix, commit `029f075`)
