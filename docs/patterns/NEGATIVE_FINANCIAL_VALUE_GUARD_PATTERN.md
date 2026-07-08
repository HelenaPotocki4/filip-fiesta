# Pattern: Negative Financial Value Guard (clamp to zero)

**Category**: Best Practice
**Language**: Universal (Python / Decimal examples)
**Extracted From**: `sales_service.update_sale_item_price` fix — PR #449

______________________________________________________________________

## Problem

Any computed monetary value (line total, subtotal, balance) that involves subtraction
can go negative if the subtracted value (discount, return, adjustment) is larger than
the base. Negative monetary values in a POS/accounting context are almost always a bug
and can corrupt downstream totals, reports, and tax calculations.

```python
# ❌ WRONG — can produce negative line_total
sale_item.line_total = sale_item.quantity * new_unit_price - sale_item.discount_amount
# e.g. 1 × 5.00 - 8.00 = -3.00  ← corrupts sale total
```

______________________________________________________________________

## Solution: Clamp with `max(zero, computed_value)`

```python
# ✅ CORRECT — floor at zero
sale_item.line_total = max(
    Decimal("0.00"),
    sale_item.quantity * new_unit_price - (sale_item.discount_amount or Decimal("0.00")),
)
```

______________________________________________________________________

## Universal Form

```
safe_value = max(ZERO, computed_value)
```

| Language          | Zero constant     | Clamp expression             |
| ----------------- | ----------------- | ---------------------------- |
| Python (Decimal)  | `Decimal("0.00")` | `max(Decimal("0.00"), expr)` |
| Python (float)    | `0.0`             | `max(0.0, expr)`             |
| JavaScript        | `0`               | `Math.max(0, expr)`          |
| C# (decimal)      | `0m`              | `Math.Max(0m, expr)`         |
| Java (BigDecimal) | `BigDecimal.ZERO` | `expr.max(BigDecimal.ZERO)`  |
| SQL               | `0`               | `GREATEST(0, expr)`          |

______________________________________________________________________

## Where to Apply

Apply this guard to **every computed monetary field** that involves subtraction:

- `line_total = qty × price - discount`
- `balance = total - paid`
- `change = paid - total` (should be ≥ 0)
- `tax_base = subtotal - exemptions`
- `net_amount = gross - returns`

______________________________________________________________________

## Do NOT Apply

- Do **not** clamp values that legitimately represent a debt or credit balance (where
  negative IS the correct business value, e.g. a customer credit note).
- Do **not** silently clamp without logging — if a clamp fires it may indicate a
  business logic bug (e.g. discount > item price). Consider logging a warning.

```python
computed = sale_item.quantity * new_unit_price - sale_item.discount_amount
if computed < Decimal("0.00"):
    logger.warning(
        "line_total clamped to 0 for sale_item %s (computed=%s)",
        sale_item.id, computed,
    )
    computed = Decimal("0.00")
sale_item.line_total = computed
```

______________________________________________________________________

## Real-World Location

`src/services/sales_service.py` — `update_sale_item_price`, lines 452–454
(PR #449 fix M-5, commit `029f075`)
