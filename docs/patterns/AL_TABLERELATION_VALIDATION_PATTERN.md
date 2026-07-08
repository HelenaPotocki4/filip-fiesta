# AL TableRelation as Sole Field Validation

## Rule

**A `TableRelation` filter with `where(...)` is sufficient for restricting field values to a subset of records. Adding `OnValidate` for the same check is redundant and overcomplicated.**

```al
// ❌ WRONG — redundant OnValidate repeating what TableRelation already enforces
field(635; "Cash Over/Short Account"; Code[20])
{
    TableRelation = "G/L Account";

    trigger OnValidate()
    begin
        if Rec."Cash Over/Short Account" <> '' then begin
            GLAccount.Get(Rec."Cash Over/Short Account");
            if GLAccount."Account Type" <> GLAccount."Account Type"::Posting then
                Error(InvalidAccTypeErr, ...);
        end;
    end;
}

// ✅ CORRECT — TableRelation enforces the restriction at platform level, before OnValidate
field(635; "Cash Over/Short Account"; Code[20])
{
    TableRelation = "G/L Account" where("Account Type" = const(Posting));
}
```

## Why

- `TableRelation` validation fires at the **platform level, before `OnValidate`**.
- The platform lookup and validation are stricter than manual code (covers all entry paths).
- Less code = less maintenance + no risk of inconsistent error messages.
- `const(Posting)` restricts both the lookup list AND validation simultaneously.

## Common Filters

| Scenario                      | TableRelation filter                                      |
| ----------------------------- | --------------------------------------------------------- |
| Only posting G/L accounts     | `"G/L Account" where("Account Type" = const(Posting))`    |
| Only customers of a type      | `Customer where("Customer Posting Group" = field("..."))` |
| Only locations with inventory | `Location where("Use As In-Transit" = const(false))`      |

## When OnValidate IS Still Needed

- **Cross-field validation**: checking this field against another field on the record
- **Side effects**: auto-populating other fields when this one changes
- **Dynamic filters**: filter depends on runtime state, not a compile-time constant

## Anti-Pattern

Do NOT add `OnValidate` just to replicate a `TableRelation` restriction. If the only purpose
of `OnValidate` is type-checking the selected value, delete it — `TableRelation` already does it.
