# AL Permissions & Permission Sets — Quick Reference

**Doc Type**: AL Language

**Source**: [Permissions Property](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-permissions-property) | [Permissions on DB Objects](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-permissions-on-database-objects)

______________________________________________________________________

## 1. Permission Values (Abbreviations)

### TableData permissions (RIMD)

| Permission | Direct | Indirect | Description     |
| ---------- | ------ | -------- | --------------- |
| Read       | `R`    | `r`      | Can read data   |
| Insert     | `I`    | `i`      | Can insert data |
| Modify     | `M`    | `m`      | Can modify data |
| Delete     | `D`    | `d`      | Can delete data |

### All object types (X)

| Permission | Direct | Indirect | Description        |
| ---------- | ------ | -------- | ------------------ |
| Execute    | `X`    | `x`      | Can run the object |

**Direct vs Indirect**:

- **Direct** (uppercase `R`, `I`, `M`, `D`, `X`): User can perform action directly (e.g., open page, modify table data)
- **Indirect** (lowercase `r`, `i`, `m`, `d`, `x`): User can ONLY perform action through another object that has the `Permissions` property set (e.g., posting codeunit modifies ledger entries on user's behalf)

______________________________________________________________________

## 2. Syntax

### In PermissionSet objects

```al
permissionset 90000 "My Permission Set"
{
    Assignable = true;
    Permissions =
        tabledata "Customer" = RIMD,          // Full access
        tabledata "Payment Terms" = RMD,      // Read, modify, delete — no insert
        tabledata "Currency" = rimd,           // Full INDIRECT access
        tabledata "Sales Header" = RIM,       // Read, insert, modify — no delete
        codeunit "Sales-Post" = X,            // Execute
        page "Customer Card" = X,             // Execute
        report "Sales Statistics" = X;        // Execute
}
```

### In Object `Permissions` property (on codeunits, pages, etc.)

```al
codeunit 50113 CreateCustomer
{
    Permissions = tabledata "Cust. Ledger Entry" = rm;
    // This codeunit can read+modify Cust. Ledger Entry
    // even if the USER only has indirect (r,m) permission
}
```

______________________________________________________________________

## 3. How Direct vs Indirect Works at Runtime

| User's permission set grants  | Object has `Permissions` property?   | Result                                  |
| ----------------------------- | ------------------------------------ | --------------------------------------- |
| None                          | No                                   | ❌ Runtime error                        |
| None                          | Yes                                  | ❌ Runtime error (user has zero access) |
| Indirect (`r`, `i`, `m`, `d`) | No                                   | ❌ Runtime error (no intermediary)      |
| Indirect (`r`, `i`, `m`, `d`) | Yes (object has matching permission) | ✅ Success (through object)             |
| Direct (`R`, `I`, `M`, `D`)   | No                                   | ✅ Success (user has full access)       |
| Direct (`R`, `I`, `M`, `D`)   | Yes                                  | ✅ Success (user has full access)       |

### Classic example — Posting

Users don't have direct write access to ledger entry tables. Instead:

1. **Permission set** grants user: `tabledata "Cust. Ledger Entry" = rm` (indirect)
1. **Posting codeunit** declares: `Permissions = tabledata "Cust. Ledger Entry" = RM`
1. User runs posting codeunit → codeunit modifies ledger entries on user's behalf ✅
1. User tries to edit ledger entries directly → ❌ blocked (only indirect access)

______________________________________________________________________

## 4. Applies To (objects that support `Permissions` property)

- Codeunit
- Table
- Page
- Request Page
- Report
- Query
- Xml Port
- Permission Set
- Permission Set Extension

______________________________________________________________________

## 5. Wildcard

```al
Permissions = codeunit * = X;  // Execute ALL codeunits
```

⚠️ **Use with caution**: In a permission set, wildcard grants permission to ALL objects of that type across ALL extensions. In an entitlement, it only covers objects in the current extension.

______________________________________________________________________

## 6. Best Practices

### When to use Direct vs Indirect permissions

| Scenario                       | Permission type                                  | Example                                           |
| ------------------------------ | ------------------------------------------------ | ------------------------------------------------- |
| User opens page, reads data    | Direct `R`                                       | `tabledata "Item" = R`                            |
| User enters data on page       | Direct `RI` or `RIM`                             | `tabledata "Sales Line" = RIM`                    |
| Posting creates ledger entries | Indirect `rimd` in permission set + Direct on CU | User: `rimd`, CU: `Permissions = RIMD`            |
| Background job modifies data   | Indirect                                         | User triggers job, job has `Permissions` property |

### Common patterns

```al
// Cashier: reads items, creates sales lines, no ledger access
tabledata "Item" = R,
tabledata "Sales Line" = RIMD,
tabledata "Cust. Ledger Entry" = r,    // indirect only (through posting CU)

// Posting codeunit: needs direct access to write ledger entries
codeunit 80 "Sales-Post"
{
    Permissions = tabledata "Cust. Ledger Entry" = rimd;
    // The lowercase here means: grant the codeunit the ability
    // to act on behalf of users who have indirect permission
}
```

### Security rules

1. **Don't over-grant**: Give minimum permissions needed (principle of least privilege)
1. **Use indirect for sensitive tables**: Ledger entries, posted documents, audit trails
1. **Set `Permissions` property on codeunits** that need to modify restricted tables
1. **Don't set `Permissions` on tables/pages** users should modify directly — it's redundant and can confuse permission analysis
1. **After setting `Permissions` on an object**: Only users with DIRECT permission to those operations can modify the object itself in development

______________________________________________________________________

## 7. Debugging Permission Errors

When a user gets a permission error at runtime:

1. **Identify the table and operation** from the error message (e.g., `TableData 90009 Retail Line-RetBET Modify`)
1. **Check the user's permission sets** — do they have the required permission (R/I/M/D)?
1. **If indirect**: Check if the code path goes through an object with `Permissions` property set
1. **If missing**: Add the permission to the appropriate permission set:
   - Direct (`M`) if user interacts directly (page field validation, etc.)
   - Indirect (`m`) if only through posting/processing codeunits

______________________________________________________________________

## 8. 🔴 New Object Creation Rule — Add to Permission Sets Immediately (TM #51)

**CRITICAL**: Every new AL object (page, table, codeunit, report, etc.) MUST be added to ALL
relevant permission sets in the **same commit** as the object creation. Never defer this step.

**Why**: Users hit runtime permission errors the moment they try to open the page or access the
table. These errors look like bugs but are actually missing permission set entries.

### Pattern for Pages

```al
// Add to Admin, Manager, AND Cashier permission sets:
page "New Page Name-RetBET" = X,
```

### Pattern for Tables

```al
// Add BOTH entries (table object + tabledata):
table "New Table-RetBET" = X,              // object access
tabledata "New Table-RetBET" = RIMD,       // data read/write
```

⚠️ If you add `tabledata` without the `table` entry, LC0015 fires.

### Permission Levels by Role (BE-terna Retail)

| Role          | Page/CU | TableData                            |
| ------------- | ------- | ------------------------------------ |
| Admin (full)  | `= X`   | `= RIMD`                             |
| Manager       | `= X`   | `= RIM` (no delete)                  |
| Cashier (POS) | `= X`   | `= R` (read only for reference data) |

### New Object Checklist

```text
□ Object created and compiles
□ Added to RetailAdminRetBET.PermissionSet.al
□ Added to RetailManagerRetBET.PermissionSet.al
□ Added to RetailCashierRetBET.PermissionSet.al
□ Table: both `table = X` AND `tabledata = ...` entries present
□ Committed together in one atomic commit
```

**See also**: TM_51, `AL_CLEAN_CODE_CHECKLIST.md` section 8 (Pre-Commit Checklist)

______________________________________________________________________

**Created**: 2026-03-25\
**Updated**: 2026-04-17
**MS Docs Links**:

- https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-permissions-property
- https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-permissions-on-database-objects
