# AL Clean Code Checklist

**Doc Type**: AL Language

A consolidated reference of all AL clean code rules, CodeCop requirements, and
common gotchas discovered during BE-terna Retail development.
Use this as a **pre-commit checklist** and onboarding reference.

______________________________________________________________________

## 1. Syntax Gotchas

### 1.1 Zero-Argument Built-in Functions Need `()` (TM #50)

**Rule**: ALL AL built-in functions require explicit parentheses.

```al
// ❌ WRONG — compiler error: "You must specify open and close parenthesis"
CashRegister."Closing Count Date Time" := CurrentDateTime;
JobEntry."Earliest Start Date/Time" := CurrentDateTime;

// ✅ CORRECT
CashRegister."Closing Count Date Time" := CurrentDateTime();
JobEntry."Earliest Start Date/Time" := CurrentDateTime();
```

| Function            | Common Use           |
| ------------------- | -------------------- |
| `CurrentDateTime()` | Timestamp fields     |
| `Today()`           | Date fields          |
| `Time()`            | Time fields          |
| `CreateGuid()`      | GUID fields          |
| `UserId()`          | Audit fields         |
| `CompanyName()`     | Company-scoped logic |
| `Database()`        | Telemetry / logging  |
| `SessionId()`       | Session tracking     |

**Detection**: `Select-String -Pattern "\b(CurrentDateTime|Today|Time|CreateGuid|UserId)\b(?!\s*\()" -Recurse`

______________________________________________________________________

## 2. CodeCop Rules

### 2.1 ALDC0001: Every `Commit()` Needs a Justification Comment

**Rule**: Every `Commit();` must have a leading or trailing comment explaining why it is required.

```al
// ❌ WRONG — ALDC0001 violation
Commit();
Page.RunModal(0, SomePage);

// ✅ CORRECT
Commit(); // Dialog cannot execute inside a write transaction — flush pending writes first.
Page.RunModal(0, SomePage);
```

**The three main patterns:**

| Situation                                         | Comment to use                                                           |
| ------------------------------------------------- | ------------------------------------------------------------------------ |
| Before `Page.RunModal()` / Confirm / Dialog       | `// Dialog cannot execute inside a write transaction.`                   |
| Before `Codeunit.Run()` for posting               | `// Codeunit.Run() requires a clean transaction — flush pending writes.` |
| After `Insert(true)` for cross-session visibility | `// Persist immediately — must be visible to other sessions.`            |

See also: TM #44 (Dialog inside transaction), `AL_CODEUNIT_RUN_AND_COMMIT_BEHAVIOR.md`

______________________________________________________________________

### 2.2 ALLC0020: No Redundant ApplicationArea on Field/Action Controls

**Rule**: When a page declares `ApplicationArea = All;` at the page level, do NOT repeat it on individual fields or actions. Fields inherit automatically — repeating it causes ALLC0020.

```al
// ❌ WRONG — ALLC0020 on every field
page 90090 "My Page" {
    ApplicationArea = All;
    layout { area(Content) { repeater(Lines) {
        field(F1; Rec.F1) { ApplicationArea = All; }  // violation
        field(F2; Rec.F2) { ApplicationArea = All; }  // violation
    }}}
}

// ✅ CORRECT — declare once at page level, fields inherit
page 90090 "My Page" {
    ApplicationArea = All;
    layout { area(Content) { repeater(Lines) {
        field(F1; Rec.F1) { }
        field(F2; Rec.F2) { }
    }}}
}
```

**Exception**: Keep field-level `ApplicationArea` ONLY when it differs from the page level (intentional override).

See: `AL_LC0020_APPLICATIONAREA_REDUNDANCY.md`, TM #51

______________________________________________________________________

### 2.3 AA0074: Label/TextConst Variable Naming Suffixes

**Rule**: All `Label` and `TextConst` variable names must end with an approved 3-letter suffix.

| Suffix | Meaning       | When to use                                               |
| ------ | ------------- | --------------------------------------------------------- |
| `Err`  | Error         | Error messages, validation failures                       |
| `Qst`  | Question      | Confirm dialogs, StrMenu options                          |
| `Msg`  | Message       | Informational messages, progress                          |
| `Lbl`  | Label/Caption | Field captions, column headers, action captions           |
| `Txt`  | Text          | Format strings, progress dialog templates                 |
| `Tok`  | Token         | Short constants (GET, PUT, HTTPS); always `Locked = true` |

```al
// ❌ WRONG — AA0074 violation (no suffix or wrong suffix)
Text001: Label 'There is nothing to release for the document.';
OneCash: Label 'Are you sure you want to close cash register?';
DiscError: Label '%1 cannot be greater than %2 in this document.';
EditDocuments: Label 'Edit Document';

// ✅ CORRECT
NothingToReleaseErr: Label 'There is nothing to release for the document.';
CloseCashRegisterQst: Label 'Are you sure you want to close cash register?';
DiscountExceededErr: Label '%1 cannot be greater than %2 in this document.';
EditDocumentsLbl: Label 'Edit Document';
```

**Decision tree:**

```text
Does it end a sentence with '.' after describing a problem?  → Err
Does it ask a question ('Are you sure...', 'Do you want...')? → Qst
Is it a column/field caption or action label?                 → Lbl
Is it a progress/status message?                              → Msg
Is it a format string template (with #1, %1, \)?             → Txt
Is it a short locked constant token?                          → Tok
```

**Also: rename for semantics** — `Text001`, `Text002` style names must be replaced
with descriptive names that reflect the content (e.g., `NothingToCreateErr`).

______________________________________________________________________

### 2.4 AA0008: Zero-Arg Procedure Calls Need `()` (all user-defined procedures)

**Rule** (extends Section 1.1 to ALL zero-arg calls, not just built-ins):
Every zero-argument procedure call — whether built-in or user-defined — must use explicit `()`.

```al
// ❌ WRONG — AA0008
if MyTable.IsEmpty then
if Rec.FindSet then
if Codeunit.Run(Codeunit::MyUnit) then

// ✅ CORRECT
if MyTable.IsEmpty() then
if Rec.FindSet() then
```

**Scope**: 396 violations across 46 files in this project.

______________________________________________________________________

### 2.5 AA0021: `var` Block Type Ordering

**Rule**: Variables in every `var` block must follow this order:
`Record` → `Codeunit` → `Integer` → `Decimal` → `Date` → `Time` → `DateTime` → `Boolean` → `Code[n]` → `Text[n]` → Labels/TextConst.

Pure refactor — no logic change. 138 violations across 73 files.

______________________________________________________________________

### 2.6 AA0005: Single Statements Always Need `begin...end`

**Rule**: Every `if`, `else`, `for`, and `while` body — even single-statement ones — must be wrapped.

```al
// ❌ WRONG — AA0005
if Condition then
    DoSomething();

// ✅ CORRECT
if Condition then begin
    DoSomething();
end;
```

72 violations across 32 files.

______________________________________________________________________

### 2.7 AA0470: Labels with Placeholders Must Have `Comment` Parameter

**Rule**: Every Label that contains `%1`, `%2`, etc. must document what each placeholder represents via the `Comment` parameter.

```al
// ❌ WRONG — AA0470
CannotExceedErr: Label '%1 cannot exceed %2.';

// ✅ CORRECT
CannotExceedErr: Label '%1 cannot exceed %2.', Comment = '%1 = field name, %2 = maximum value';
```

50 violations across 21 files.

______________________________________________________________________

### 2.8 AA0073 / AA0237: `Temp` Prefix Rules for Record Variables

**AA0073** — Temporary records MUST have the `Temp` prefix:

```al
// ❌ WRONG
var RetailLine: Record "Retail Line-RetBET" temporary;

// ✅ CORRECT
var TempRetailLine: Record "Retail Line-RetBET" temporary;
```

**AA0237** — Non-temporary records must NOT have the `Temp` prefix:

```al
// ❌ WRONG — misleads callers into thinking this is a temp buffer
var TempHeader: Record "Retail Header-RetBET";

// ✅ CORRECT
var RetailHeader: Record "Retail Header-RetBET";
```

______________________________________________________________________

### 2.9 AA0217: StrSubstNo Format String Must Be a Label

**Rule**: The format-string argument of `StrSubstNo()` must be a Label or TextConst, not a hardcoded string literal.

```al
// ❌ WRONG — AA0217
Message(StrSubstNo('Item %1 has no inventory.', ItemNo));

// ✅ CORRECT
NoInventoryMsg: Label 'Item %1 has no inventory.', Comment = '%1 = Item No.';
...
Message(StrSubstNo(NoInventoryMsg, ItemNo));
```

______________________________________________________________________

### 2.10 CodeCop Cleanup Reference

For the full 1,543-warning analysis, fix patterns, and implementation plan for this project:
👉 `docs/pending-updates/UPDATE_CODECOP_WARNINGS_CLEANUP_SPEC.md`

______________________________________________________________________

## 3. Performance Patterns

### 3.1 SetLoadFields / SetBaseLoadFields (mandatory)

See: `AL_PERFORMANCE_SETLOADFIELDS_PATTERNS.md`

```al
// Existence check — load PK only
Record.SetBaseLoadFields();
if Record.Get(Key) then ...

// Field read — load only what you need
Record.SetLoadFields(Field1, Field2);
if Record.FindSet() then ...
```

### 3.2 ReadIsolation instead of LockTable() (BC27+)

See: `AL_READISOLATION_PATTERN.md`

```al
// ❌ WRONG — deprecated
RetailLine.LockTable();

// ✅ CORRECT
RetailLine.ReadIsolation := IsolationLevel::UpdLock;
```

______________________________________________________________________

## 4. Error Handling

### 4.1 TryFunction Restrictions (TM #28)

See: `AL_TRY_FUNCTION_PATTERNS.md`

```al
// ❌ WRONG — var params + DB writes invalid in TryFunction
[TryFunction]
local procedure TryClosePayments(var Payments: Record "...") begin ... end;

// ✅ CORRECT — use Codeunit.Run() for transactional operations
if not Codeunit.Run(Codeunit::"My Posting CU", Rec) then ...
```

### 4.2 ErrorInfo Pattern (BC27+)

See: `AL_ERROR_HANDLING_ERRORINFO_BC27_PATTERN.md`

```al
// ❌ WRONG — deprecated plain Error()
Error('Something went wrong.');

// ✅ CORRECT
var
    ErrInfo: ErrorInfo;
begin
    ErrInfo.Title := SomethingWrongTitleErr;
    ErrInfo.Message := SomethingWrongErr;
    Error(ErrInfo);
end;
```

### 4.3 Codeunit Parameter Copies (TM #13)

```al
// ❌ WRONG — AL makes a COPY of codeunit parameters
procedure DoSomething(var Logger: Codeunit "Error Message Mgt.")
// Writes to copy → original Logger has nothing

// ✅ CORRECT — declare as global, access directly
var
    GlobalLogger: Codeunit "Error Message Mgt.";
```

______________________________________________________________________

## 5. Data & Table Patterns

### 5.1 Clear() vs Init() for AutoIncrement Tables (TM #34)

```al
// ❌ WRONG — Init() keeps the PK from previous Insert → duplicate key error
for i := 1 to Count do begin
    MyEntry.Init();   // PK stays as previous value!
    MyEntry.Insert(true);
end;

// ✅ CORRECT
for i := 1 to Count do begin
    Clear(MyEntry);   // Resets ALL fields including PK to 0
    MyEntry.Insert(true);
end;
```

### 5.2 ModifyAll Filter Invalidation (TM #43)

```al
// ❌ WRONG — modifying a filter-participating field first invalidates the filter
MyRec.SetRange(Status, Status::Open);
MyRec.ModifyAll(Status, Status::Closed);  // ← invalidates filter!
MyRec.ModifyAll(Description, 'Closed');   // ← finds 0 records

// ✅ CORRECT — modify filter-participating fields LAST
MyRec.SetRange(Status, Status::Open);
MyRec.ModifyAll(Description, 'Closed');   // ← non-filter field first
MyRec.ModifyAll(Status, Status::Closed);  // ← filter field last
```

______________________________________________________________________

## 6. UI Patterns

### 6.0 Choose the Correct PageType for Modal Dialogs

**Rule**: `NavigatePage` is a multi-step wizard (Back/Next/Finish) — NOT a data-entry modal.

| PageType             | Buttons                | When to use                                                |
| -------------------- | ---------------------- | ---------------------------------------------------------- |
| `StandardDialog`     | OK / Cancel            | Single-step data entry dialog opened via `Page.RunModal()` |
| `ConfirmationDialog` | Yes / No               | Yes/no confirmation or warning                             |
| `NavigatePage`       | Back / Next / Finish   | Multi-step wizard with 2+ sequential steps                 |
| `PromptDialog`       | Generate / OK / Cancel | Copilot / generative AI interaction                        |

```al
// ❌ WRONG — NavigatePage shows wizard chrome (no OK/Cancel) on a single-step form
page 90085 "Retail Opening Shift-RetBET"
{
    PageType = NavigatePage;
}

// ✅ CORRECT — StandardDialog shows OK/Cancel automatically
page 90085 "Retail Opening Shift-RetBET"
{
    PageType = StandardDialog;
}
```

The `RunModal()` check `<> Action::LookupOK` works for both (Finish and OK both return `LookupOK`),
but only `StandardDialog` shows the expected OK/Cancel buttons to the user.

See: `AL_PAGE_TYPES_MODAL_DIALOG_GUIDE.md` for full reference.

### 6.1 ToolTip on Table Fields, Not Page Controls (TM #27)

See: `AL_TOOLTIP_PATTERN.md`

```al
// ❌ WRONG — duplicates ToolTip on page control
field(MyField; Rec.MyField) { ToolTip = 'Specifies ...'; }

// ✅ CORRECT — define ToolTip on the table field only (propagates automatically)
// In Table: field(1; MyField; Text[50]) { ToolTip = 'Specifies ...'; }
// In Page:  field(MyField; Rec.MyField) { }  ← no ToolTip needed
```

### 6.2 Dialog / RunModal Cannot Run in Write Transaction (TM #44)

See: `AL_CODEUNIT_RUN_AND_COMMIT_BEHAVIOR.md`

```al
// ❌ WRONG — triggers "The operation cannot be performed in a write transaction"
Codeunit.Run(Codeunit::"Post Something", Rec);  // Inside OnRun
Page.RunModal(0, SomePage);                     // ← CRASH

// ✅ CORRECT — split data phase from UI phase
if Codeunit.Run(Codeunit::"Post Something", Rec) then
    Page.RunModal(0, SomePage);  // After Codeunit.Run returns
```

### 6.3 AllowInCustomizations on Table Fields

```al
// ❌ WRONG — causes analyzer warning when field is hidden on page
field(1; MyField; Text[50]) { }

// ✅ CORRECT (if field is hidden on some pages)
field(1; MyField; Text[50]) { AllowInCustomizations = Always; }
// Or for BC runtime 13.0+: set on table field, propagates
```

______________________________________________________________________

## 7. Testing Patterns

### 7.1 Validate() vs := in Tests (TM #35)

See: `AL_TEST_VALIDATE_VS_ASSIGN_PATTERN.md`

```al
// ❌ WRONG — Validate() fires OnValidate which can have complex side effects
Rec.Validate("Original Posted Invoice No.", InvoiceNo);  // may copy ALL lines!

// ✅ CORRECT for test setup — just set the value
Rec."Original Posted Invoice No." := InvoiceNo;
```

### 7.2 Use Library Methods, Not Fake Data (TM #11)

```al
// ❌ WRONG — fake data causes referential integrity failures
RetailLocation.Code := 'FAKE';
RetailLocation.Insert();

// ✅ CORRECT — use Library methods that create real BC records
LibraryWarehouse.CreateLocationWithInventoryPostingSetup(Location);
```

______________________________________________________________________

## 8. Pre-Commit Checklist

Before every commit, verify:

```text
□ All zero-arg built-ins use ()       → CurrentDateTime(), Today(), UserId(), etc.
□ All zero-arg user proc calls use () → IsEmpty(), FindSet(), etc. (AA0008)
□ All Commit() have a comment         → ALDC0001
□ All Label/TextConst have suffix     → AA0074: Msg/Tok/Err/Qst/Lbl/Txt
□ Labels with %n placeholders have Comment = '%1 = ...' → AA0470
□ Single if/else/for/while bodies wrapped in begin..end → AA0005
□ Temp record vars have 'Temp' prefix; non-temp don't → AA0073/AA0237
□ No LockTable() calls               → Use ReadIsolation
□ Existence checks use SetBaseLoadFields()
□ Field reads use SetLoadFields()
□ No TryFunction with var params or DB writes
□ No hardcoded user-facing text       → Use Labels
□ ToolTip defined on table field, not page control (AA0218, TM #27)
□ No redundant ApplicationArea on fields → ALLC0020 (set once at page level)
□ New object added to ALL permission sets → TM #51 (same commit!)
□ Compile with 0 errors (count "error AL" explicitly)
```

______________________________________________________________________

## Related Agnostic Documents

| Topic                                      | File                                                                               |
| ------------------------------------------ | ---------------------------------------------------------------------------------- |
| Performance: SetLoadFields                 | `AL_PERFORMANCE_SETLOADFIELDS_PATTERNS.md`                                         |
| ReadIsolation (LockTable replacement)      | `AL_READISOLATION_PATTERN.md`                                                      |
| TryFunction vs Codeunit.Run                | `AL_TRY_FUNCTION_PATTERNS.md`                                                      |
| ErrorInfo error handling                   | `AL_ERROR_HANDLING_ERRORINFO_BC27_PATTERN.md`                                      |
| Error collection pattern                   | `AL_PATTERN_ERROR_HANDLING.md`                                                     |
| ToolTip placement                          | `AL_TOOLTIP_PATTERN.md`                                                            |
| Init vs Clear (AutoIncrement)              | `AL_INIT_VS_CLEAR_AUTOINCREMENT_PATTERN.md`                                        |
| Test: Validate vs :=                       | `AL_TEST_VALIDATE_VS_ASSIGN_PATTERN.md`                                            |
| Test: Input data vs output fields (TM #53) | `docs/teachable-moments/TM_53_AL_TEST_COMPUTED_FIELDS_INPUT_NOT_OUTPUT_CONCISE.md` |
| Object ID ranges                           | `AL_OBJECT_ID_RANGE_MANAGEMENT.md`                                                 |
| Permissions                                | `AL_PERMISSIONS_AND_PERMISSION_SETS.md`                                            |
| Commit + Codeunit.Run behavior             | `AL_CODEUNIT_RUN_AND_COMMIT_BEHAVIOR.md`                                           |
| ApplicationArea redundancy (ALLC0020)      | `AL_LC0020_APPLICATIONAREA_REDUNDANCY.md`                                          |
| CodeCop full cleanup spec                  | `docs/pending-updates/UPDATE_CODECOP_WARNINGS_CLEANUP_SPEC.md`                     |

______________________________________________________________________

*Last updated: 2026-04-30*
