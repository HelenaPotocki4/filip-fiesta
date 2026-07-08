# AL Page Group-Level Editable Pattern

## Rule

**Set `Editable = false;` at the GROUP level, not on every individual field.**
Field-level `Editable` overrides the parent group when you need exceptions.

```al
// ❌ WRONG — repeating Editable = false on every field (verbose, error-prone)
group(General)
{
    field("No."; Rec."No.") { Editable = false; }
    field("Cash Register No."; Rec."Cash Register No.") { Editable = false; }
    field("Posting Date"; Rec."Posting Date") { Editable = false; }
    field("Status"; Rec.Status) { Editable = false; }
    // ... 15 more fields
}

// ✅ CORRECT — one line on the group propagates to ALL descendants
group(General)
{
    Editable = false;

    field("No."; Rec."No.") { }
    field("Cash Register No."; Rec."Cash Register No.") { }
    // ...all fields inherit Editable = false
}
```

## Field-Level Override (Exception Pattern)

When ONE field inside a read-only group must remain editable (e.g., a comment/explanation
the user can still enter on a posted record):

```al
group(CashReconciliation)
{
    Editable = false;           // entire group is read-only

    field("Expected Cash"; Rec."Expected Cash") { }
    field("Actual Cash"; Rec."Actual Cash") { }

    // Exception: user can still enter explanation even after posting
    field("Variance Explanation"; Rec."Variance Explanation")
    {
        Editable = not Rec.Posted;   // field-level OVERRIDES the group
    }
}
```

## Propagation Rules

| Where `Editable` is set | Effect                                                     |
| ----------------------- | ---------------------------------------------------------- |
| On a `group(...)`       | Propagates to all fields and nested groups inside it       |
| On a nested group       | Overrides parent group for that sub-group and its children |
| On an individual field  | Overrides the parent group for that field only             |
| On `part(...)`          | Must be set directly — `part` is not inside a named group  |

## `part(...)` Caveat

`part` controls are NOT inside named groups. Set `Editable` directly on the `part`:

```al
part(Lines; "Retail Z-Report Lines")
{
    SubPageLink = "Z-Report No." = field("No.");
    Editable = false;   // must be here — no parent group to inherit from
}
```

## When to Use Field-Level Instead

- The field genuinely needs a **different editability rule** than the group (expression vs const)
- The field is inside a `part` (no group inheritance)
- It's a single-field group — group-level adds no value then

## Common Posted-Record Pattern

```al
// Standard pattern: everything read-only when posted, one exception for notes/explanation
group(Header)
{
    Editable = not Rec.Posted;

    // all header fields inherit this — editable before posting, locked after
}
group(Notes)
{
    field("Internal Note"; Rec."Internal Note")
    {
        Editable = true;   // always editable, overrides parent group
    }
}
```
