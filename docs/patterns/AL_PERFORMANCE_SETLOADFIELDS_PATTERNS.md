# AL Performance: SetLoadFields & SetBaseLoadFields Patterns

**Universal guide for ANY Business Central AL Language project**

## 📚 Official Microsoft Documentation

**Primary References**:

- **SetLoadFields Guide**: https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/setloadfields
- **SetLoadFields Method Reference**: https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/record/record-setloadfields-method
- **SetBaseLoadFields Method Reference**: https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/record/record-setbaseloadfields-method
- **Partial Records Concept**: https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-partial-records

## 🎯 What Are Partial Records?

**Partial records** load only specific fields from the database instead of ALL fields. This dramatically improves performance for large tables.

**Performance Impact**:

- **Without optimization**: ~50 fields loaded per record = 200KB
- **With SetBaseLoadFields**: ~2 fields (PK only) = 8KB (🚀 **25x faster**)
- **With SetLoadFields(5 fields)**: ~5 fields = 20KB (🚀 **10x faster**)

## 🔑 Key Behaviors (CRITICAL!)

### 1. Both Methods OVERWRITE Previous Selections

**Last call wins!**

```al
// ❌ WRONG - SetBaseLoadFields overwrites SetLoadFields
Rec.SetLoadFields(Field1, Field2, Field3);   // Request 3 fields
Rec.SetBaseLoadFields();                      // ⚠️ OVERWRITE! Now only PK
Rec.Get(RecId);                               // Only PK loaded

// ❌ WRONG - SetLoadFields overwrites SetBaseLoadFields
Rec.SetBaseLoadFields();                      // Request PK only
Rec.SetLoadFields(Field1, Field2);            // ⚠️ OVERWRITE! Now PK + Field1 + Field2
Rec.Get(RecId);                               // PK + Field1 + Field2 loaded

// ✅ CORRECT - Use one or the other
Rec.SetLoadFields(Field1, Field2);
Rec.Get(RecId);  // PK + Field1 + Field2 loaded
```

### 2. Only Affects Database Reads

**SetLoadFields/SetBaseLoadFields ONLY affect**:

- ✅ `Get()` - Retrieve by primary key
- ✅ `Find()` / `FindSet()` / `FindFirst()` / `FindLast()` - Query records
- ✅ `Next()` / `Prior()` - Navigation

**NOT affected**:

- ❌ Records already in memory
- ❌ Variables passed as parameters
- ❌ Records from `Context.GetSomething()` (already loaded)

```al
// ✅ CORRECT - Optimizing database read
Customer.SetLoadFields(Name, "E-Mail");
Customer.Get(CustomerNo);  // Database read - optimization applies

// ❌ WRONG - Record already in memory
var
    Customer: Record Customer;
begin
    Customer := GetCustomerFromMemory();  // Already loaded
    Customer.SetLoadFields(Name);         // Does nothing! Already in memory
    ProcessCustomer(Customer);
end;
```

### 3. System Fields Always Loaded

**These fields are ALWAYS loaded** (no need to specify):

- Primary key fields
- `SystemId` (GUID)
- Data audit fields:
  - `SystemCreatedAt`
  - `SystemCreatedBy`
  - `SystemModifiedAt`
  - `SystemModifiedBy`

### 4. Reset to Default

**Call `SetLoadFields()` with no parameters to reset**:

```al
Rec.SetLoadFields(Field1, Field2);  // Load only Field1 + Field2
Rec.Get(Id);                         // Field1 + Field2 loaded

Rec.SetLoadFields();                 // RESET to default (all fields)
Rec.Get(Id);                         // All fields loaded
```

## 📖 SetBaseLoadFields - Load ONLY Primary Key

### Syntax

```al
[Ok := ] Record.SetBaseLoadFields()
```

**Return Value**:

- `true` if all base table fields currently loaded
- `false` otherwise

### What It Loads

**ONLY loads**:

- ✅ Primary key fields (e.g., `No.`, `Document Type` + `Document No.`)
- ✅ SystemId
- ✅ Audit fields (SystemCreatedAt, etc.)

**Does NOT load**:

- ❌ Normal fields (Name, Amount, Quantity, etc.)
- ❌ FlowFields (Balance, Inventory, etc.)
- ❌ FlowFilters

### When to Use SetBaseLoadFields

#### ✅ Use Case 1: Checking Record Existence

```al
// ✅ CORRECT - Just checking if record exists
procedure CheckCustomerExists(CustomerNo: Code[20])
var
    Customer: Record Customer;
begin
    Customer.SetBaseLoadFields();
    if not Customer.Get(CustomerNo) then
        Error('Customer %1 does not exist', CustomerNo);
end;

// ✅ CORRECT - Checking if any records exist
procedure IsDocumentAlreadyPosted(DocNo: Code[20]): Boolean
var
    PostedInvoice: Record "Sales Invoice Header";
begin
    PostedInvoice.SetRange("No.", DocNo);
    PostedInvoice.SetBaseLoadFields();
    exit(not PostedInvoice.IsEmpty());
end;
```

#### ✅ Use Case 2: Counting Records

```al
// ✅ CORRECT - Just counting, not reading fields
procedure CountActiveCustomers(): Integer
var
    Customer: Record Customer;
    Count: Integer;
begin
    Customer.SetRange(Blocked, Customer.Blocked::" ");
    Customer.SetBaseLoadFields();
    
    if Customer.FindSet() then
        repeat
            Count += 1;  // Only incrementing counter
        until Customer.Next() = 0;
    
    exit(Count);
end;
```

#### ✅ Use Case 3: Foreign Key Validation

```al
// ✅ CORRECT - Validating related record exists
procedure ValidateForeignKeys(var SalesLine: Record "Sales Line")
var
    Item: Record Item;
    Customer: Record Customer;
begin
    // Only checking existence, not reading fields
    Item.SetBaseLoadFields();
    if not Item.Get(SalesLine."No.") then
        Error('Item %1 does not exist', SalesLine."No.");
    
    Customer.SetBaseLoadFields();
    if not Customer.Get(SalesLine."Sell-to Customer No.") then
        Error('Customer %1 does not exist', SalesLine."Sell-to Customer No.");
end;
```

#### ✅ Use Case 4: Record Navigation (No Field Access)

```al
// ✅ CORRECT - Building list of RecordIds
procedure GetAllCustomerRecordIds(var RecordIds: List of [RecordId])
var
    Customer: Record Customer;
begin
    Customer.SetBaseLoadFields();
    if Customer.FindSet() then
        repeat
            RecordIds.Add(Customer.RecordId);  // Only using RecordId (system field)
        until Customer.Next() = 0;
end;
```

### ❌ When NOT to Use SetBaseLoadFields

#### ❌ Mistake 1: Using SetBaseLoadFields Then Reading Fields

```al
// ❌ WRONG - Loads only PK, but tries to read Name
procedure GetCustomerName(CustomerNo: Code[20]): Text[100]
var
    Customer: Record Customer;
begin
    Customer.SetBaseLoadFields();
    Customer.Get(CustomerNo);
    exit(Customer.Name);  // ❌ ERROR: Name not loaded!
end;

// ✅ CORRECT - Load Name explicitly
procedure GetCustomerName(CustomerNo: Code[20]): Text[100]
var
    Customer: Record Customer;
begin
    Customer.SetLoadFields(Name);
    Customer.Get(CustomerNo);
    exit(Customer.Name);
end;
```

#### ❌ Mistake 2: SetLoadFields Then SetBaseLoadFields

```al
// ❌ WRONG - SetBaseLoadFields overwrites SetLoadFields
procedure ValidateCustomer(CustomerNo: Code[20])
var
    Customer: Record Customer;
begin
    Customer.SetLoadFields(Name, "E-Mail", Blocked);  // Request 3 fields
    Customer.SetBaseLoadFields();                      // OVERWRITES! Now only PK
    Customer.Get(CustomerNo);
    
    if Customer.Blocked <> Customer.Blocked::" " then  // ❌ ERROR: Blocked not loaded!
        Error('Customer is blocked');
end;

// ✅ CORRECT - Use SetLoadFields only
procedure ValidateCustomer(CustomerNo: Code[20])
var
    Customer: Record Customer;
begin
    Customer.SetLoadFields(Blocked);  // Load Blocked field
    Customer.Get(CustomerNo);
    
    if Customer.Blocked <> Customer.Blocked::" " then
        Error('Customer is blocked');
end;
```

## 📖 SetLoadFields - Load Specific Fields

### Syntax

```al
[Ok := ] Record.SetLoadFields([Fields: Any,...])
```

**Parameters**:

- `Fields` (optional): FieldNo's of fields to load
- Empty call: Resets to default (all fields)

**Return Value**:

- `true` if all fields selected for load
- `false` otherwise

### What It Loads

**Loads**:

- ✅ Primary key (always)
- ✅ SystemId (always)
- ✅ Audit fields (always)
- ✅ Fields you specify

**Does NOT load** (unless specified):

- ❌ Other normal fields
- ❌ FlowFields (not supported - runtime error!)
- ❌ FlowFilters (not supported - runtime error!)

### When to Use SetLoadFields

#### ✅ Use Case 1: Reading Specific Fields

```al
// ✅ CORRECT - Load only fields you need
procedure CalculateTotalCost(): Decimal
var
    Item: Record Item;
    Total: Decimal;
begin
    Item.SetLoadFields("Standard Cost", "Unit Cost");
    if Item.FindSet() then
        repeat
            Total += Item."Standard Cost" + Item."Unit Cost";
        until Item.Next() = 0;
    
    exit(Total);
end;
```

#### ✅ Use Case 2: Validation With Multiple Fields

```al
// ✅ CORRECT - Load fields for validation
procedure ValidateSalesHeader(var SalesHeader: Record "Sales Header")
var
    Customer: Record Customer;
begin
    // Load only fields for validation
    Customer.SetLoadFields(Name, "E-Mail", Blocked, "Payment Terms Code");
    Customer.Get(SalesHeader."Sell-to Customer No.");
    
    if Customer.Blocked <> Customer.Blocked::" " then
        Error('Customer %1 is blocked', Customer.Name);
    
    if Customer."E-Mail" = '' then
        Error('Customer %1 has no email address', Customer.Name);
end;
```

#### ✅ Use Case 3: Processing With Limited Field Set

```al
// ✅ CORRECT - Load only fields for processing
procedure UpdatePrices(PriceIncrease: Decimal)
var
    Item: Record Item;
begin
    Item.SetLoadFields("Unit Price", "Last Date Modified");
    if Item.FindSet(true) then  // true = allow modify
        repeat
            Item."Unit Price" := Item."Unit Price" * (1 + PriceIncrease);
            Item."Last Date Modified" := Today();
            Item.Modify();
        until Item.Next() = 0;
end;
```

#### ✅ Use Case 4: Building Filtered Lists

```al
// ✅ CORRECT - Load fields for filtering
procedure GetActiveCustomersWithEmail(var CustomerList: List of [Code[20]])
var
    Customer: Record Customer;
begin
    Customer.SetLoadFields("No.", "E-Mail", Blocked);
    if Customer.FindSet() then
        repeat
            if (Customer.Blocked = Customer.Blocked::" ") and (Customer."E-Mail" <> '') then
                CustomerList.Add(Customer."No.");
        until Customer.Next() = 0;
end;
```

### ❌ When NOT to Use SetLoadFields

#### ❌ Mistake 1: Specifying FlowFields or FlowFilters

```al
// ❌ WRONG - FlowFields not supported!
var
    Customer: Record Customer;
begin
    Customer.SetLoadFields(Balance, "Balance (LCY)");  // FlowFields!
    Customer.Get(CustomerNo);  // Runtime error or returns false
end;

// ✅ CORRECT - Calculate FlowFields separately
var
    Customer: Record Customer;
begin
    Customer.SetLoadFields(Name, "E-Mail");
    Customer.Get(CustomerNo);
    Customer.CalcFields(Balance, "Balance (LCY)");  // Calculate after loading
end;
```

#### ❌ Mistake 2: Full Record Processing

```al
// ❌ WRONG - Need all fields for complex processing
procedure ProcessCustomer(var Customer: Record Customer)
begin
    Customer.SetLoadFields(Name, "E-Mail");  // Only 2 fields
    Customer.Get(CustomerNo);
    
    // Complex processing that might access ANY field
    ComplexBusinessLogic(Customer);  // Might fail if it needs other fields!
end;

// ✅ CORRECT - Load all fields for complex processing
procedure ProcessCustomer(var Customer: Record Customer)
begin
    Customer.Get(CustomerNo);  // All fields loaded
    ComplexBusinessLogic(Customer);
end;
```

## 🎯 Decision Matrix: Which Method to Use?

| Scenario                             | Method                       | Example                         |
| ------------------------------------ | ---------------------------- | ------------------------------- |
| **Checking if record exists**        | `SetBaseLoadFields()`        | `if Record.Get()` / `IsEmpty()` |
| **Counting records**                 | `SetBaseLoadFields()`        | Loop without reading fields     |
| **Foreign key validation**           | `SetBaseLoadFields()`        | `if not Customer.Get()`         |
| **Building RecordId lists**          | `SetBaseLoadFields()`        | `RecordIds.Add(Rec.RecordId)`   |
| **Reading 1-5 specific fields**      | `SetLoadFields(F1, F2, ...)` | Validation, calculations        |
| **Reading 6-10 fields**              | `SetLoadFields(F1..F10)`     | Complex validation              |
| **Reading >10 fields**               | None (all fields)            | Full record processing          |
| **Full record Insert/Modify/Delete** | None (all fields)            | Data manipulation               |
| **Passing to other procedures**      | None (all fields)            | Unknown field access            |
| **In-memory records**                | None                         | Context.GetRecord()             |
| **Record already loaded**            | None                         | No effect on memory             |

## 🚀 Performance Optimization Workflow

### Step 1: Identify Optimization Opportunities

**Run this query in your mind for EVERY database read**:

1. **Do I need to read ANY field values?**

   - ❌ No → Use `SetBaseLoadFields()`
   - ✅ Yes → Go to Step 2

1. **Which specific fields do I actually access?**

   - 1-10 fields → Use `SetLoadFields(Field1, Field2, ...)`
   - > 10 fields → Don't optimize (load all)
   - Unknown → Don't optimize (load all)

1. **Is this record already in memory?**

   - ✅ Yes (from Context, parameter, etc.) → Don't optimize
   - ❌ No (from Get/Find) → Optimize!

### Step 2: Apply Pattern

```al
// Pattern 1: Existence Check
Record.SetBaseLoadFields();
if Record.Get(Id) then ...

// Pattern 2: Specific Fields
Record.SetLoadFields(Field1, Field2, Field3);
Record.Get(Id);
DoSomething(Record.Field1, Record.Field2);

// Pattern 3: No Optimization (complex logic)
Record.Get(Id);  // All fields
ComplexProcessing(Record);
```

### Step 3: Test & Validate

**Checklist**:

- [ ] All existence checks use `SetBaseLoadFields()`
- [ ] All field-specific reads use `SetLoadFields(...)`
- [ ] No SetLoadFields on in-memory records
- [ ] No SetBaseLoadFields + field access combinations
- [ ] No FlowFields in SetLoadFields
- [ ] Performance improvement measured (if critical path)

## 📋 Common Patterns Cheat Sheet

### Pattern: Existence Check

```al
Record.SetBaseLoadFields();
if not Record.Get(Id) then
    Error('Record not found');
```

### Pattern: Counting

```al
Record.SetRange(Field, Value);
Record.SetBaseLoadFields();
Count := Record.Count();
```

### Pattern: Validation (Few Fields)

```al
Record.SetLoadFields(Field1, Field2, Field3);
Record.Get(Id);
Record.TestField(Field1);
if Record.Field2 <> Value then Error(...);
```

### Pattern: Iteration (Specific Fields)

```al
Record.SetLoadFields(Field1, Field2);
if Record.FindSet() then
    repeat
        Process(Record.Field1, Record.Field2);
    until Record.Next() = 0;
```

### Pattern: Modification (Specific Fields)

```al
Record.SetLoadFields(Field1, Field2);
if Record.FindSet(true) then  // true = modifiable
    repeat
        Record.Field1 := NewValue;
        Record.Modify();
    until Record.Next() = 0;
```

### Pattern: Complex Processing (No Optimization)

```al
Record.Get(Id);  // All fields
ComplexBusinessLogic(Record);
```

## ⚠️ Gotchas & Edge Cases

### Gotcha 1: Filtered Fields Auto-Loaded

**Fields in `SetRange()` are automatically loaded**:

```al
// Even though we only select Field2, Field1 is also loaded (filtered)
Record.SetRange(Field1, Value);  // Field1 auto-loaded (filtered)
Record.SetLoadFields(Field2);    // Field2 explicitly loaded
Record.FindSet();                // Both Field1 and Field2 loaded
```

### Gotcha 2: Order of Calls Matters

```al
// ❌ WRONG - SetRange after SetLoadFields doesn't auto-load Field1
Record.SetLoadFields(Field2);
Record.SetRange(Field1, Value);  // Field1 NOT auto-loaded!
Record.FindSet();                // Only Field2 loaded

// ✅ CORRECT - SetRange before SetLoadFields
Record.SetRange(Field1, Value);  // Field1 auto-loaded
Record.SetLoadFields(Field2);    // Field2 explicitly loaded
Record.FindSet();                // Both loaded
```

### Gotcha 3: FindSet(true) vs FindSet(false)

```al
// SetLoadFields with FindSet(true) for modification
Record.SetLoadFields(Field1, Field2);
if Record.FindSet(true) then  // true = allow Modify()
    repeat
        Record.Field1 := NewValue;
        Record.Modify();  // OK - Field1 loaded
    until Record.Next() = 0;
```

### Gotcha 4: CalcFields After SetLoadFields

```al
// FlowFields must be calculated separately
Record.SetLoadFields(Name, "E-Mail");
Record.Get(Id);
Record.CalcFields(Balance);  // Calculate FlowField after Get
```

## 🎓 Best Practices Summary

1. ✅ **Always use SetBaseLoadFields for existence checks**
1. ✅ **Always use SetLoadFields for specific field access**
1. ✅ **Never use SetLoadFields on in-memory records**
1. ❌ **Never call SetBaseLoadFields then read fields**
1. ❌ **Never call both SetLoadFields and SetBaseLoadFields**
1. ❌ **Never specify FlowFields in SetLoadFields**
1. ✅ **Always measure performance gains for critical paths**
1. ✅ **Document optimization intent in code comments**

## 📚 Additional Resources

**Essential Reading**:

- **SetLoadFields Guide** (Quick Start): https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/setloadfields
- **SetLoadFields Method** (API Reference): https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/record/record-setloadfields-method
- **SetBaseLoadFields Method** (API Reference): https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/record/record-setbaseloadfields-method
- **Partial Records Guide**: https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-partial-records
- **Performance Best Practices**: https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/performance/performance-developer
- **Record Data Type**: https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/record/record-data-type

______________________________________________________________________

**Document Version**: 1.0\
**Last Updated**: February 6, 2026\
**BC Runtime Version**: 12.0+ (SetBaseLoadFields), 6.0+ (SetLoadFields)\
**Applies To**: ALL Business Central AL Language projects
