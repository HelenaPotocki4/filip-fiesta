# FEATURE: AL Knowledge Base Expansion — 18 New Articles

| Field | Value |
|-------|-------|
| **Title** | AL Language Knowledge Base Expansion |
| **Date** | 2026-05-29 |
| **Status** | Planned |
| **Priority** | High |
| **Spec File** | `FEATURE_AL_KNOWLEDGE_BASE_EXPANSION_SPEC.md` |
| **Effort Estimate** | ~14–18 hours (18 articles × 45–60 min each) |

---

## Overview

### Problem Statement

The knowledge base currently contains **40 AL articles** covering foundational topics. Research of Microsoft Learn and ALGuidelines.dev identified **18 significant gaps** — topics that BC developers look up daily but have no article for. These gaps span language architecture, performance, observability, robustness, and integration patterns.

### Goals

1. Add 18 new AL knowledge articles to `.github/docs/new-knowledge/al/`
2. Update `INDEX.md` — statistics and 18 new rows (139 → 157 articles)
3. Update `KNOWLEDGE_CONTENT_MAP.md` — add entries to BC AL Language section
4. Each article must be self-contained: implementer needs NO external research

### Non-Goals

- Modifying or replacing existing AL articles
- Adding non-AL topics
- Updating copilot-instructions.md (separate spec if needed)

### Article Batches

| Batch | Theme | Count |
|-------|-------|-------|
| 1 | Language Architecture | 4 |
| 2 | Performance | 5 |
| 3 | Observability & Robustness | 5 |
| 4 | Integration & API | 4 |
| **Total** | | **18** |

### Implementation Order

Implement batches in order. Within each batch, articles are independent and can be created in any order.

### File Naming Convention

All files go in `.github/docs/new-knowledge/al/` with `UPPERCASE_UNDERSCORE.md` naming.

---

## Article Format Reference

Every article must follow the template at `.github/docs/new-knowledge/_KNOWLEDGE_TEMPLATE.md`. Required sections:

```
# [Title]

**Category**: Pattern|Workaround|Solution|Best Practice|Bug Fix|Other
**Date Added**: 2026-05-29
**Status**: Active
**Tags**: [tag1, tag2, ...]

---

## Overview
## Problem Statement
## Solution
## Examples
## Use Cases
## Related Knowledge
## References
```

All AL code blocks use ` ```al ` language fence. Date Added for all new articles: `2026-05-29`.

---

## Spec Creation Plan (10 Chunks)

This spec was created in 10 chunks per the project's chunked-creation rule for large specs (>800 lines):

- Chunk 1: Header + Overview (this section)
- Chunk 2: Batch 1 — Language Architecture (Articles 1–2)
- Chunk 3: Batch 1 — Language Architecture (Articles 3–4)
- Chunk 4: Batch 2 — Performance (Articles 5–6)
- Chunk 5: Batch 2 — Performance (Articles 7–9)
- Chunk 6: Batch 3 — Observability & Robustness (Articles 10–11)
- Chunk 7: Batch 3 — Observability & Robustness (Articles 12–14)
- Chunk 8: Batch 4 — Integration & API (Articles 15–18)
- Chunk 9: INDEX.md update instructions
- Chunk 10: KNOWLEDGE_CONTENT_MAP.md update + validation checklist

---

## BATCH 1: Language Architecture

### Article 1 — `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md`

**Category**: Pattern
**Tags**: AL Language, Business Central, Interface, Enum, Polymorphism, Architecture, Modern AL

#### Content Outline

**Overview (1–2 sentences)**
The interface + extensible enum pattern is the primary modern AL architectural mechanism for polymorphism. It eliminates if/case dispatch chains, enables third-party extensions to add behaviors without modifying existing code, and makes logic swappable for testing.

**Problem Statement**
- What problem: Dispatch chains (`case ShippingMethod of ShippingMethod::Standard: ...; ShippingMethod::Express: ...;`) are closed to extension. A third-party app cannot add a new shipping method without modifying the dispatch codeunit.
- When it occurs: Any time behavior varies by a field value (type, method, strategy) and the system must be extensible.
- Impact: Extension authors cannot add new variants; every change requires modifying the core codeunit; unit testing requires real enum values.

**Solution — Three-Part Setup**

Step 1 — Declare the interface:
```al
interface "IShippingMethod"
{
    procedure GetDescription(): Text;
    procedure CalculateCost(Qty: Decimal): Decimal;
}
```

Step 2 — Declare an extensible enum with `Implementation`:
```al
enum 50100 "Shipping Method" implements "IShippingMethod"
{
    Extensible = true;

    value(0; Standard)
    {
        Caption = 'Standard';
        Implementation = "IShippingMethod" = "Standard Shipping CU";
    }
    value(1; Express)
    {
        Caption = 'Express';
        Implementation = "IShippingMethod" = "Express Shipping CU";
    }
}
```

Step 3 — Each implementation codeunit declares `implements`:
```al
codeunit 50101 "Standard Shipping CU" implements "IShippingMethod"
{
    procedure GetDescription(): Text
    begin
        exit('Standard (5–7 days)');
    end;

    procedure CalculateCost(Qty: Decimal): Decimal
    begin
        exit(Qty * 1.5);
    end;
}
```

Step 4 — Dispatch without case/if:
```al
var
    ShippingMethod: Enum "Shipping Method";
    Handler: Interface "IShippingMethod";
    Cost: Decimal;
begin
    ShippingMethod := Rec."Shipping Method";
    Handler := ShippingMethod;                        // Assigns interface impl automatically
    Cost := Handler.CalculateCost(Rec.Quantity);
end;
```

**Testability**
Assign a mock codeunit to a test enum value. The mock implements the interface and returns controlled values without calling real logic.

**Anti-Pattern to Document**
```al
// BAD — closed to extension, third-party apps cannot add a new method
case Rec."Shipping Method" of
    "Shipping Method"::Standard:
        Cost := Rec.Quantity * 1.5;
    "Shipping Method"::Express:
        Cost := Rec.Quantity * 4.0;
end;
```

**Key Points**
- `Extensible = true` is required on the enum (it is the default, but be explicit)
- Every enum value must declare an `Implementation` for each interface the enum implements
- Do NOT add methods to a published interface — AppSourceCop rule AS0066 flags this as a breaking change
- From 2024 wave 2 (BC25+): use interface extensions (`interfaceextension`) to add new methods without breaking existing implementers
- The enum type and the interface type must be referenced using the same name string consistently

**Use Cases**
- Use when: varying behavior by type/method/strategy that must be extensible by third parties
- Use when: replacing any `case FieldValue of ... end;` dispatch in a published module
- Use when: logic needs to be swappable in tests
- Don't use when: behavior will never vary (single fixed implementation)
- Don't use when: the enum is not extensible (legacy Option field)

**Related Knowledge**
- `AL_OBJECT_TYPES_REFERENCE.md` — codeunit, enum, interface object types
- `AL_DIRECT_CALLS_VS_EVENTSUBSCRIBERS_PATTERN.md` — same-app extensibility decisions
- `AL_MODERN_DATA_TYPES_GUIDE.md` — enum vs Option preference

**References**
- Microsoft Learn: "Interfaces in AL" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-interfaces-in-al
- AppSourceCop AS0066: Adding interface methods is a breaking change
- ALGuidelines.dev: Enum + Interface pattern

---

### Article 2 — `AL_OBJECT_TYPES_REFERENCE.md`

**Category**: Other (Guide)
**Tags**: AL Language, Business Central, Object Types, Reference, Codeunit SubTypes, Table, Page, Enum, Interface, Query

#### Content Outline

**Overview**
Complete reference of every AL object type with key properties, snippets, and sub-type variants. Use this as a quick lookup when creating a new object or choosing the right object type.

**Problem Statement**
- What problem: Developers starting a new object must remember the correct syntax, available sub-types, and which properties are mandatory.
- When it occurs: Any time a new AL file is created.
- Impact: Wrong object type chosen; missing required properties; deprecated syntax used (e.g., `DefaultLayout` instead of `rendering`).

**Solution — Complete Object Type Reference**

Organize as a reference table plus per-type detail:

**Table of All Object Types**

| Object Type | Extension Type | Snippet | Extensible Default |
|-------------|---------------|---------|-------------------|
| table | tableextension | ttable | true |
| page | pageextension | tpage / tpageext | true |
| codeunit | (none) | tcodeunit | n/a |
| report | reportextension | treport | true |
| query | (none) | tquery | n/a |
| xmlport | (none) | txmlport | n/a |
| enum | enumextension | tenum / tenumext | true |
| interface | interfaceextension (BC25+) | — | n/a |
| permissionset | permissionsetextension | — | n/a |

**Per-Type Detail**

*codeunit*
```al
codeunit 50100 "My Codeunit"
{
    // SubType options:
    // Normal (default) — business logic
    // Test — test codeunit; methods decorated with [Test]
    // TestRunner — runs test codeunits; OnBeforeTestRun / OnAfterTestRun triggers
    // Install — OnInstallAppPerCompany / OnInstallAppPerDatabase triggers
    // Upgrade — OnUpgradePerCompany / OnUpgradePerDatabase triggers

    SubType = Normal;

    // TableNo enables Codeunit.Run(Record) pattern:
    TableNo = "Sales Header";

    trigger OnRun()
    begin
        // Called by Codeunit.Run(Codeunit::"My Codeunit", Rec)
    end;
}
```

*report — modern rendering syntax (NOT deprecated)*
```al
report 50100 "My Report"
{
    UsageCategory = ReportsAndAnalysis;
    ApplicationArea = All;
    DefaultRenderingLayout = ExcelLayout;    // <-- correct, replaces DefaultLayout

    rendering
    {
        layout(ExcelLayout)
        {
            Type = Excel;
            LayoutFile = 'MyReport.xlsx';
            Caption = 'Excel Layout';
        }
        layout(WordLayout)
        {
            Type = Word;
            LayoutFile = 'MyReport.docx';
        }
    }

    dataset { ... }
    requestpage { ... }
}
```
Deprecated properties to never use: `DefaultLayout`, `RDLLayout`, `WordLayout` (direct property) — replaced by `rendering` block with `DefaultRenderingLayout`.

*query*
```al
query 50100 "My Query"
{
    QueryType = Normal;          // or API
    DataAccessIntent = ReadOnly; // routes to read replica
    UsageCategory = ReportsAndAnalysis;

    elements
    {
        dataitem(SalesHeader; "Sales Header") { ... }
    }
}
```

*enum*
```al
enum 50100 "My Enum"
{
    Extensible = true;

    value(0; None) { Caption = 'None'; }
    value(1; Active) { Caption = 'Active'; }
    // AppSourceCop AS0087: captions must not contain commas
    // Ordinal IDs must be unique; IntelliSense suggests the next ordinal
}
```

*interface (BC19+)*
```al
interface "IMyInterface"
{
    procedure DoSomething(): Boolean;
    // Never add methods after publishing — AS0066 breaking change
    // Use interfaceextension (BC25+) to add new methods safely
}
```

**Key Points**
- `Extensible = true` is the default for table, page, report, enum — make it explicit in code
- Codeunit SubTypes Install and Upgrade are mutually exclusive in a single codeunit
- `TestRunner` codeunits run other `Test` codeunits via `OnBeforeTestRun`/`OnAfterTestRun`
- Always use `rendering` block for reports, never deprecated direct layout properties
- Query `DataAccessIntent = ReadOnly` routes to a read replica (see `AL_PERFORMANCE_READ_SCALEOUT.md`)

**Use Cases**
- Use when: creating any new AL object — as a syntax reference
- Use when: reviewing object type property correctness
- Don't use as: a tutorial — this is a reference, not a walkthrough

**Related Knowledge**
- `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md` — interface + enum usage
- `AL_PERFORMANCE_READ_SCALEOUT.md` — DataAccessIntent on query/report
- `AL_QUERY_OBJECT_GUIDE.md` — detailed query patterns
- `AL_API_PAGE_BEST_PRACTICES.md` — API page type specifics

**References**
- Microsoft Learn: "AL Object Types" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-al-object-types
- Microsoft Learn: "Report Rendering" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-report-object
- AppSourceCop AS0087: No commas in enum captions

---

### Article 3 — `AL_MODERN_DATA_TYPES_GUIDE.md`

**Category**: Best Practice
**Tags**: AL Language, Business Central, TextBuilder, Dictionary, List, Media, MediaSet, NumberSequence, Performance, Modern AL

#### Content Outline

**Overview**
Five modern AL data types replace older workarounds that are slower, harder to read, or have extension limitations. Apply these when writing new AL code or refactoring old patterns.

**Problem Statement**
- What problem: Legacy patterns (string `+=` concatenation in loops, temp tables for in-memory sets, Option fields, Blob for images, custom number generation with locks) are either slow, non-extensible, or unnecessarily complex.
- When it occurs: Performance-sensitive code, new field/table design, sequential number generation.
- Impact: Slower runtime, lock contention, inability for third parties to extend behavior.

**Solution — Five Modern Data Types**

**1. TextBuilder** — replaces string `+=` concatenation
```al
var
    TB: TextBuilder;
    Result: Text;
begin
    TB.Append('Hello');
    TB.Append(', ');
    TB.AppendLine('World');          // Appends + newline
    TB.Append(Format(Rec."No."));
    Result := TB.ToText();
end;
```
Rules:
- Use TextBuilder for 5 or more concatenations, or any concatenation in a loop
- `+=` on large strings is O(n²) due to string copying; TextBuilder is O(n)
- Also preferred over `BigText` for most scenarios; BigText is only needed for very large strings (>2 MB)

**2. Dictionary of [K, V]** — O(1) key-value lookup
```al
var
    ItemCache: Dictionary of [Code[20], Decimal];
    ItemNo: Code[20];
    Price: Decimal;
begin
    // Add
    ItemCache.Add(ItemNo, Price);

    // Lookup (safe pattern — always check ContainsKey first)
    if ItemCache.ContainsKey(ItemNo) then
        Price := ItemCache.Get(ItemNo)
    else begin
        // fetch from DB and populate cache
        ItemCache.Add(ItemNo, Price);
    end;

    // Keys and values
    foreach ItemNo in ItemCache.Keys() do
        Price := ItemCache.Get(ItemNo);
end;
```

**3. List of [T]** — ordered in-memory collections
```al
var
    PostingDates: List of [Date];
    D: Date;
begin
    PostingDates.Add(WorkDate());
    PostingDates.Add(WorkDate() + 1);

    foreach D in PostingDates do
        ProcessDate(D);

    // Contains, Remove, Count
    if PostingDates.Contains(WorkDate()) then
        PostingDates.Remove(WorkDate());

    Message('Count: %1', PostingDates.Count());
end;
```
Rules:
- Use List of [T] instead of a temp table when you only need ordered storage without filtering, sorting, or field-level access
- Temp tables are still preferred when you need filters, ranges, or AL record operations

**4. Enum vs Option** — always prefer enum for new development
```al
// BAD — Option field is not extensible by other extensions
field(50100; "Shipping Method"; Option)
{
    OptionMembers = Standard,Express,Overnight;
    OptionCaption = 'Standard,Express,Overnight';
}

// GOOD — Enum can be extended by enumextension
field(50100; "Shipping Method"; Enum "Shipping Method")
{
    Caption = 'Shipping Method';
}
```

**5. NumberSequence** — non-blocking sequential numbers
```al
var
    NextNo: BigInteger;
begin
    // Creates sequence if it doesn't exist; returns next value
    NextNo := NumberSequence.Next('MyApp_OrderSeq', 1);

    // With explicit starting value (first call only matters)
    if not NumberSequence.Exists('MyApp_OrderSeq') then
        NumberSequence.Insert('MyApp_OrderSeq', 1000, 1, true);  // start=1000, step=1, cyclic=true

    NextNo := NumberSequence.Next('MyApp_OrderSeq', 1);
end;
```
Rules:
- NumberSequence is non-blocking — no row lock on a counter table
- Allows gaps (unlike No. Series which is gap-free)
- Use when: high-volume inserts where sequential numbering is a bottleneck
- Do NOT use when: regulatory or audit requirements mandate gap-free numbering (use standard No. Series)

**Bonus — Media/MediaSet vs Blob for images**
- `Media` and `MediaSet` fields generate server-side thumbnails, are cached on the client, and render in BC pages without custom code
- `Blob` fields for images require manual stream handling and no automatic thumbnailing
- Prefer `Media` for single images, `MediaSet` for multiple images on a record

**Use Cases**
- TextBuilder: any loop building a string; report body assembly; XML/JSON construction
- Dictionary: caching DB lookups in a loop; grouping/aggregation without temp tables
- List: collecting IDs, dates, or codes to process; passing collections between procedures
- Enum: any field that holds a set of named values — replaces Option on all new fields
- NumberSequence: bulk insert scenarios where No. Series locking is a measured bottleneck

**Related Knowledge**
- `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md` — enum + interface pattern
- `AL_PERFORMANCE_TABLE_EXTENSION_SQL.md` — data type design affects query cost
- `AL_LOCKING_PATTERNS.md` — NumberSequence vs LockTable for serial numbers

**References**
- Microsoft Learn: "TextBuilder Data Type" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/textbuilder/textbuilder-data-type
- Microsoft Learn: "Dictionary Data Type" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/dictionary/dictionary-data-type
- Microsoft Learn: "NumberSequence Data Type" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/numbersequence/numbersequence-data-type

---

### Article 4 — `AL_WITH_STATEMENT_DEPRECATION.md`

**Category**: Workaround
**Tags**: AL Language, Business Central, with Statement, Deprecated, Refactoring, Naming Ambiguity, Code Quality

#### Content Outline

**Overview**
The `with` statement has been deprecated in AL since 2020 wave 2. The compiler now issues a warning (CodeCop AA0036); a future release will make it a compiler error. All new code must avoid `with`, and existing uses should be refactored.

**Problem Statement**
- What problem: When multiple extensions add fields to the same table, `with Rec do` creates naming ambiguity — the compiler cannot determine which extension's field is meant. Behavior is undefined and can change between compiler versions.
- When it occurs: Any `with Rec do begin ... end;` block on an extended table.
- Impact: Compiler ambiguity errors when two extensions have fields with the same name; silent behavior changes between compiler versions; CodeCop AA0036 warning on every occurrence.

**Solution**

Simple mechanical refactor — replace implicit with explicit qualification:

```al
// BEFORE (deprecated — triggers AA0036)
with Rec do begin
    "No." := GetNextNo();
    "Customer No." := CustomerNo;
    "Posting Date" := WorkDate();
    Insert(true);
end;

// AFTER (correct)
Rec."No." := GetNextNo();
Rec."Customer No." := CustomerNo;
Rec."Posting Date" := WorkDate();
Rec.Insert(true);
```

For nested `with` (two records):
```al
// BEFORE (two-level with — completely ambiguous)
with SalesHeader do
    with SalesLine do begin
        "Document Type" := SalesHeader."Document Type";
        "Document No." := "No.";  // Which "No."? Ambiguous!
    end;

// AFTER
SalesLine."Document Type" := SalesHeader."Document Type";
SalesLine."Document No." := SalesHeader."No.";
```

**Finding All Usages**
- CodeCop rule AA0036 flags every `with` statement — enable CodeCop in `ruleset.json`
- Search codebase: `with \w+ do` regex in VS Code to find all occurrences
- Each occurrence must be refactored before the `with` keyword becomes a hard error

**Suppression During Migration (Temporary Only)**
If a large file needs gradual migration, suppress AA0036 at the block level:
```al
#pragma warning disable AA0036
with Rec do begin
    // ... legacy code being migrated
end;
#pragma warning restore AA0036
```
This suppression is ONLY acceptable during a planned migration sprint. It must not remain in committed code long-term.

**Key Points**
- AA0036 is currently a warning; it will become a compiler error in a future BC release
- Never introduce NEW `with` statements in any code written after 2020 wave 2
- The refactor is purely mechanical — no behavior change
- VS Code snippet `tfield` does not generate `with` — it is already safe
- The `with` deprecation affects AL only; C/AL (old language) used `with` extensively

**Use Cases**
- Use when: migrating any existing AL codeunit that still has `with` statements
- Use when: setting up a linting pipeline — enable AA0036 to discover all occurrences
- Don't suppress permanently — it is a code quality debt accumulation

**Related Knowledge**
- `AL_ALCOPS_COMPILATION_RULES.md` — CodeCop rule configuration
- `AL_CLEAN_CODE_CHECKLIST.md` — pre-commit checklist including `with` check

**References**
- Microsoft Learn: "Deprecating the With Statement" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-with-statement
- CodeCop Rule AA0036: "Do not use with statement"
- BC 2020 Wave 2 Release Notes — with statement deprecation announcement

---

## BATCH 2: Performance

### Article 5 — `AL_PERFORMANCE_ASYNC_EXECUTION_PATTERNS.md`

**Category**: Pattern
**Tags**: AL Language, Business Central, Async, Page Background Task, Session.StartSession, TaskScheduler, Job Queue, Performance, Background Processing

#### Content Outline

**Overview**
BC provides four distinct mechanisms for deferring or parallelizing work. Each has different capabilities, constraints, and ideal use cases. Choosing the wrong mechanism leads to blocked UI, lost work on server restart, or unnecessary complexity.

**Problem Statement**
- What problem: Long-running operations (report generation, external API calls, KPI calculations) block the AL session and make the UI unresponsive. Developers attempt workarounds that are either not safe or not durable.
- When it occurs: Any operation >1–2 seconds on a UI page; recurring scheduled work; fire-and-forget integrations.
- Impact: Slow page load, user frustration, timeouts.

**Solution — Four Async Mechanisms**

**Decision Table**

| Method | Can Write DB | Same Server | Survives Restart | Cancelable | Best For |
|--------|-------------|-------------|-----------------|-----------|---------|
| Page Background Task | NO (read-only) | YES | NO | YES | Cue/KPI on live page |
| Session.StartSession | YES | YES | NO | NO | Fire-and-forget, same tier |
| TaskScheduler.CreateTask | YES | Any | YES | NO | Deferred work, restart-safe |
| Job Queue Entry | YES | Any | YES | YES (built-in) | Scheduled/recurring with log |

**Method 1: Page Background Task**
```al
// On the page — trigger in OnAfterGetRecord or OnOpenPage
var
    TaskId: Integer;
    Params: Dictionary of [Text, Text];
begin
    Params.Add('CustomerNo', Rec."No.");
    CurrPage.EnqueueBackgroundTask(
        TaskId,
        Codeunit::"Customer KPI Task",
        Params,
        5000,                                    // timeout ms
        PageBackgroundTaskErrorLevel::Warning);  // error level if it fails
end;

// Page triggers to handle result
trigger OnPageBackgroundTaskCompleted(TaskId: Integer; Results: Dictionary of [Text, Text])
var
    Balance: Decimal;
begin
    if Results.ContainsKey('Balance') then begin
        Evaluate(Balance, Results.Get('Balance'));
        Rec.Balance := Balance;            // Update display value
        CurrPage.Update(false);
    end;
end;

trigger OnPageBackgroundTaskError(TaskId: Integer; ErrorCode: Text; ErrorText: Text; ErrorCallStack: Text; var IsHandled: Boolean)
begin
    // Show warning or silently ignore — do NOT Error() here
    IsHandled := true;
end;
```

The background task codeunit runs in a READ-ONLY context:
```al
codeunit 50200 "Customer KPI Task"
{
    trigger OnRun()
    var
        Params: Dictionary of [Text, Text];
        Results: Dictionary of [Text, Text];
        CustomerNo: Code[20];
        Balance: Decimal;
    begin
        // Params passed via background task binding — read from page
        // Do read-only work; return via Results
        Results.Add('Balance', Format(Balance));
        Page.SetBackgroundTaskResult(Results);
    end;
}
```

**Method 2: Session.StartSession**
```al
var
    SessionId: Integer;
    MyRec: Record "My Table";
begin
    // Starts a new AL session on the same server tier
    // Cannot pass a return value back to the caller
    Session.StartSession(
        SessionId,
        Codeunit::"My Background Logic",
        CompanyName,
        MyRec);         // Record passed by value — snapshot at call time
end;
```
Constraints: no return value, no cancel, not restart-safe, same server tier only.

**Method 3: TaskScheduler.CreateTask**
```al
var
    RecRef: RecordRef;
begin
    RecRef.GetTable(MyRec);
    TaskScheduler.CreateTask(
        Codeunit::"My Deferred Task",       // Task codeunit
        Codeunit::"My Task Error Handler",  // Error handler codeunit (0 = none)
        true,                               // IsReady — schedule immediately
        CompanyName,
        CurrentDateTime() + 60000,          // NotBefore — run 1 minute from now
        RecRef.RecordId());                 // RecordId passed to task
end;
```
The task codeunit's `OnRun` trigger receives the RecordId. Tasks survive server restarts.

**Method 4: Job Queue Entry**
Insert a `Job Queue Entry` record pointing to a codeunit:
- `Object Type to Run = Codeunit`, `Object ID to Run = Codeunit::"My Job"`
- Set `Earliest Start Date/Time`, `Recurring Job`, `No. of Minutes between Runs`
- Built-in retry, logging, cancellation via Job Queue Entries page
- Best for scheduled recurring work (nightly processing, hourly sync)

**Key Points**
- Page Background Task is the ONLY method that is safe for live page refresh without blocking
- TaskScheduler tasks survive server restarts; Session.StartSession does not
- Never call `CurrPage.Update()` from a background task — it runs in a separate session

**Use Cases**
- Page Background Task: cue counts, KPI totals, fact box data that should load after the page opens
- Session.StartSession: fire-and-forget email sending, lightweight logging operations
- TaskScheduler: document posting deferred to off-hours, retry-safe external API calls
- Job Queue: nightly batch, hourly data sync, recurring report generation

**Related Knowledge**
- `AL_PERFORMANCE_PAGE_PATTERNS.md` — avoiding CalcFields in OnAfterGetRecord
- `AL_LOCKING_PATTERNS.md` — concurrency in async sessions

**References**
- Microsoft Learn: "Page Background Tasks" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-page-background-tasks
- Microsoft Learn: "Task Scheduler" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-task-scheduler
- Microsoft Learn: "Job Queue" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-job-queue

---

### Article 6 — `AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md`

**Category**: Best Practice
**Tags**: AL Language, Business Central, Event Subscribers, ModifyAll, DeleteAll, Performance, Table Events, Row-by-Row

#### Content Outline

**Overview**
Subscribing to table insert, modify, delete, or rename events forces the platform to switch from bulk SQL operations to row-by-row processing. A single event subscription on a high-volume table can turn a 1-statement SQL operation into 10,000 statements.

**Problem Statement**
- What problem: `ModifyAll` and `DeleteAll` execute as a single SQL statement by default. If any extension subscribes to the corresponding table events, the platform must iterate record-by-record to fire the event for each row.
- When it occurs: Any table that has table event subscribers, when `ModifyAll` or `DeleteAll` is called on it.
- Impact: Severe performance regression on high-volume tables (G/L Entry, Item Ledger Entry, Sales Line, etc.). 10,000 records = 10,000 SQL statements instead of 1.

**Solution**

**Events that trigger row-by-row execution (on ModifyAll/DeleteAll)**
When ANY extension in the environment subscribes to these events on a table, bulk operations degrade:
- `OnBeforeInsert` / `OnAfterInsert`
- `OnBeforeModify` / `OnAfterModify`
- `OnBeforeDelete` / `OnAfterDelete`
- `OnBeforeRename` / `OnAfterRename`

**Audit Strategy**
Find all table event subscriptions in your app:
```al
// Search pattern in VS Code: Ctrl+Shift+F
// Pattern: [EventSubscriber(ObjectType::Table
// This finds all table event subscribers — review each for high-volume table necessity
```

**Decision Checklist for Each Table Event Subscription**
1. Is the target table high-volume (G/L Entry, Item Ledger, Sales Line, etc.)?
2. Is this subscription truly needed for every row, or only for process boundaries?
3. Can the subscription be replaced with an IntegrationEvent on the posting codeunit?

**Preferred Alternative — Process Boundary Events**
```al
// BAD — fires for every row modified by ModifyAll on Sales Line
[EventSubscriber(ObjectType::Table, Database::"Sales Line", 'OnAfterModify', '', true, true)]
local procedure SalesLine_OnAfterModify(var Rec: Record "Sales Line")
begin
    SyncToExternalSystem(Rec);
end;

// GOOD — fires once per sales order post, not per line
[EventSubscriber(ObjectType::Codeunit, Codeunit::"Sales-Post", 'OnAfterPostSalesOrder', '', true, true)]
local procedure SalesPost_OnAfterPostSalesOrder(var SalesHeader: Record "Sales Header")
begin
    SyncToExternalSystem(SalesHeader);
end;
```

**When Table Events Are Unavoidable**
- Document the performance impact in a code comment
- Add a telemetry note via `Session.LogMessage` at Verbosity::Verbose for batch processing paths
- Consider limiting the subscription with a filter: `EventSubscriberInstance = StaticAutomatic` and early-exit conditions

**Key Points**
- The performance impact only occurs if a subscriber is active — removing the subscription restores bulk operation performance
- The degradation is NOT limited to your own code — any extension in the tenant's environment causes it
- `SetFilter` on the source record does NOT prevent the row-by-row switch — the platform still iterates all rows to evaluate each subscriber
- Subscribers on low-volume tables (e.g., Setup tables, Customer table) have negligible impact

**Use Cases**
- Use (table events): audit logging where every row change must be captured individually
- Use (table events): triggers that must act on specific field values that vary per row
- Don't use (table events): when a process-level event on the calling codeunit would suffice
- Don't use (table events): on G/L Entry, Item Ledger Entry, Value Entry, Sales Line, Purchase Line without documented justification

**Related Knowledge**
- `AL_PERFORMANCE_PAGE_PATTERNS.md` — other row-by-row anti-patterns
- `AL_EVENT_SYSTEM_GUIDE.md` — full event system reference
- `AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md` — logging performance impact

**References**
- Microsoft Learn: "Performance in Business Central" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/performance/performance-developer
- Microsoft Learn: "AL Table Events" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-event-types

---

### Article 7 — `AL_PERFORMANCE_PAGE_PATTERNS.md`

**Category**: Best Practice
**Tags**: AL Language, Business Central, Page Performance, FlowField, CalcFields, OnAfterGetRecord, CurrPage.Update, Background Task, ClientType, Performance

#### Content Outline

**Overview**
Five common page performance anti-patterns that cause slow list rendering, excessive database calls, or unnecessary page re-renders. Each has a specific, mechanical fix.

**Problem Statement**
- What problem: Page loads slowly, lists take seconds to scroll, or Role Centers feel sluggish.
- When it occurs: FlowFields on list pages, CalcFields in OnAfterGetRecord, CurrPage.Update in record triggers, OData clients hitting UI triggers.
- Impact: Every row in a list compounds the performance hit — 100 rows × 100 ms = 10 seconds.

**Solution — Five Anti-Patterns and Their Fixes**

**Anti-Pattern 1: Hidden FlowField Still Calculates**
```al
// BAD — FlowField calculates even when Visible = false
field(50100; "Total Sales"; Decimal)
{
    FieldClass = FlowField;
    CalcFormula = Sum("Sales Line".Amount where ("Sell-to Customer No." = field("No.")));
    Visible = false;       // Does NOT prevent calculation
}

// GOOD — Remove the field from the page definition entirely if it is never shown
// If conditionally shown: use Visible = IsShown; and ensure IsShown is false by default
```
Rule: Remove unused FlowField columns from the page definition. Hiding them is not enough.

**Anti-Pattern 2: CalcFields in OnAfterGetRecord**
```al
// BAD — runs one CalcFields SQL query per row in the list
trigger OnAfterGetRecord()
begin
    Rec.CalcFields("Balance (LCY)");  // Fires for every row — catastrophic on large lists
end;

// GOOD option 1: Move to OnAfterGetCurrRecord (fires once, for the current record only)
trigger OnAfterGetCurrRecord()
begin
    Rec.CalcFields("Balance (LCY)");
end;

// GOOD option 2: Use a FlowField on the page field (platform handles batching)
// GOOD option 3: Use a Page Background Task for async KPI loading
```

**Anti-Pattern 3: CurrPage.Update in OnAfterGetRecord**
```al
// BAD — triggers a page re-render for every row during list load
trigger OnAfterGetRecord()
begin
    MyVisibilityFlag := Rec."Status" = Rec."Status"::Open;
    CurrPage.Update(false);   // Re-renders the page — never call this per-row
end;

// GOOD — set the flag only; the field binding updates automatically
trigger OnAfterGetRecord()
begin
    MyVisibilityFlag := Rec."Status" = Rec."Status"::Open;
    // No CurrPage.Update needed — page renders based on current field values
end;
```

**Anti-Pattern 4: Role Center Cues Block Page Open**
```al
// BAD — Cue calculations run synchronously, blocking page open
trigger OnOpenPage()
begin
    CalcOpenOrderCount();   // Slow FlowField calc — blocks until done
end;

// GOOD — enqueue as background task so page opens immediately
trigger OnOpenPage()
var
    TaskId: Integer;
    Params: Dictionary of [Text, Text];
begin
    CurrPage.EnqueueBackgroundTask(TaskId, Codeunit::"My Cue Calc", Params, 10000, PageBackgroundTaskErrorLevel::Warning);
end;
```

**Anti-Pattern 5: UI Triggers Fire for OData/API Clients**
```al
// BAD — defaulting logic fires for every OData GET request (no UI needed)
trigger OnAfterGetRecord()
begin
    SetDefaultShippingMethod();   // Expensive lookup — meaningless for API clients
end;

// GOOD — skip UI-only logic for non-UI clients
trigger OnAfterGetRecord()
begin
    if CurrClientType() in [ClientType::ODataV4, ClientType::Api] then
        exit;
    SetDefaultShippingMethod();
end;
```

**Key Points**
- `OnAfterGetRecord` fires once per row in a list — anything expensive in it is multiplied by the record count
- `OnAfterGetCurrRecord` fires once for the currently selected row only — safe for CalcFields
- `Visible = false` on a FlowField does NOT prevent calculation — remove the field entirely
- `CurrPage.Update(false)` (without save) still forces a page refresh — never in OnAfterGetRecord

**Use Cases**
- Apply these patterns: when reviewing any list page with FlowFields or expensive triggers
- Apply: any Role Center page with Cue groups
- Apply: any page exposed as a web service or OData endpoint

**Related Knowledge**
- `AL_PERFORMANCE_ASYNC_EXECUTION_PATTERNS.md` — background tasks for cue calculations
- `AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md` — row-by-row cost of table events
- `AL_API_PAGE_BEST_PRACTICES.md` — dedicated API pages vs UI pages for OData

**References**
- Microsoft Learn: "Page Performance" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/performance/performance-developer#al-code-and-the-runtime
- Microsoft Learn: "ClientType Enum" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/clienttype/clienttype-option

---

### Article 8 — `AL_PERFORMANCE_READ_SCALEOUT.md`

**Category**: Pattern
**Tags**: AL Language, Business Central, DataAccessIntent, ReadOnly, Read Scale-Out, Replica, Query, Report, API Page, Performance

#### Content Outline

**Overview**
`DataAccessIntent = ReadOnly` routes a query, report, or API page to a read replica database, offloading analytics and export workloads from the primary transaction database. This is a single-property change that can dramatically reduce primary DB load for reporting scenarios.

**Problem Statement**
- What problem: Reporting queries, Power BI data feeds, and analytics run against the primary transaction database, competing with live posting and UI operations for database resources.
- When it occurs: Any heavy read workload — Power BI reports, OData analytics feeds, large data export reports.
- Impact: Reporting slows posting; posting slows reports; contention under load.

**Solution**

**Supported Object Types**
`DataAccessIntent = ReadOnly` is supported on:
- `query` objects
- `report` objects
- API pages (`PageType = API`)

It is NOT supported on: regular Card/List pages, codeunits, or xmlports.

**Query with ReadOnly**
```al
query 50100 "Sales Analytics"
{
    QueryType = Normal;
    DataAccessIntent = ReadOnly;      // Routes to read replica
    UsageCategory = ReportsAndAnalysis;

    elements
    {
        dataitem(SalesHeader; "Sales Header")
        {
            column(No; "No.") {}
            column(CustomerNo; "Sell-to Customer No.") {}
            dataitem(SalesLine; "Sales Line")
            {
                DataItemLink = "Document No." = SalesHeader."No.";
                SqlJoinType = InnerJoin;
                column(Amount; Amount) {}
            }
        }
    }
}
```

**Report with ReadOnly**
```al
report 50200 "Sales Export"
{
    DataAccessIntent = ReadOnly;
    DefaultRenderingLayout = ExcelLayout;
    // ... dataset and rendering sections
}
```

**API Page with ReadOnly**
```al
page 50300 "Sales Order Read API"
{
    PageType = API;
    DataAccessIntent = ReadOnly;
    APIPublisher = 'mycompany';
    APIGroup = 'analytics';
    APIVersion = 'v1.0';
    EntityName = 'salesOrder';
    EntitySetName = 'salesOrders';
    SourceTable = "Sales Header";

    trigger OnOpenPage()
    begin
        // Also set isolation level for read-only API pages
        CurrPage.ReadIsolation := IsolationLevel::ReadCommitted;
    end;
}
```

**Operational Constraint**
Any write attempt (`Insert`, `Modify`, `Delete`) inside a `ReadOnly` object throws a runtime error. Do not use `DataAccessIntent = ReadOnly` on objects that also write.

**Key Points**
- Read replicas have a small replication lag (~seconds) — do not use for real-time transactional data
- `ReadOnly` routing only works when BC environment has read scale-out enabled (cloud SaaS — always; on-prem — depends on SQL setup)
- For regular API pages that both read and write: do NOT set `DataAccessIntent = ReadOnly`
- Combining with `SetLoadFields` on the source table eliminates unnecessary column fetches

**Use Cases**
- Power BI data source queries (large aggregations, nightly export)
- OData feeds consumed by analytics tools
- Data export reports that process thousands of records
- Don't use: transactional API pages used for posting; pages where users interact and write back

**Related Knowledge**
- `AL_QUERY_OBJECT_GUIDE.md` — full query object patterns
- `AL_API_PAGE_BEST_PRACTICES.md` — API page design
- `AL_PERFORMANCE_TABLE_EXTENSION_SQL.md` — combining ReadOnly with SetLoadFields

**References**
- Microsoft Learn: "DataAccessIntent Property" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-dataaccessintent-property
- Microsoft Learn: "Read Scale-Out" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/administration/database-read-scale-out

---

### Article 9 — `AL_PERFORMANCE_TABLE_EXTENSION_SQL.md`

**Category**: Best Practice
**Tags**: AL Language, Business Central, Table Extensions, SQL Joins, Performance, BC23, Companion Table, SetLoadFields

#### Content Outline

**Overview**
Table extensions in BC have a direct SQL cost: each extension historically added a JOIN. BC 2023 wave 2 changed this to a single companion table, but the trade-off still exists. Understanding this cost guides extension field placement decisions.

**Problem Statement**
- What problem: Developers add fields via tableextension without knowing the SQL cost. On high-frequency tables (G/L Entry, Item Ledger Entry), each extension field added to a query forces an additional JOIN.
- When it occurs: Any query or record read on an extended table where extension fields are in the SELECT list.
- Impact: Slower query execution; increased DB load; compounding cost when multiple extensions target the same table.

**Solution**

**How Table Extensions Work in SQL**

Pre-BC 2023 wave 2:
- Each `tableextension` creates its own SQL table
- A base table with 5 extensions = 5 additional JOINs on every query
- Cost scales with extension count

BC 2023 wave 2+ (current):
- ALL extensions on a table collapse into a SINGLE companion table
- At most ONE additional JOIN regardless of how many extensions exist
- Major improvement — but the JOIN is still there if extension fields are accessed

**SetLoadFields Eliminates the Companion Table JOIN**
```al
// Without SetLoadFields — fetches ALL columns including companion table JOIN
var
    GLEntry: Record "G/L Entry";
begin
    if GLEntry.FindSet() then
        repeat
            ProcessAmount(GLEntry.Amount);  // Only needs Amount — base table field
        until GLEntry.Next() = 0;
end;

// With SetLoadFields — if Amount is a base-table field, companion JOIN is skipped entirely
var
    GLEntry: Record "G/L Entry";
begin
    GLEntry.SetLoadFields(GLEntry.Amount, GLEntry."Posting Date");  // Base table fields only
    if GLEntry.FindSet() then
        repeat
            ProcessAmount(GLEntry.Amount);
        until GLEntry.Next() = 0;
end;
```

Rule: If ALL fields in `SetLoadFields` are base table fields (not extension fields), the companion table JOIN is eliminated.

**Anti-Patterns**

Anti-Pattern 1 — Extension field in SetLoadFields forces companion JOIN:
```al
// This forces the companion table JOIN because "My Extension Field" is in a tableextension
GLEntry.SetLoadFields(GLEntry.Amount, GLEntry."My Extension Field");
// Cannot avoid the JOIN — the extension field requires it
```

Anti-Pattern 2 — Adding extension fields to G/L Entry / Item Ledger for convenience:
Every query that touches these fields will always pay the companion JOIN cost. Evaluate whether the data truly belongs on these high-frequency tables.

**Design Alternative: Related Table**
Instead of adding fields to G/L Entry via tableextension, store extended data in a related table:
```al
// Related table linked by G/L Entry SystemId
table 50100 "GL Entry Extension"
{
    fields
    {
        field(1; "GL Entry SystemId"; Guid) { }      // FK to G/L Entry
        field(10; "My Field"; Text[100]) { }
    }
    keys
    {
        key(PK; "GL Entry SystemId") { Clustered = true; }
    }
}

// Surface it with a FlowField on the base table (via tableextension)
tableextension 50100 "GL Entry Ext" extends "G/L Entry"
{
    fields
    {
        field(50100; "My Field"; Text[100])
        {
            FieldClass = FlowField;
            CalcFormula = Lookup("GL Entry Extension"."My Field"
                where("GL Entry SystemId" = field(SystemId)));
        }
    }
}
```
This keeps base table queries join-free unless the FlowField is explicitly CalcFields'd.

**Key Points**
- BC 2023 wave 2+ collapsed all extensions to ONE companion table — check your BC version
- SetLoadFields with only base-table fields = zero extension JOIN cost
- Adding an extension field to SetLoadFields = forces the companion JOIN
- The companion table JOIN cost is modest (~5–10 ms per query) but adds up at 10,000+ queries per session
- `SetBaseLoadFields` loads only the primary key fields — use for existence checks with no field access needed

**Use Cases**
- Use SetLoadFields: any loop over a large table where only a subset of fields is needed
- Design with related table: when extending G/L Entry, Item Ledger, or other high-frequency tables with non-trivial data
- Don't add extension fields: to high-volume tables purely for reporting convenience — use a query instead

**Related Knowledge**
- `AL_PERFORMANCE_READ_SCALEOUT.md` — read replicas for analytics queries
- `AL_PERFORMANCE_PAGE_PATTERNS.md` — SetLoadFields in page triggers
- `AL_QUERY_OBJECT_GUIDE.md` — queries as an alternative to record loops

**References**
- Microsoft Learn: "Performance in AL — SetLoadFields" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/performance/performance-developer
- Microsoft Learn: "Table Extension Architecture" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-table-ext-object
- BC 2023 Wave 2 Release Notes: Companion table consolidation

---

## BATCH 3: Observability & Robustness

### Article 10 — `AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md`

**Category**: Best Practice
**Tags**: AL Language, Business Central, Telemetry, Session.LogMessage, Application Insights, AppInsights, DataClassification, Custom Dimensions, EventId

#### Content Outline

**Overview**
`Session.LogMessage` sends custom telemetry to Application Insights (AppInsights). It has critical silent-failure modes that cause events to be permanently lost with no error raised. This guide covers the complete correct usage and all failure modes.

**Problem Statement**
- What problem: Incorrectly configured `Session.LogMessage` calls silently drop telemetry — the event never reaches AppInsights, no error is raised, and there is no indication anything went wrong.
- When it occurs: Wrong `DataClassification` value; missing `applicationInsightsConnectionString` in app.json; using deprecated instrumentation key.
- Impact: Gaps in observability; inability to diagnose production issues; false confidence that telemetry is working.

**Solution**

**Method Signature**
```al
Session.LogMessage(
    EventId: Text,                        // Unique per call site
    Message: Text,                        // "Object ActionInPastTense"
    Verbosity: Verbosity,                 // Normal, Warning, Error, Verbose, Critical
    DataClassification: DataClassification,
    TelemetryScope: TelemetryScope,       // ExtensionPublisher or All
    CustomDimensions: Dictionary of [Text, Text]
)
```

**CRITICAL Silent Failure Rules**

Rule 1 — `DataClassification MUST be SystemMetadata`:
```al
// BAD — event is silently dropped. No error raised.
Session.LogMessage('MyApp-0042', 'Order Posted', Verbosity::Normal,
    DataClassification::CustomerContent,  // WRONG — dropped silently
    TelemetryScope::ExtensionPublisher, Dims);

// GOOD
Session.LogMessage('MyApp-0042', 'Order Posted', Verbosity::Normal,
    DataClassification::SystemMetadata,   // ONLY valid value for telemetry
    TelemetryScope::ExtensionPublisher, Dims);
```

Rule 2 — Use `applicationInsightsConnectionString` in app.json (NOT instrumentation key):
```json
{
    "applicationInsightsConnectionString": "InstrumentationKey=xxx;IngestionEndpoint=https://..."
}
```
Key-based ingestion ended March 2025. Using the old `applicationInsightsKey` field causes silent failures.

Rule 3 — Unique EventId per call site:
```al
// BAD — same EventId in two places; cannot distinguish in KQL
Session.LogMessage('MyApp-0001', 'Customer Created', ...);
Session.LogMessage('MyApp-0001', 'Invoice Posted', ...);   // Same ID!

// GOOD — unique sequential ID per call site
Session.LogMessage('MyApp-0001', 'Customer Created', ...);
Session.LogMessage('MyApp-0002', 'Invoice Posted', ...);
```

**Custom Dimensions Rules**
```al
var
    Dims: Dictionary of [Text, Text];
begin
    // Use PascalCase keys, no spaces
    Dims.Add('CustomerId', Format(Rec."No."));       // Good: appears as alCustomerId in KQL
    Dims.Add('Document Type', Format(Rec."Type"));   // Bad: requires bracket syntax in KQL
    Dims.Add('DocumentType', Format(Rec."Type"));    // Good: clean KQL access
```

Custom dimension keys are automatically prefixed with `al` in AppInsights:
- Key `CustomerId` → appears in KQL as `customDimensions.alCustomerId`
- Key `Document Type` → appears as `customDimensions["alDocument Type"]` (bracket syntax required — avoid)

**TelemetryScope Values**
- `TelemetryScope::ExtensionPublisher` — sends ONLY to the app's own AppInsights connection string
- `TelemetryScope::All` — also sends to the BC environment's AppInsights (partner/customer visibility)

**Complete Correct Example**
```al
procedure LogSalesOrderPosted(var SalesHeader: Record "Sales Header")
var
    Dims: Dictionary of [Text, Text];
begin
    Dims.Add('SalesOrderNo', SalesHeader."No.");
    Dims.Add('CustomerId', SalesHeader."Sell-to Customer No.");
    Dims.Add('PostingDate', Format(SalesHeader."Posting Date", 0, '<Year4>-<Month,2>-<Day,2>'));
    Dims.Add('Amount', Format(SalesHeader.Amount, 0, '<Precision,2:2><Standard Format,0>'));

    Session.LogMessage(
        'MyApp-0010',
        'Sales Order Posted',
        Verbosity::Normal,
        DataClassification::SystemMetadata,
        TelemetryScope::ExtensionPublisher,
        Dims);
end;
```

**Feature Telemetry Module (Preferred for Feature Tracking)**
The BCApps System Application provides a `Feature Telemetry` module for standardized feature usage tracking. Prefer it over raw `Session.LogMessage` for feature adoption metrics:
```al
// From Microsoft's System Application (FeatureTelemetry codeunit)
FeatureTelemetry.LogUsage('MyApp-Feature01', 'My Feature Name', 'Feature Used');
```

**Key Points**
- DataClassification::SystemMetadata is the ONLY value that reaches AppInsights — all other values are filtered
- One unique EventId per LogMessage call site — non-negotiable for diagnosability
- Prefix EventIds with your app identifier to avoid collision with BC built-in telemetry
- Message format: "Object ActionPastTense" (e.g., "Customer Created", "Invoice Posted")
- Custom dimension keys: PascalCase, no spaces, no special characters

**Use Cases**
- Log: all integration call results (success, failure, retry)
- Log: all posting operations (what was posted, by whom, in what context)
- Log: all exceptional code paths (even if they have recovery logic)
- Don't log: personally identifiable information (customer names, email addresses) — use IDs only

**Related Knowledge**
- `AL_ROBUST_CODING_PRINCIPLES.md` — principle 6: assume the improbable, log everything
- `AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md` — surfacing errors to users (complementary to logging)

**References**
- Microsoft Learn: "Session.LogMessage" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/session/session-logmessage-method
- Microsoft Learn: "Application Insights Telemetry" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-application-insights-for-extensions
- BCApps Feature Telemetry: github.com/microsoft/BCApps

---

### Article 11 — `AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md`

**Category**: Pattern
**Tags**: AL Language, Business Central, ErrorInfo, Fix-it, Show-it, Actionable Errors, BC23, Error UX, Recommended Actions

#### Content Outline

**Overview**
Actionable errors (available from BC 2023 wave 2) allow error dialogs to include recommended action buttons. A "Fix-it" action applies a known correction automatically; a "Show-it" action navigates to the related record. This transforms cryptic errors into guided recovery flows.

**Problem Statement**
- What problem: Standard BC error dialogs only show a message. Users must manually figure out what to change and where to change it. This creates support tickets and user frustration for preventable issues.
- When it occurs: Any validation error where the system knows the correct fix OR where the error relates to a record on a different page.
- Impact: Users call support; errors are not self-service; recovery path is unclear.

**Solution — Two Action Types**

**Fix-it Action**: System knows the correct value. Button auto-applies the fix.
- Button label convention: "Set [Field] to [Value]"
- Use when: solution is deterministic, one-step, user has permission, error is on current page

**Show-it Action**: Error relates to a record on a different page. Button opens that page.
- Button label convention: "Show [PageName]"
- Tooltip: "Opens page: [PageName]"
- Use when: error references a missing or misconfigured record elsewhere

**ErrorInfo Setup**
```al
procedure RaisePaymentTermsError(var Cust: Record Customer)
var
    EI: ErrorInfo;
begin
    EI.Title := 'Payment terms are missing';
    EI.Message := 'Add payment terms to this customer before posting the invoice.';
    EI.DetailedMessage := 'BC needs payment terms to calculate invoice due dates. ' +
        'Without them, the posting will fail.';
    EI.RecordId(Cust.RecordId);

    // Fix-it action — calls a handler codeunit procedure
    EI.AddAction(
        'Set to NET30',               // Button label
        Codeunit::"Payment Fix CU",   // Handler codeunit
        'SetToNet30');                // Procedure name in handler

    // Show-it (navigation) action
    EI.AddNavigationAction('Show Customer Card');
    EI.PageNo(Page::"Customer Card");
    EI.RecordId(Cust.RecordId);

    Error(EI);
end;
```

**Fix-it Handler Codeunit**
```al
codeunit 50200 "Payment Fix CU"
{
    procedure SetToNet30(EI: ErrorInfo)
    var
        Cust: Record Customer;
    begin
        // EI.RecordId holds the customer record
        if Cust.Get(EI.RecordId()) then begin
            Cust.Validate("Payment Terms Code", 'NET30');
            Cust.Modify(true);
            Message('Payment terms set to NET30.');
        end;
    end;
}
```

**Guidelines for Choosing Action Type**

| Condition | Action Type |
|-----------|------------|
| System knows the correct value | Fix-it |
| Error is about a record on the current page | Fix-it |
| Fixing requires navigating to another page | Show-it |
| Multiple possible correct values | Show-it (user must choose) |
| User may not have permission to fix | Show-it only (safer) |

**Key Points**
- ErrorInfo was available before BC23 for basic structured errors; `AddAction`/`AddNavigationAction` require BC 2023 wave 2+
- Fix-it handler must be a PUBLIC procedure in the handler codeunit (not local)
- `EI.RecordId` on the error makes the "Show Customer Card" navigation button work correctly
- Fix-it actions are silently ignored in environments where the BC version is older than BC23 — always include a descriptive `Message` as fallback
- Combine with `AL_ERROR_MESSAGE_VOICE_GUIDELINES.md` for correct title/message text

**Use Cases**
- Fix-it: missing required setup (payment terms, posting groups, dimension values)
- Fix-it: field value out of allowed range where the correct value is known
- Show-it: invoice blocked because the customer has "Blocked = All"
- Show-it: item blocked or deprecated — show the item card
- Don't use: when the fix involves complex multi-step decisions the user must make

**Related Knowledge**
- `AL_ERROR_MESSAGE_VOICE_GUIDELINES.md` — correct error message text and tone
- `AL_ERROR_HANDLING_ERRORINFO_BC27_PATTERN.md` — ErrorInfo for error collection
- `AL_ROBUST_CODING_PRINCIPLES.md` — error handling at process boundaries

**References**
- Microsoft Learn: "Actionable Errors" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-actionable-errors
- Microsoft Learn: "ErrorInfo Data Type" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/errorinfo/errorinfo-data-type
- BC 2023 Wave 2 Release Notes: AddAction / AddNavigationAction

---

### Article 12 — `AL_ERROR_MESSAGE_VOICE_GUIDELINES.md`

**Category**: Best Practice
**Tags**: AL Language, Business Central, Error Messages, UX Writing, Voice, Tone, Error Dialog, Labels

#### Content Outline

**Overview**
Microsoft has documented guidelines for error message text in Business Central. These rules govern word choice, tone, sentence structure, and what information to show vs hide. Following them makes errors self-service and reduces support calls.

**Problem Statement**
- What problem: Developer-written error messages often use technical jargon, negative framing, or system-state language that confuses users and does not tell them what to do.
- When it occurs: Any `Error()`, `Message()`, or `ErrorInfo` in AL.
- Impact: Confused users; support tickets; negative UX perception.

**Solution — Microsoft's Documented Rules**

**Words and Phrases to AVOID**

| Avoid | Reason |
|-------|--------|
| "error", "issue", "failed", "failure" | Negative; says what went wrong, not what to do |
| "denied", "invalid", "illegal" | Legalistic; confrontational tone |
| "Oops", "Hmmm", "Oh no", "We're sorry" | Patronizing; doesn't help users fix the problem |
| Developer error codes in user-visible text | Users cannot interpret them; put in "Technical Details" |
| Title ending with punctuation | Against BC UX convention |
| "Cannot" as a standalone opener | Often leads to negative framing |

**Rules for Good Error Messages**

Rule 1 — Describe the PROBLEM, not the system state:
```al
// BAD — describes system state
Error('Post failed.');
Error('Customer validation failed.');

// GOOD — describes the problem
Error('The invoice can''t be posted because payment terms are missing.');
Error('The customer doesn''t have a payment terms code.');
```

Rule 2 — Positive framing (say what the user CAN do):
```al
// BAD — only says what's not possible
Error('Cannot post without a payment terms code.');

// GOOD — tells what to do
Error('Add a payment terms code to the customer before posting.');
```

Rule 3 — Use contractions (more human):
```al
// BAD — formal and stiff
Error('You are not allowed to delete posted entries.');

// GOOD — sounds human
Error('Only admins can delete posted entries.');
```

Rule 4 — Sentence case for titles (capitalize only the first word):
```al
// BAD
EI.Title := 'Payment Terms Missing';     // Title case
EI.Title := 'Payment Terms Are Missing!'; // Punctuation at end

// GOOD
EI.Title := 'Payment terms are missing';  // Sentence case, no punctuation
```

Rule 5 — Be concise in the title; expand in the message body:
```al
EI.Title := 'Payment terms are missing';      // One sentence, identifies the problem
EI.Message := 'Add payment terms to this customer before posting. ' +
    'Payment terms tell BC how long the customer has to pay.'; // Explains context
EI.DetailedMessage := 'Required field: Customer."Payment Terms Code"';  // Technical detail hidden until user expands
```

**Good vs Bad Examples Table**

| Bad | Good |
|-----|------|
| "Error: Invalid Customer No." | "The customer doesn't exist" |
| "Post Failed!" | "The invoice can't be posted" |
| "You are not allowed to delete this." | "Only admins can delete posted entries" |
| "GL Account 4010 not found." | "G/L account 4010 is missing from the chart of accounts" |
| "Oops! Something went wrong." | "The connection to the payment provider timed out" |
| "Error 0x80040010" | (hide in DetailedMessage; show human description in Message) |

**Using Labels for Localizable Error Messages**
```al
var
    PaymentTermsMissingErr: Label 'Payment terms are missing', Comment = 'Error title';
    PaymentTermsMissingDetailErr: Label 'Add a payment terms code to the %1 customer before posting.',
        Comment = '%1 = Customer No.';
begin
    Error(PaymentTermsMissingDetailErr, Rec."No.");
end;
```

**Key Points**
- All user-facing error strings must be `Label` variables for localization (not string literals)
- `Comment` on Label must describe `%1`, `%2` placeholders for translators
- `DetailedMessage` on ErrorInfo is shown only when the user expands "Technical Details" — safe for technical IDs
- Test your error message by reading it as a non-technical user: does it tell you what happened AND what to do?

**Use Cases**
- Apply when: writing any Error(), Message(), or ErrorInfo in AL
- Apply when: reviewing existing error messages for tone and clarity
- Don't apply: to internal log messages (Session.LogMessage) — those are for developers

**Related Knowledge**
- `AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md` — fix-it and show-it action buttons
- `AL_ERROR_HANDLING_ERRORINFO_BC27_PATTERN.md` — ErrorInfo structure

**References**
- Microsoft Learn: "Error Message Best Practices" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-error-handling-guidelines
- Microsoft Learn: "Labels and Localization" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-labels

---

### Article 13 — `AL_ROBUST_CODING_PRINCIPLES.md`

**Category**: Best Practice
**Tags**: AL Language, Business Central, Robust Code, Error Handling, Defensive Coding, Resilience, HttpClient, ReturnValue, Scope Operator

#### Content Outline

**Overview**
Microsoft defines six principles for robust AL code. These principles prevent silent failures, unhandled exceptions, and brittle integrations that work in dev but fail under production load or unexpected conditions.

**Problem Statement**
- What problem: AL code that works in development fails in production due to unhandled return values, external service unavailability, unexpected permissions, or object renaming.
- When it occurs: Any code that calls external APIs, posts documents, relies on object IDs as integers, or assumes stable environments.
- Impact: Silent data loss; runtime errors exposed to users; difficult-to-diagnose failures in production.

**Solution — Six Robust Coding Principles**

**Principle 1: Don't Trust Code You Didn't Write**
```al
// Check all return values from system calls
var
    Client: HttpClient;
    Response: HttpResponseMessage;
begin
    if not Client.Send(Request, Response) then begin
        Session.LogMessage('MyApp-ERR01', 'HTTP send failed', Verbosity::Error,
            DataClassification::SystemMetadata, TelemetryScope::ExtensionPublisher, Dims);
        Error('The connection to the payment provider failed. Try again later.');
    end;

    case Response.HttpStatusCode() of
        200: ProcessSuccess(Response);
        429: HandleRateLimit(Response);     // Too Many Requests — retry with backoff
        503, 504: HandleServiceUnavailable(); // Service down — graceful degradation
        else
            Error('Unexpected response from payment provider: %1', Response.HttpStatusCode());
    end;
end;
```

Use the scope operator (never integer literals for object IDs):
```al
// BAD — integer literal gives runtime error if codeunit is renamed/removed
Codeunit.Run(50100);

// GOOD — scope operator gives compile-time error if object doesn't exist
Codeunit.Run(Codeunit::"My Business Logic");
```

**Principle 2: Don't Trust Consumers of Your Code**
```al
// Validate all input at procedure entry
procedure PostOrder(var SalesHeader: Record "Sales Header"): Boolean
begin
    // Validate inputs before doing any work
    if SalesHeader."No." = '' then begin
        Session.LogMessage('MyApp-ERR02', 'PostOrder called with empty No.', Verbosity::Warning,
            DataClassification::SystemMetadata, TelemetryScope::ExtensionPublisher, Dims);
        exit(false);
    end;

    // Return boolean for operations that can fail — don't Error() from library codeunits
    if not TryPost(SalesHeader) then
        exit(false);

    exit(true);
end;

// TryFunction wraps risky operations
[TryFunction]
local procedure TryPost(var SalesHeader: Record "Sales Header")
begin
    // ... actual posting logic
end;
```

**Principle 3: Don't Trust the Environment**
```al
// Assume other extensions exist and may interfere
// Assume permissions may be restricted — use PERMISSION CHECK
if not SalesHeader.WritePermission() then begin
    Error('You don''t have permission to post sales orders.');
end;

// Assume company context may vary in multi-company scenarios
MyRec.ChangeCompany(CompanyName);
```

**Principle 4: Offer Graceful Degradation**
```al
// If external service is down, degrade gracefully — don't block core BC
procedure GetExchangeRate(CurrencyCode: Code[10]): Decimal
var
    Client: HttpClient;
    Response: HttpResponseMessage;
begin
    if not TrySendRequest(Client, Response) then begin
        Session.LogMessage('MyApp-0030', 'Exchange rate API unavailable — using cached rate',
            Verbosity::Warning, DataClassification::SystemMetadata,
            TelemetryScope::ExtensionPublisher, Dims);
        exit(GetCachedRate(CurrencyCode));   // Fallback to last known rate
    end;
    exit(ParseRate(Response));
end;
```

**Principle 5: Hide Internal Data Structures**
```al
// Expose setup via procedures, not direct field access
// BAD — consumers access setup fields directly
MySetup.Get();
ApiKey := MySetup."API Key";

// GOOD — expose via a procedure that handles Get() and validation
procedure GetApiKey(): Text
var
    MySetup: Record "My Setup";
begin
    if not MySetup.Get() then
        Error('My Setup is not configured. Open the My Setup page to configure it.');
    exit(MySetup."API Key");
end;
```

**Principle 6: Assume the Improbable**
```al
// At enterprise scale, 1-in-10,000 code paths happen daily
// Log ALL exceptional conditions — even those with recovery logic

procedure ProcessPayment(Amount: Decimal)
begin
    if Amount < 0 then begin
        // Unexpected — should never happen after upstream validation
        Session.LogMessage('MyApp-WARN01',
            'Negative payment amount received — clamping to zero',
            Verbosity::Warning,
            DataClassification::SystemMetadata,
            TelemetryScope::ExtensionPublisher, Dims);
        Amount := 0;   // Recovery
    end;
    // ... continue processing
end;
```

**Key Points**
- The scope operator (`Codeunit::`, `Page::`, `Report::`) gives compile-time safety; integer literals do not
- Return `Boolean` from library procedures that can fail; reserve `Error()` for procedures where failure must stop the caller
- All HTTP calls must handle 429 (rate limit), 503 (service unavailable), 504 (gateway timeout) explicitly
- Retry with exponential backoff for 429/503/504 — never retry synchronously without a delay
- Log before degrading — the log is the only way to discover frequency of rare failures

**Use Cases**
- Apply principle 1: any codeunit that calls external APIs, system functions, or posts documents
- Apply principle 2: any public/internal procedure that can receive bad inputs
- Apply principle 6: any code path that is theoretically impossible but would cause data corruption if it occurred
- These principles apply to ALL AL code, not just integrations

**Related Knowledge**
- `AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md` — Session.LogMessage for principle 6
- `AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md` — user-facing error recovery
- `AL_API_PAGE_BEST_PRACTICES.md` — HTTP retry patterns in AL

**References**
- Microsoft Learn: "Robust Coding in AL" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-robust-coding-practices
- Microsoft Learn: "HttpClient in AL" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-http-client

---

### Article 14 — `AL_LOCKING_PATTERNS.md`

**Category**: Pattern
**Tags**: AL Language, Business Central, LockTable, Database Locking, Deadlock, NumberSequence, Tri-state Locking, ReadIsolation, Transaction, Concurrency

#### Content Outline

**Overview**
Database locking in BC AL has non-obvious behavior that causes deadlocks, long lock waits, and concurrency issues under multi-user load. Three mechanisms — LockTable placement, Tri-state Locking, and NumberSequence — address the most common locking problems.

**Problem Statement**
- What problem: Calling `LockTable()` at the wrong point in a procedure locks the table for the entire computation duration. Parallel sessions inserting records on the same parent cause mutual blocking. Sequential number generation via custom counter tables creates lock bottlenecks.
- When it occurs: High-volume posting flows; concurrent document entry; bulk insert operations.
- Impact: Deadlocks; long waiting times; poor multi-user scalability.

**Solution**

**LockTable: Call as LATE as Possible**
```al
// BAD — locks the table for the entire 2-second computation
procedure UpdateInventory(ItemNo: Code[20])
var
    Item: Record Item;
begin
    Item.LockTable();                    // Lock acquired here
    ComputeNewStock(ItemNo);             // 2-second computation — table locked the whole time
    Item.Get(ItemNo);
    Item."Inventory" := NewStockLevel;
    Item.Modify(true);
end;                                     // Lock released at transaction commit

// GOOD — lock acquired immediately before the write
procedure UpdateInventory(ItemNo: Code[20])
var
    Item: Record Item;
    NewStock: Decimal;
begin
    NewStock := ComputeNewStock(ItemNo); // All computation done first, no lock held
    Item.LockTable();                    // Lock acquired here — minimize lock duration
    Item.Get(ItemNo);                    // Re-read after lock (value may have changed)
    Item."Inventory" := NewStock;
    Item.Modify(true);
end;
```

Rule: Do all reads and computation BEFORE calling `LockTable`. Re-read the record AFTER `LockTable` to get the current value.

**Tri-state Locking (Feature Flag)**
- Prevents reads-after-writes from unnecessarily escalating to write locks
- Enable via: `Feature Management` page in BC → enable "Database table locking notifications"
- Impact: reduces lock escalation on tables that are both read and written in the same transaction
- Does not require code changes — platform-level optimization

**NumberSequence for Non-Blocking Numbers**
```al
procedure GetNextOrderNo(): BigInteger
var
    SeqNo: BigInteger;
begin
    // Create sequence if it doesn't exist (idempotent)
    if not NumberSequence.Exists('MyApp_OrderSeq') then
        NumberSequence.Insert('MyApp_OrderSeq', 1, 1, false);  // start=1, step=1, cyclic=false

    SeqNo := NumberSequence.Next('MyApp_OrderSeq', 1);
    exit(SeqNo);
end;
```

Comparison with No. Series:

| Characteristic | No. Series | NumberSequence |
|---------------|-----------|---------------|
| Gap-free | YES | NO (allows gaps) |
| Locking | Row lock on No. Series counter | Non-blocking |
| Audit/regulatory suitability | YES | Limited |
| High-volume performance | Limited by lock | Excellent |

**ReadIsolation for Read-Only Reporting (BC27+)**
```al
// Per-record isolation level — avoid locking from reporting codeunits
procedure GetAllEntries()
var
    GLEntry: Record "G/L Entry";
begin
    GLEntry.ReadIsolation := IsolationLevel::ReadUncommitted;  // Dirty read — max concurrency
    // Alternative: IsolationLevel::ReadCommitted (default), RepeatableRead, Serializable
    if GLEntry.FindSet() then
        repeat
            // Read-only processing
        until GLEntry.Next() = 0;
end;
```

ReadIsolation levels:
- `ReadUncommitted` — dirty reads; may see uncommitted changes; maximum concurrency
- `ReadCommitted` — default; sees only committed data; some blocking possible
- `RepeatableRead` — prevents phantom reads; more blocking
- `Serializable` — full isolation; maximum blocking

**Common Deadlock Trap: Parallel Child Inserts**
```al
// Two sessions simultaneously inserting Sales Lines for the SAME Sales Header
// Session A inserts Line 1 → locks Sales Header row (parent update for totals)
// Session B inserts Line 2 → also needs Sales Header lock
// Result: deadlock

// Solution: serialize via a lock codeunit or use OData $batch with sequenced requests
```

**Key Points**
- `LockTable()` applies SQL `WITH (UPDLOCK)` to ALL subsequent reads on the table for the entire transaction
- Always re-read the record AFTER calling LockTable — values may have changed between computation and lock
- NumberSequence allows gaps — never use it for regulatory gap-free requirements
- ReadIsolation is a per-query hint — it does not affect other sessions' write behavior

**Use Cases**
- LockTable late: posting codeunits that compute values before writing
- NumberSequence: high-volume batch insert where No. Series locking is a bottleneck
- ReadIsolation::ReadUncommitted: reporting codeunits that must not block posting sessions
- Don't use ReadUncommitted: for data that will be used in calculations that affect the transaction outcome

**Related Knowledge**
- `AL_MODERN_DATA_TYPES_GUIDE.md` — NumberSequence vs No. Series data type guide
- `AL_READISOLATION_PATTERN.md` — full ReadIsolation migration patterns
- `AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md` — concurrent session impact

**References**
- Microsoft Learn: "Database Locking in Business Central" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-locking-in-al
- Microsoft Learn: "NumberSequence Data Type" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/numbersequence/numbersequence-data-type
- Microsoft Learn: "ReadIsolation Property" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-readisolation-property

---

## BATCH 4: Integration & API

### Article 15 — `AL_API_PAGE_BEST_PRACTICES.md`

**Category**: Best Practice
**Tags**: AL Language, Business Central, API Page, OData, REST, EntityName, APIVersion, DelayedInsert, Web Services, Integration

#### Content Outline

**Overview**
API pages are the correct mechanism for exposing BC data over OData v4/REST. They provide better performance than SOAP or UI pages used as web services, and they support versioning, SystemId-based keys, and read scale-out. This guide covers required properties, design rules, and common anti-patterns.

**Problem Statement**
- What problem: Developers expose standard UI pages as SOAP/OData web services, or create API pages with wrong properties, causing poor performance, brittle integrations, and cascading failures under load.
- When it occurs: Any external system integration with BC.
- Impact: 10x slower than proper API pages (SOAP); unnecessary trigger firing; paging failures; missing delta-load capability.

**Solution**

**Required Properties — Minimal Correct API Page**
```al
page 50100 "Sales Order API"
{
    PageType = API;
    APIPublisher = 'mycompany';        // camelCase, alphanumeric only (no spaces, no hyphens)
    APIGroup = 'sales';                // camelCase, alphanumeric only
    APIVersion = 'v1.0';              // Can be multi-version: 'v1.0', 'v2.0'
    EntityName = 'salesOrder';         // singular, camelCase
    EntitySetName = 'salesOrders';     // plural, camelCase (EntityName + 's')
    SourceTable = "Sales Header";
    DelayedInsert = true;              // Allows subpage inserts before parent commit
    InsertAllowed = true;
    ModifyAllowed = true;
    DeleteAllowed = false;             // Explicit — never allow unintentional deletions
    ODataKeyFields = SystemId;         // Always use SystemId as OData key

    fields
    {
        field(1; id; Guid)
        {
            Caption = 'Id';
            Editable = false;
            FieldClass = FlowField;
            CalcFormula = Lookup("Sales Header".SystemId where("No." = field("No.")));
        }
        field(2; "No."; Code[20]) { Caption = 'No'; }
        field(3; "Sell-to Customer No."; Code[20]) { Caption = 'customerId'; }
        // Expose system fields for delta load patterns:
        field(100; SystemCreatedAt; DateTime) { Caption = 'createdAt'; }
        field(101; SystemModifiedAt; DateTime) { Caption = 'lastModifiedAt'; }
    }
}
```

**Naming Rules**
- `APIPublisher`, `APIGroup`, `EntityName`, `EntitySetName`: camelCase, alphanumeric only
- No spaces, hyphens, or underscores in any API naming property
- `EntityName` is singular; `EntitySetName` is plural
- Endpoint URL format: `https://api.businesscentral.dynamics.com/v2.0/{tenant}/{env}/api/{publisher}/{group}/{version}/{entitySetName}`

**Read-Only API Page**
```al
page 50101 "Item Analytics API"
{
    PageType = API;
    DataAccessIntent = ReadOnly;          // Routes to read replica
    APIPublisher = 'mycompany';
    APIGroup = 'analytics';
    APIVersion = 'v1.0';
    EntityName = 'itemAnalytic';
    EntitySetName = 'itemAnalytics';
    SourceTable = Item;
    InsertAllowed = false;
    ModifyAllowed = false;
    DeleteAllowed = false;

    trigger OnOpenPage()
    begin
        CurrPage.ReadIsolation := IsolationLevel::ReadCommitted;
    end;
}
```

**API Pages Cannot Be Extended**
API pages cannot be modified by `pageextension`. To add fields for v2:
```al
// Create a new version, not an extension
APIVersion = 'v1.0', 'v2.0';   // Multi-version: same page serves both

// OR create a new API page for the breaking change:
// page 50102 "Sales Order API v2" { APIVersion = 'v2.0'; ... }
```

**HttpClient Pattern for Calling External APIs from AL**
```al
procedure CallExternalApi(Url: Text): Text
var
    Client: HttpClient;
    Request: HttpRequestMessage;
    Response: HttpResponseMessage;
    Headers: HttpHeaders;
    Content: HttpContent;
begin
    Request.Method := 'GET';
    Request.SetRequestUri(Url);
    Request.GetHeaders(Headers);
    Headers.Add('Authorization', 'Bearer ' + GetAccessToken());
    Headers.Add('Accept', 'application/json');

    if not Client.Send(Request, Response) then
        Error('The HTTP request failed. Check your internet connection and try again.');

    case Response.HttpStatusCode() of
        200:
            begin
                Response.Content().ReadAs(Content);
                exit(Content.AsText());
            end;
        401: Error('Authorization failed. Check the API credentials.');
        429:
            begin
                Sleep(RetryDelayMs);
                exit(CallExternalApi(Url));  // Simple retry — use exponential backoff in production
            end;
        503, 504:
            begin
                Session.LogMessage('MyApp-0050', 'External API unavailable',
                    Verbosity::Warning, DataClassification::SystemMetadata,
                    TelemetryScope::ExtensionPublisher, Dims);
                Error('The external service is temporarily unavailable. Try again in a few minutes.');
            end;
        else
            Error('Unexpected response from external API: %1', Response.HttpStatusCode());
    end;
end;
```

**Anti-Patterns to Document**

| Anti-Pattern | Problem | Fix |
|-------------|---------|-----|
| Expose UI pages as OData | All triggers, fact boxes, SIFT calculations fire unnecessarily | Create a dedicated API page |
| Use SOAP web services | Up to 10x slower than OData v4 | Migrate to API page + OData |
| Temp table as SourceTable for >100 records | No server-side caching; slow paging | Use a real table |
| Integer object ID in scope operator | Silent runtime failure if renamed | Use `Page::"My Page"` scope operator |
| Missing 429/503 handling on HttpClient | Cascading failures under load | Handle all non-200 status codes |

**Key Points**
- Always use `SystemId` as `ODataKeyFields` — stable across renaming and renumbering
- Expose `SystemCreatedAt` and `SystemModifiedAt` for delta load patterns
- `DelayedInsert = true` is required when the page has subpages (child lines)
- A single API page can serve multiple API versions with `APIVersion = 'v1.0', 'v2.0'`
- API pages support `$filter`, `$top`, `$skip`, `$expand` (subpages) automatically

**Use Cases**
- Use API page: any external system that needs to read or write BC data
- Use `DataAccessIntent = ReadOnly`: Power BI data sources, analytics feeds, export-only endpoints
- Don't use UI pages as web services: performance, unnecessary trigger overhead

**Related Knowledge**
- `AL_PERFORMANCE_READ_SCALEOUT.md` — DataAccessIntent = ReadOnly
- `AL_QUERY_OBJECT_GUIDE.md` — query objects as OData alternative for analytics
- `AL_ROBUST_CODING_PRINCIPLES.md` — HttpClient error handling patterns

**References**
- Microsoft Learn: "API Page Type" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-api-pagetype
- Microsoft Learn: "HttpClient in AL" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-http-client
- Microsoft Learn: "OData Web Services" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/webservices/odata-web-services

---

### Article 16 — `AL_EVENT_SYSTEM_GUIDE.md`

**Category**: Other (Guide)
**Tags**: AL Language, Business Central, Events, IntegrationEvent, BusinessEvent, EventSubscriber, Publisher, Subscriber, SkipOnMissingLicense

#### Content Outline

**Overview**
Complete reference for the AL event system. Events are the primary extensibility mechanism in BC — they allow extensions to react to business logic without modifying the original code. This guide covers all event types, declaration syntax, subscription syntax, and key behavioral rules.

**Problem Statement**
- What problem: Developers are unsure which event type to use, how to declare publishers vs raise them, and how to handle edge cases like missing permissions or missing licenses in subscribers.
- When it occurs: Any time an extension needs to react to or hook into BC business logic.
- Impact: Wrong event type used; subscribers fire unnecessarily; missing SkipOnMissingLicense causes runtime errors in restricted environments.

**Solution**

**Event Types Reference Table**

| Type | Attribute | Who Raises | Use Case |
|------|-----------|-----------|---------|
| Integration | `[IntegrationEvent(false, false)]` | Developer | Extensibility hooks in your own business logic |
| Business | `[BusinessEvent(false)]` | Developer | Business process milestone notifications |
| Internal | `[InternalEvent]` | Developer | Internal hooks within a single app only |
| Table trigger | Platform | Platform | OnBeforeInsert, OnAfterModify, etc. |
| Page trigger | Platform | Platform | OnBeforeValidate, OnAction, etc. |
| Global session | Platform | Platform | OnBeforeCompanyOpen, OnAfterCompanyOpen |
| External Business | `[ExternalBusinessEvent]` (preview) | Developer | Webhook notifications to external systems |

**Declaring and Raising an IntegrationEvent**
```al
codeunit 50100 "Sales Order Processor"
{
    // Step 1: Declare the event — method body is always empty
    [IntegrationEvent(false, false)]
    local procedure OnBeforePostSalesOrder(var SalesHeader: Record "Sales Header"; var IsHandled: Boolean)
    begin
        // DO NOT put code here — always empty
    end;

    // Step 2: Raise the event from business logic
    procedure PostOrder(var SalesHeader: Record "Sales Header")
    var
        IsHandled: Boolean;
    begin
        IsHandled := false;
        OnBeforePostSalesOrder(SalesHeader, IsHandled);  // Raise the event
        if IsHandled then
            exit;                                         // Subscriber handled it — skip default logic

        // ... default posting logic
    end;
}
```

`IntegrationEvent(false, false)` parameters: first = GlobalVarAccess (deprecated, always false), second = IncludeSender (false unless subscribers need the codeunit instance).

**BusinessEvent**
```al
[BusinessEvent(false)]   // false = IncludeSender
local procedure OnSalesOrderPosted(var SalesHeader: Record "Sales Header")
begin
    // Empty body
end;
```
BusinessEvent is semantically similar to IntegrationEvent but signals a business milestone (not just a hook). In practice, use IntegrationEvent for hooks in your own code; BusinessEvent for publishable milestones.

**Subscribing to an Event**
```al
codeunit 50200 "My Event Subscriber"
{
    // Single-instance codeunit preferred for subscribers — slight efficiency gain
    SingleInstance = true;

    [EventSubscriber(
        ObjectType::Codeunit,                    // Publisher object type
        Codeunit::"Sales-Post",                  // Publisher object — scope operator
        'OnAfterPostSalesOrder',                 // Event name (string)
        '',                                      // Element name (empty for codeunit events)
        true,                                    // SkipOnMissingLicense
        true)]                                   // SkipOnMissingPermission
    local procedure SalesPost_OnAfterPostSalesOrder(
        var SalesHeader: Record "Sales Header";
        var SalesInvoiceHeader: Record "Sales Invoice Header")
    begin
        // Subscriber logic
        SyncToExternalSystem(SalesInvoiceHeader);
    end;
}
```

**SkipOnMissingLicense and SkipOnMissingPermission**
Always set both to `true` in published apps:
- `SkipOnMissingLicense = true` — if the extension's license is not active in a tenant, the subscriber is skipped (not a runtime error)
- `SkipOnMissingPermission = true` — if the subscriber's codeunit cannot be executed due to permissions, skip it

Setting either to `false` in a multi-tenant SaaS scenario causes runtime errors when tenants have restricted licenses.

**EventSubscriberInstance**
```al
codeunit 50200 "My Subscriber"
{
    EventSubscriberInstance = StaticAutomatic;  // Default — auto-bound, slight overhead per call
    // Alternative: Manual — explicitly bind/unbind via BindSubscription/UnbindSubscription
}
```
`StaticAutomatic` subscribers are automatically active. `Manual` subscribers must be bound with `BindSubscription(MyCU)` and unbound with `UnbindSubscription(MyCU)` — useful for test codeunits that need to isolate subscriber behavior.

**Execution Order**
Subscribers are called in NO guaranteed order between extensions. Never rely on execution sequence — multiple extensions may subscribe to the same event.

**VS Code Shortcuts**
- `Shift+Alt+E`: Browse available events in the project
- Snippet `teventsub`: Scaffold a complete event subscriber

**Key Points**
- Publisher method body is ALWAYS empty — no code inside the declaration
- The event is raised by calling the publisher method like any procedure
- `IsHandled` pattern: publisher sets `IsHandled := false`, subscriber sets `IsHandled := true` to skip default logic — always check `if IsHandled then exit;` after raising
- Subscribers have NO guaranteed call order — design accordingly
- Table trigger events (OnBeforeModify etc.) cause row-by-row execution — see `AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md`

**Use Cases**
- IntegrationEvent: Add extensibility hooks to your own business logic for other extensions to subscribe to
- BusinessEvent: Signal a business process milestone (order posted, payment applied)
- Table trigger events: audit logging, integration sync per record change — but watch performance impact
- Manual binding: test codeunits that need to isolate or mock subscriber behavior

**Related Knowledge**
- `AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md` — table event performance cost
- `AL_DIRECT_CALLS_VS_EVENTSUBSCRIBERS_PATTERN.md` — when to use events vs direct calls within one app
- `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md` — alternative extensibility via interface + enum

**References**
- Microsoft Learn: "Events in AL" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-events-in-al
- Microsoft Learn: "Event Types" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-event-types
- Microsoft Learn: "SkipOnMissingLicense" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-skiponmissinglicense-property

---

### Article 17 — `AL_QUERY_OBJECT_GUIDE.md`

**Category**: Other (Guide)
**Tags**: AL Language, Business Central, Query, OData, DataItemLink, SqlJoinType, DataAccessIntent, NCCI, SIFT, Performance, FlowField

#### Content Outline

**Overview**
Query objects provide direct SQL-level joins across multiple tables, aggregate data, and can be exposed as OData endpoints or used for analytics. They are more performant than multi-table record loops for reporting scenarios and support read scale-out.

**Problem Statement**
- What problem: Report datasets and list pages with nested record loops perform poorly on large data sets. FlowFields on virtual tables (like Customer Balance) are expensive. Developers use record iteration when a query join would be faster.
- When it occurs: Any multi-table data aggregation, reporting, or analytics scenario.
- Impact: Slow report generation; high DB load; timeouts on large data sets.

**Solution**

**Two Query Types**
- `Normal` — displayable in BC UI, searchable via Tell Me (with `UsageCategory`)
- `API` — OData v4 endpoint, same naming convention as API pages

**Complete Query Structure**
```al
query 50100 "Sales Line Detail"
{
    QueryType = Normal;
    DataAccessIntent = ReadOnly;            // Routes to read replica
    UsageCategory = ReportsAndAnalysis;     // v23+ — makes it searchable in Tell Me
    Caption = 'Sales Line Detail';

    elements
    {
        dataitem(SalesHeader; "Sales Header")
        {
            // Filter on the outer dataitem
            DataItemTableFilter = Status = const(Open);

            column(DocumentNo; "No.") { Caption = 'Document No.'; }
            column(CustomerNo; "Sell-to Customer No.") { }
            column(OrderDate; "Order Date") { }

            dataitem(SalesLine; "Sales Line")
            {
                // Multi-field link to parent
                DataItemLink =
                    "Document Type" = SalesHeader."Document Type",
                    "Document No." = SalesHeader."No.";
                SqlJoinType = InnerJoin;        // Only matching rows

                column(ItemNo; "No.") { Caption = 'Item No.'; }
                column(Description; Description) { }
                column(Quantity; Quantity) { }
                column(UnitPrice; "Unit Price") { }

                // Aggregation — SUM on a column
                column(LineAmount; "Line Amount")
                {
                    Method = Sum;               // Sum|Count|Min|Max|Average
                }
            }
        }
    }
}
```

**SqlJoinType Values**
```al
SqlJoinType = InnerJoin;        // Only rows with matches on both sides (default)
SqlJoinType = LeftOuterJoin;    // All rows from left + matched rows from right (nulls on right if no match)
SqlJoinType = RightOuterJoin;   // Reverse of LeftOuterJoin
SqlJoinType = FullOuterJoin;    // All rows from both sides with nulls where no match
SqlJoinType = CrossJoin;        // Cartesian product — all combinations
```

**API Query (OData Endpoint)**
```al
query 50200 "Customer API"
{
    QueryType = API;
    APIPublisher = 'mycompany';
    APIGroup = 'analytics';
    APIVersion = 'v1.0';
    EntityName = 'customerSummary';
    EntitySetName = 'customerSummaries';
    DataAccessIntent = ReadOnly;

    elements
    {
        dataitem(Customer; Customer)
        {
            column(No; "No.") { }
            column(Name; Name) { }
            column(BalanceLCY; "Balance (LCY)") { }
        }
    }
}
```

**Query vs SetLoadFields Performance Trade-off**

| Scenario | Prefer | Reason |
|----------|--------|--------|
| Complex multi-table joins | Query | SQL JOIN is more efficient than nested AL record loops |
| Single-table lookup, repeated access | SetLoadFields on Record | Server-side primary key cache; cache hits avoid SQL |
| Aggregations (SUM, COUNT) | Query | Native SQL aggregation, no AL iteration |
| Record with business logic (Validate, etc.) | Record API | Cannot use triggers/validation on query results |
| Power BI data source | Query + ReadOnly | Read replica offloads primary DB |

**FlowFields in Queries — Avoid**
```al
// Avoid FlowField columns in queries — each generates a subquery per row
column(Balance; "Balance (LCY)")
{
    // "Balance (LCY)" is a FlowField on Customer
    // This generates: SELECT ..., (SELECT SUM(Amount) FROM Cust. Ledger WHERE ...) FROM Customer
    // One subquery per customer row — very expensive on large tables
}

// Alternative: use a direct DataItemLink to the ledger table instead
dataitem(CustLedger; "Cust. Ledger Entry")
{
    DataItemLink = "Customer No." = Customer."No.";
    SqlJoinType = LeftOuterJoin;
    column(Balance; Amount) { Method = Sum; }
}
```

**NCCI (Non-Clustered Columnstore Index) for Analytics**
```al
// Table property (BC 2021 wave 2+)
table 50100 "My Analytics Table"
{
    ColumnStoreIndex = "Posting Date", "Amount", "Customer No.";
    // No pre-defined SIFT needed — NCCI handles SUM/COUNT aggregations
    // Ideal for G/L Entry analytics, large fact tables
}
```

NCCI vs SIFT:
- SIFT: pre-computed sums stored in index tables; fast reads but slows writes; limited to predefined combinations
- NCCI: columnstore compression; excellent for aggregations on large tables; no write overhead for insert

**Key Points**
- `DataAccessIntent = ReadOnly` on a query routes to read replica — use for all analytics queries
- `UsageCategory = ReportsAndAnalysis` makes a Normal query searchable in Tell Me (BC23+)
- Query results are read-only — cannot be modified via AL
- Each FlowField in a query generates a SQL subquery — use direct joins instead
- `Method = Sum` on a column activates SQL GROUP BY + aggregation

**Use Cases**
- Use query: multi-table join for reports; aggregation dashboards; OData analytics feeds
- Use SetLoadFields: single-table reads within business logic; repeated record access in posting
- Use NCCI: large fact tables where SUM/COUNT performance is critical
- Don't use query: when you need to call AL procedures or trigger OnValidate on results

**Related Knowledge**
- `AL_PERFORMANCE_READ_SCALEOUT.md` — DataAccessIntent = ReadOnly
- `AL_API_PAGE_BEST_PRACTICES.md` — API pages vs API queries for external access
- `AL_PERFORMANCE_TABLE_EXTENSION_SQL.md` — SetLoadFields vs query for base table reads

**References**
- Microsoft Learn: "Query Object" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-query-object
- Microsoft Learn: "SIFT and Query Performance" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-sift-technology
- Microsoft Learn: "Columnstore Index" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-table-object#columnstore-indexes

---

### Article 18 — `AL_ALGUIDELINES_DESIGN_PATTERNS.md`

**Category**: Pattern
**Tags**: AL Language, Business Central, Design Patterns, ALGuidelines, Command Queue, Event Bridge, Facade, Template Method, No. Series, API Fieldset, Generic Method

#### Content Outline

**Overview**
ALGuidelines.dev documents 9 canonical design patterns for AL development. This article is a concise reference for all 9 — purpose, when to use, and a minimal code example for those that benefit from one.

**Problem Statement**
- What problem: AL developers solve recurring architectural problems (queuing, dispatching, number generation, external API wrapping) from scratch each time, with inconsistent results.
- When it occurs: Any extension with complex business logic, external integrations, or multi-component architecture.
- Impact: Duplicated code, inconsistent error handling, hard-to-extend designs.

**Solution — Nine ALGuidelines Patterns**

**Pattern 1: API Register Fieldset**
Purpose: Register and expose fields through APIs using a central mechanism. Prevents ad-hoc field exposure.
```al
// Central fieldset registration — consistent API field management
// Each feature registers its fields; API page reads the registry
codeunit 50100 "API Fieldset Registry"
{
    procedure RegisterFields(var FieldList: List of [Integer])
    begin
        FieldList.Add(Database::"Sales Header");
        // ... add field IDs consistently
    end;
}
```
Use when: building a multi-tenant SaaS app where the API surface must be controllable without deploying new code.

**Pattern 2: Command Queue**
Purpose: Decouple request submission from execution. Producer inserts a command; consumer processes asynchronously.
```al
// Producer — submit command to queue
table 50100 "Command Queue"
{
    fields
    {
        field(1; Id; Integer) { AutoIncrement = true; }
        field(2; "Command Type"; Enum "Command Type") { }
        field(3; Payload; Blob) { }
        field(4; Status; Enum "Command Status") { }
        field(5; "Created At"; DateTime) { }
    }
}

// Producer code
procedure QueueCommand(CommandType: Enum "Command Type"; Payload: Text)
var
    Cmd: Record "Command Queue";
    OutStr: OutStream;
begin
    Cmd.Init();
    Cmd."Command Type" := CommandType;
    Cmd."Created At" := CurrentDateTime();
    Cmd.Status := Cmd.Status::Pending;
    Cmd.Payload.CreateOutStream(OutStr);
    OutStr.WriteText(Payload);
    Cmd.Insert(true);
end;
```
Consumer codeunit runs via Job Queue — reads Pending commands, processes each, sets Status to Processed or Failed.
Use when: long-running operations, retry-safe processing, audit trail requirements.

**Pattern 3: Delegate API Operation**
Purpose: Central dispatcher routes API operations to specialized handler codeunits based on operation type.
```al
codeunit 50200 "API Operation Dispatcher"
{
    procedure Dispatch(OperationType: Enum "API Operation"; Payload: Text): Text
    var
        Handler: Interface "IApiOperationHandler";
    begin
        Handler := OperationType;      // Interface + Enum polymorphism
        exit(Handler.Execute(Payload));
    end;
}
```
Use when: complex APIs where different record types or operation types need different handling logic.

**Pattern 4: Error Handling Pattern**
Purpose: Consistent catch-log-communicate pattern at every process boundary.
```al
// Always: (1) catch at outermost boundary, (2) log to telemetry, (3) surface actionable error
procedure ProcessOrder(var SalesHeader: Record "Sales Header")
var
    Dims: Dictionary of [Text, Text];
begin
    if not TryProcessOrder(SalesHeader) then begin
        Dims.Add('OrderNo', SalesHeader."No.");
        Dims.Add('ErrorText', GetLastErrorText());
        Session.LogMessage('MyApp-ERR10', 'Order processing failed',
            Verbosity::Error, DataClassification::SystemMetadata,
            TelemetryScope::ExtensionPublisher, Dims);
        Error(GetLastErrorText());    // Or use ErrorInfo for actionable errors
    end;
end;
```
Use when: any procedure that touches external systems or complex business logic.

**Pattern 5: Event Bridge**
Purpose: Connect BC system components via events rather than direct calls. Bridge subscribes to source event and routes to target.
```al
// Bridge codeunit — subscribes to legacy module event, calls new module
[EventSubscriber(ObjectType::Codeunit, Codeunit::"Legacy Posting", 'OnAfterPost', '', true, true)]
local procedure LegacyPost_Bridge(var EntryNo: Integer)
var
    NewModule: Codeunit "New Integration Module";
begin
    NewModule.HandlePostedEntry(EntryNo);   // Bridge translates and routes
end;
```
Use when: decoupling legacy BC modules from new extension code without modifying the legacy module.

**Pattern 6: Facade**
Purpose: Simplified interface to a complex subsystem. Exposes 3–5 high-level methods that orchestrate many lower-level calls.
```al
codeunit 50300 "Sales Posting Facade"
{
    // Simple high-level methods — hides complexity of Sales-Post, Sales-Calc-Discount, etc.
    procedure PostOrder(var SalesHeader: Record "Sales Header")
    begin
        ValidateOrder(SalesHeader);       // Internal method — calls multiple validators
        ApplyDiscounts(SalesHeader);      // Internal method
        InvokePosting(SalesHeader);       // Internal method — calls Sales-Post
        NotifyIntegrations(SalesHeader);  // Internal method — fires events
    end;

    procedure QuoteToOrder(var SalesHeader: Record "Sales Header")
    begin
        // ... orchestration
    end;
}
```
Use when: wrapping complex posting engines, external API clients, or multi-step business processes.

**Pattern 7: Generic Method**
Purpose: Reusable procedure that accepts varied input through parameters or interfaces. Reduces duplication across similar operations.
```al
// Generic validation — works on any record with a status field via interface
procedure ValidateStatus(Handler: Interface "IStatusValidatable"; RecordId: RecordId)
begin
    if not Handler.IsValidForPosting() then
        Error(Handler.GetValidationError());
end;
```
Use when: utility codeunits, common validation logic applied to multiple record types.

**Pattern 8: No. Series**
Purpose: Wrap BC No. Series for centralized sequential number generation. Never implement custom number sequences directly.
```al
procedure GetNextOrderNo(var MySetup: Record "My Setup"): Code[20]
var
    NoSeriesMgt: Codeunit NoSeriesManagement;
begin
    // Always use BC No. Series infrastructure for gap-free regulatory numbers
    exit(NoSeriesMgt.GetNextNo(MySetup."Order Nos.", WorkDate(), true));
end;
```
Use when: any document, entry, or record that requires a user-visible sequential number.
Do NOT use: NumberSequence (allows gaps) for regulatory/audit numbered series.

**Pattern 9: Template Method**
Purpose: Define an algorithm skeleton in a base procedure; specific steps are overridable via interface methods.
```al
// Base posting algorithm — fixed sequence, overridable steps
codeunit 50400 "Base Document Poster"
{
    procedure Post(var DocHeader: Record "My Document Header")
    var
        Strategy: Interface "IPostingStrategy";
    begin
        Strategy := DocHeader."Document Type";    // Enum drives implementation

        ValidateHeader(DocHeader);                  // Fixed step 1
        Strategy.CalculateAmounts(DocHeader);       // Variable step 2
        CreateLedgerEntries(DocHeader, Strategy);   // Fixed step 3
        Strategy.PostAdditionalEntries(DocHeader);  // Variable step 4
        FinalizeDocument(DocHeader);                // Fixed step 5
    end;
}
```
Use when: posting engines where the overall flow is fixed but specific calculations vary by document type.

**Key Points**
- Patterns 3, 7, 9 require the Interface + Enum polymorphism pattern (`AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md`)
- Pattern 2 (Command Queue) and Pattern 8 (No. Series) have BC-specific infrastructure to leverage
- Pattern 4 (Error Handling) must use `DataClassification::SystemMetadata` in `Session.LogMessage`
- Pattern 6 (Facade) reduces coupling between calling code and implementation details

**Use Cases**
- Apply Command Queue: any long-running or retry-safe operation initiated by user action
- Apply Facade: any codeunit that orchestrates more than 3 subsystems
- Apply No. Series: every document number, entry number, or batch number in a BC extension
- Apply Template Method: posting engines, import/export processors with shared structure but varying logic

**Related Knowledge**
- `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md` — required for patterns 3, 7, 9
- `AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md` — required for pattern 4
- `AL_LOCKING_PATTERNS.md` — No. Series (pattern 8) vs NumberSequence

**References**
- ALGuidelines.dev: "Design Patterns" — alguidelines.dev/docs/patterns
- Microsoft Learn: "NoSeriesManagement Codeunit" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/noseriesmanagement/noseriesmanagement-data-type
- Microsoft Learn: "Interfaces in AL" — learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-interfaces-in-al

---

## INDEX.md Update Instructions

**File**: `.github/docs/new-knowledge/INDEX.md`

### Statistics Block Change

Update the statistics table at the top of the file:

| Category | Before | After |
|----------|--------|-------|
| Patterns | 55 | 61 (+6) |
| Workarounds | 5 | 6 (+1) |
| Best Practices | 63 | 71 (+8) |
| Other | 8 | 11 (+3: Guides) |
| **Total** | **139** | **157** |

Update "Last Updated" date to `2026-05-29`.

### New Rows to Add

**Add to `## 🎯 Patterns` section** (6 new pattern rows):

```markdown
| AL Language: Interface + Enum Polymorphism Pattern | AL Language, Business Central, Interface, Enum, Polymorphism, Architecture, Modern AL | 2026-05-29 | [AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md](al/AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md) |
| AL Language: Async Execution Patterns | AL Language, Business Central, Async, Page Background Task, Session.StartSession, TaskScheduler, Job Queue, Performance | 2026-05-29 | [AL_PERFORMANCE_ASYNC_EXECUTION_PATTERNS.md](al/AL_PERFORMANCE_ASYNC_EXECUTION_PATTERNS.md) |
| AL Language: Read Scale-Out with DataAccessIntent | AL Language, Business Central, DataAccessIntent, ReadOnly, Read Scale-Out, Replica, Query, Report, Performance | 2026-05-29 | [AL_PERFORMANCE_READ_SCALEOUT.md](al/AL_PERFORMANCE_READ_SCALEOUT.md) |
| AL Language: Actionable Errors — Fix-it and Show-it | AL Language, Business Central, ErrorInfo, Fix-it, Show-it, Actionable Errors, BC23, Error UX | 2026-05-29 | [AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md](al/AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md) |
| AL Language: Database Locking Patterns | AL Language, Business Central, LockTable, Database Locking, Deadlock, NumberSequence, ReadIsolation, Transaction, Concurrency | 2026-05-29 | [AL_LOCKING_PATTERNS.md](al/AL_LOCKING_PATTERNS.md) |
| AL Language: ALGuidelines Design Patterns Reference | AL Language, Business Central, Design Patterns, ALGuidelines, Command Queue, Event Bridge, Facade, Template Method | 2026-05-29 | [AL_ALGUIDELINES_DESIGN_PATTERNS.md](al/AL_ALGUIDELINES_DESIGN_PATTERNS.md) |
```

**Add to `## 🔧 Workarounds` section** (1 new workaround row):

```markdown
| AL Language: with Statement Deprecation and Migration | AL Language, Business Central, with Statement, Deprecated, Refactoring, Naming Ambiguity, Code Quality | 2026-05-29 | [AL_WITH_STATEMENT_DEPRECATION.md](al/AL_WITH_STATEMENT_DEPRECATION.md) |
```

**Add to `## ⭐ Best Practices` section** (8 new best practice rows):

```markdown
| AL Language: Modern AL Data Types Guide | AL Language, Business Central, TextBuilder, Dictionary, List, Media, MediaSet, NumberSequence, Performance, Modern AL | 2026-05-29 | [AL_MODERN_DATA_TYPES_GUIDE.md](al/AL_MODERN_DATA_TYPES_GUIDE.md) |
| AL Language: Event Subscription Performance Impact | AL Language, Business Central, Event Subscribers, ModifyAll, DeleteAll, Performance, Table Events, Row-by-Row | 2026-05-29 | [AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md](al/AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md) |
| AL Language: Page Performance Patterns | AL Language, Business Central, Page Performance, FlowField, CalcFields, OnAfterGetRecord, CurrPage.Update, Background Task, Performance | 2026-05-29 | [AL_PERFORMANCE_PAGE_PATTERNS.md](al/AL_PERFORMANCE_PAGE_PATTERNS.md) |
| AL Language: Table Extension SQL Join Impact | AL Language, Business Central, Table Extensions, SQL Joins, Performance, BC23, Companion Table, SetLoadFields | 2026-05-29 | [AL_PERFORMANCE_TABLE_EXTENSION_SQL.md](al/AL_PERFORMANCE_TABLE_EXTENSION_SQL.md) |
| AL Language: Telemetry — Session.LogMessage Guide | AL Language, Business Central, Telemetry, Session.LogMessage, Application Insights, AppInsights, DataClassification, Custom Dimensions, EventId | 2026-05-29 | [AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md](al/AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md) |
| AL Language: Error Message Voice Guidelines | AL Language, Business Central, Error Messages, UX Writing, Voice, Tone, Error Dialog, Labels | 2026-05-29 | [AL_ERROR_MESSAGE_VOICE_GUIDELINES.md](al/AL_ERROR_MESSAGE_VOICE_GUIDELINES.md) |
| AL Language: Robust Coding Principles | AL Language, Business Central, Robust Code, Error Handling, Defensive Coding, Resilience, HttpClient, ReturnValue | 2026-05-29 | [AL_ROBUST_CODING_PRINCIPLES.md](al/AL_ROBUST_CODING_PRINCIPLES.md) |
| AL Language: API Page Best Practices | AL Language, Business Central, API Page, OData, REST, EntityName, APIVersion, DelayedInsert, Web Services, Integration | 2026-05-29 | [AL_API_PAGE_BEST_PRACTICES.md](al/AL_API_PAGE_BEST_PRACTICES.md) |
```

**Add to `## 📚 Other` section** (3 new other/guide rows):

```markdown
| AL Language: AL Object Types Reference | AL Language, Business Central, Object Types, Reference, Codeunit SubTypes, Table, Page, Enum, Interface, Query | 2026-05-29 | [AL_OBJECT_TYPES_REFERENCE.md](al/AL_OBJECT_TYPES_REFERENCE.md) |
| AL Language: AL Event System Guide | AL Language, Business Central, Events, IntegrationEvent, BusinessEvent, EventSubscriber, Publisher, Subscriber, SkipOnMissingLicense | 2026-05-29 | [AL_EVENT_SYSTEM_GUIDE.md](al/AL_EVENT_SYSTEM_GUIDE.md) |
| AL Language: Query Object Guide | AL Language, Business Central, Query, OData, DataItemLink, SqlJoinType, DataAccessIntent, NCCI, SIFT, Performance, FlowField | 2026-05-29 | [AL_QUERY_OBJECT_GUIDE.md](al/AL_QUERY_OBJECT_GUIDE.md) |
```

### Row Placement Notes

- Add new AL patterns at the end of the Patterns section (after the last AL pattern entry)
- Add the workaround entry at the end of the Workarounds section
- Add new best practices at the end of the Best Practices section
- Add new guide entries at the end of the Other section
- Do NOT reorder existing rows

---

## KNOWLEDGE_CONTENT_MAP.md Update Instructions

**File**: `.github/docs/KNOWLEDGE_CONTENT_MAP.md`

Update "Last Updated" date to `2026-05-29`.

Update the Parsing Hints line that says "Tags in `INDEX.md` enable keyword search across all 139 articles." to say "all 157 articles."

### BC AL Language Section Changes

The current `## 📦 BC AL Language (Business Central)` section has these subsections:
- AL Patterns & Architecture
- AL UI & Page Patterns
- AL Data & Records
- AL Testing
- AL Build, Compilation & Quality

Add the following new subsections and entries. Insert them BETWEEN "AL Data & Records" and "AL Testing":

**New subsection: AL Language Architecture**

```markdown
### AL Language Architecture

| Document | When to Use | Link |
|----------|-------------|------|
| AL Language: Interface + Enum Polymorphism Pattern | Replacing case/if dispatch chains; adding extensibility hooks for third-party extensions | [→](new-knowledge/al/AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md) |
| AL Language: AL Object Types Reference | Quick syntax reference when creating any new AL object type | [→](new-knowledge/al/AL_OBJECT_TYPES_REFERENCE.md) |
| AL Language: Modern AL Data Types Guide | Replacing string +=, temp tables for sets, Option fields, or custom number generation | [→](new-knowledge/al/AL_MODERN_DATA_TYPES_GUIDE.md) |
| AL Language: with Statement Deprecation and Migration | Refactoring existing with statements; enabling AA0036 linting | [→](new-knowledge/al/AL_WITH_STATEMENT_DEPRECATION.md) |
```

**New subsection: AL Performance**

```markdown
### AL Performance

| Document | When to Use | Link |
|----------|-------------|------|
| AL Performance: Async Execution Patterns | Choosing between Page Background Task, Session.StartSession, TaskScheduler, or Job Queue | [→](new-knowledge/al/AL_PERFORMANCE_ASYNC_EXECUTION_PATTERNS.md) |
| AL Performance: Event Subscription Impact | Before subscribing to table events on high-volume tables | [→](new-knowledge/al/AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md) |
| AL Performance: Page Performance Patterns | Reviewing any list page, Role Center, or OData-exposed page for performance | [→](new-knowledge/al/AL_PERFORMANCE_PAGE_PATTERNS.md) |
| AL Performance: Read Scale-Out with DataAccessIntent | Adding DataAccessIntent = ReadOnly to queries, reports, or API pages | [→](new-knowledge/al/AL_PERFORMANCE_READ_SCALEOUT.md) |
| AL Performance: Table Extension SQL Join Impact | Deciding where to place extension fields; optimizing queries with SetLoadFields | [→](new-knowledge/al/AL_PERFORMANCE_TABLE_EXTENSION_SQL.md) |
```

**New subsection: AL Telemetry & Robustness**

```markdown
### AL Telemetry & Robustness

| Document | When to Use | Link |
|----------|-------------|------|
| AL Language: Telemetry — Session.LogMessage Guide | Adding any telemetry call; diagnosing missing AppInsights events | [→](new-knowledge/al/AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md) |
| AL Language: Actionable Errors — Fix-it and Show-it | Adding recommended actions to error dialogs (BC 2023 wave 2+) | [→](new-knowledge/al/AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md) |
| AL Language: Error Message Voice Guidelines | Writing or reviewing any user-facing Error(), Message(), or ErrorInfo text | [→](new-knowledge/al/AL_ERROR_MESSAGE_VOICE_GUIDELINES.md) |
| AL Language: Robust Coding Principles | Reviewing any codeunit that calls external APIs, posts documents, or uses object IDs | [→](new-knowledge/al/AL_ROBUST_CODING_PRINCIPLES.md) |
| AL Language: Database Locking Patterns | Diagnosing deadlocks; optimizing LockTable placement; choosing NumberSequence vs No. Series | [→](new-knowledge/al/AL_LOCKING_PATTERNS.md) |
```

**New subsection: AL Integration & API** — Insert AFTER "AL Build, Compilation & Quality":

```markdown
### AL Integration & API

| Document | When to Use | Link |
|----------|-------------|------|
| AL Language: API Page Best Practices | Creating or reviewing any BC API page or OData endpoint | [→](new-knowledge/al/AL_API_PAGE_BEST_PRACTICES.md) |
| AL Language: AL Event System Guide | Declaring or subscribing to any AL event; choosing event type | [→](new-knowledge/al/AL_EVENT_SYSTEM_GUIDE.md) |
| AL Language: Query Object Guide | Creating queries for multi-table joins, aggregations, or OData analytics feeds | [→](new-knowledge/al/AL_QUERY_OBJECT_GUIDE.md) |
| AL Language: ALGuidelines Design Patterns Reference | Selecting a structural pattern for a new feature (queue, facade, delegate, template) | [→](new-knowledge/al/AL_ALGUIDELINES_DESIGN_PATTERNS.md) |
```

### Existing Subsection Updates

**In "AL Patterns & Architecture" subsection**, add at the end:

```markdown
| AL Language: ALGuidelines Design Patterns Reference | Selecting a structural design pattern for complex features | [→](new-knowledge/al/AL_ALGUIDELINES_DESIGN_PATTERNS.md) |
```

Note: This entry is a cross-reference. The primary placement is in "AL Integration & API". Adding it here too ensures pattern-seekers find it when browsing AL architecture patterns.

---

## Validation Checklist

Before closing this spec as complete, verify the following:

### File Creation Checklist (18 articles)

- [ ] `al/AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md` created
- [ ] `al/AL_OBJECT_TYPES_REFERENCE.md` created
- [ ] `al/AL_MODERN_DATA_TYPES_GUIDE.md` created
- [ ] `al/AL_WITH_STATEMENT_DEPRECATION.md` created
- [ ] `al/AL_PERFORMANCE_ASYNC_EXECUTION_PATTERNS.md` created
- [ ] `al/AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md` created
- [ ] `al/AL_PERFORMANCE_PAGE_PATTERNS.md` created
- [ ] `al/AL_PERFORMANCE_READ_SCALEOUT.md` created
- [ ] `al/AL_PERFORMANCE_TABLE_EXTENSION_SQL.md` created
- [ ] `al/AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md` created
- [ ] `al/AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md` created
- [ ] `al/AL_ERROR_MESSAGE_VOICE_GUIDELINES.md` created
- [ ] `al/AL_ROBUST_CODING_PRINCIPLES.md` created
- [ ] `al/AL_LOCKING_PATTERNS.md` created
- [ ] `al/AL_API_PAGE_BEST_PRACTICES.md` created
- [ ] `al/AL_EVENT_SYSTEM_GUIDE.md` created
- [ ] `al/AL_QUERY_OBJECT_GUIDE.md` created
- [ ] `al/AL_ALGUIDELINES_DESIGN_PATTERNS.md` created

### Article Content Checklist (per article)

Each article must have ALL of:
- [ ] Correct filename (UPPERCASE_UNDERSCORE.md)
- [ ] Correct `**Category**:` header value (matches spec)
- [ ] `**Date Added**: 2026-05-29`
- [ ] `**Status**: Active`
- [ ] All tags from spec present in `**Tags**:`
- [ ] Overview section (1–2 sentences)
- [ ] Problem Statement section with subsections
- [ ] Solution section with AL code examples (` ```al ` fence)
- [ ] Use Cases section with "Use when" and "Don't use when"
- [ ] Related Knowledge section with links to other articles
- [ ] References section with Microsoft Learn URLs
- [ ] All AL code examples compile conceptually (correct syntax)

### INDEX.md Checklist

- [ ] Statistics table updated (139 → 157 total)
- [ ] Last Updated date updated to 2026-05-29
- [ ] 18 new rows added to correct sections
- [ ] No duplicate rows
- [ ] All file paths use `al/FILENAME.md` format

### KNOWLEDGE_CONTENT_MAP.md Checklist

- [ ] Last Updated date updated to 2026-05-29
- [ ] "139 articles" text updated to "157 articles"
- [ ] 4 new subsections added under BC AL Language
- [ ] All 18 new articles appear in the content map (some appear in multiple subsections — this is correct)
- [ ] Existing entries not disturbed

### Cross-Reference Integrity

Verify the following internal links resolve (file exists when article is created):
- Articles referencing `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md`: Articles 2, 3, 18
- Articles referencing `AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md`: Articles 6, 13, 14, 18
- Articles referencing `AL_PERFORMANCE_READ_SCALEOUT.md`: Articles 15, 17
- Articles referencing `AL_LOCKING_PATTERNS.md`: Articles 3, 18
- Articles referencing `AL_ROBUST_CODING_PRINCIPLES.md`: Articles 10, 11

---

## Implementation Order

Implement in this order to ensure cross-references resolve:

**Phase 1 — Foundation (no dependencies)**
1. Article 1: `AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md`
2. Article 2: `AL_OBJECT_TYPES_REFERENCE.md`
3. Article 3: `AL_MODERN_DATA_TYPES_GUIDE.md`
4. Article 4: `AL_WITH_STATEMENT_DEPRECATION.md`

**Phase 2 — Performance (depends on Phase 1)**
5. Article 8: `AL_PERFORMANCE_READ_SCALEOUT.md` (referenced by others)
6. Article 9: `AL_PERFORMANCE_TABLE_EXTENSION_SQL.md`
7. Article 5: `AL_PERFORMANCE_ASYNC_EXECUTION_PATTERNS.md`
8. Article 6: `AL_PERFORMANCE_EVENT_SUBSCRIPTION_IMPACT.md`
9. Article 7: `AL_PERFORMANCE_PAGE_PATTERNS.md`

**Phase 3 — Observability (depends on Phase 1)**
10. Article 10: `AL_TELEMETRY_SESSION_LOGMESSAGE_GUIDE.md` (referenced by others)
11. Article 13: `AL_ROBUST_CODING_PRINCIPLES.md`
12. Article 14: `AL_LOCKING_PATTERNS.md`
13. Article 12: `AL_ERROR_MESSAGE_VOICE_GUIDELINES.md`
14. Article 11: `AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md`

**Phase 4 — Integration & API (depends on all phases)**
15. Article 17: `AL_QUERY_OBJECT_GUIDE.md`
16. Article 16: `AL_EVENT_SYSTEM_GUIDE.md`
17. Article 15: `AL_API_PAGE_BEST_PRACTICES.md`
18. Article 18: `AL_ALGUIDELINES_DESIGN_PATTERNS.md`

**Phase 5 — Index Updates**
19. Update `INDEX.md` statistics and add 18 rows
20. Update `KNOWLEDGE_CONTENT_MAP.md` with new subsections

---

## Effort Estimate

| Phase | Articles | Estimated Time |
|-------|---------|---------------|
| Phase 1 | 4 articles | 3–4 hours |
| Phase 2 | 5 articles | 4–5 hours |
| Phase 3 | 5 articles | 4–5 hours |
| Phase 4 | 4 articles | 3–4 hours |
| Phase 5 | Index updates | 1 hour |
| **Total** | **18 articles + 2 file updates** | **15–19 hours** |

All articles in a single phase are independent and can be parallelized across agents.









