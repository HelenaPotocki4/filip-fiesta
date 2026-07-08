# AL Pattern: Validate() vs Direct Assignment (:=) in Tests

## The Problem

`Record.Validate(Field, Value)` triggers the field's OnValidate trigger. In production, this is the correct way to set fields — it ensures business rules execute. But in tests, OnValidate side effects can create unexpected records, modify other fields, or trigger complex business logic that interferes with test isolation.

## When This Bites You

OnValidate triggers can:

- **Copy lines from other documents** (e.g., invoice → credit memo auto-copy)
- **Cascade lookups** (populate related fields from master data)
- **Create records** (posting groups, default dimensions)
- **Call codeunit methods** (pricing, validation, document management)
- **Modify other tables** (update counters, status fields)

## The Pattern

### Production Code — Always Validate()

```al
// ✅ CORRECT in production — triggers all business rules
RetailHeader.Validate("Customer No.", CustomerNo);
RetailHeader.Validate("Original Posted Invoice No.", PostedInvoiceNo);
```

### Test Code — Choose Based on Intent

```al
// Use Validate() when testing the field's OnValidate behavior
RetailHeader.Validate("Customer No.", CustomerNo);  // Tests customer defaults cascade

// Use := when you only need the field value set
RetailHeader."Original Posted Invoice No." := PostedInvoiceNo;  // No auto-copy!
// Manually replicate needed side effects:
if RetailInvHeader.Get(PostedInvoiceNo) then
    RetailHeader."Original Invoice Date" := RetailInvHeader."Posting Date";
RetailHeader.Modify(true);
```

## Decision Matrix

| Test Intent                                         | Method        | Example                                          |
| --------------------------------------------------- | ------------- | ------------------------------------------------ |
| Test the OnValidate behavior itself                 | `Validate()`  | Testing that customer defaults cascade correctly |
| Set up test data (field value needed, not behavior) | `:=`          | Setting invoice reference on a credit memo       |
| Field has complex/dangerous OnValidate              | `:=` + manual | Document copy triggers, posting group creation   |
| Simple field with no OnValidate                     | Either works  | Description, external reference                  |

## Warning Signs

Review OnValidate before using `Validate()` in tests when the field:

- References another document (invoice, order, shipment)
- Has a lookup that populates multiple fields
- Calls a codeunit (CopyDocMgt, PricingMgt, etc.)
- Creates or modifies records in other tables
- Has conditional logic based on document type

## Best Practice

```al
// In test helpers that create test data:
// 1. Identify which fields need Validate() vs :=
// 2. Use := for data setup, Validate() for behavior testing
// 3. Comment WHY you chose := when it's non-obvious

// Skip OnValidate auto-copy — we create lines manually
RetailHeader."Original Posted Invoice No." := PostedInvoiceNo;
```

## Applies To

- Any AL test that sets field values on records with OnValidate triggers
- Especially relevant for document headers with complex field interactions
- Common in credit memo, return order, and copy-document scenarios
