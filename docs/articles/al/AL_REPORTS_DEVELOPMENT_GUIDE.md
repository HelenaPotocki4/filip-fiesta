# AL Reports Development Guide

**Doc Type**: AL Language

**Source**: https://learn.microsoft.com/en-us/dynamics365/business-central/reports-develop-reports\
**Compiled**: 2026-05-14\
**Scope**: BC AL report objects — structure, dataset, layouts (Excel/Word/RDLC), triggers, best practices

______________________________________________________________________

## 1. Report Object Structure

A report object contains these sections (order matters):

```al
report ObjectId "Report Name"
{
    // 1. Properties
    Caption = 'My Report';
    UsageCategory = ReportsAndAnalysis;
    ApplicationArea = All;
    AllowScheduling = true;
    DataAccessIntent = ReadOnly;
    DefaultRenderingLayout = MyLayout;  // modern way; references a layout ID in rendering{}

    // 2. Dataset (REQUIRED for data/document reports)
    dataset { }

    // 3. Request page (optional)
    requestpage { }

    // 4. Rendering — layouts (optional but RECOMMENDED for any report with output)
    rendering { }

    // 5. Labels (optional — for static text in layouts)
    labels { }

    // 6. Code (triggers, procedures, variables)
}
```

### Key Properties

| Property                 | Purpose                                                                               |
| ------------------------ | ------------------------------------------------------------------------------------- |
| `Caption`                | Report title shown in Tell Me, request page, report explorer                          |
| `UsageCategory`          | Controls visibility: `ReportsAndAnalysis`, `Administration`, `Documents`, `None`      |
| `ApplicationArea`        | Required; `All` for most BC apps                                                      |
| `AllowScheduling`        | Allows background scheduling; also controls preview mode (see §5)                     |
| `DataAccessIntent`       | `ReadOnly` = read from secondary replica (better performance for read-only reports)   |
| `DefaultRenderingLayout` | ID of the default layout in the `rendering` section                                   |
| `ProcessingOnly`         | `true` = no layout, no output, just data processing (existing Report 90000 uses this) |

______________________________________________________________________

## 2. Layout Types — Choosing the Right One

| Type      | Best For                                | User-editable?    | Printing                      | Notes                                   |
| --------- | --------------------------------------- | ----------------- | ----------------------------- | --------------------------------------- |
| **Excel** | Analytical reports, pivot tables        | ✅ No-code        | ❌ No print from request page | PivotTable, charts, PowerQuery          |
| **Word**  | Document reports (invoices, statements) | ✅ Low-code       | ✅ Yes                        | **Recommended over RDL for documents**  |
| **RDLC**  | Pixel-perfect printing, complex layouts | ❌ Developer only | ✅ Yes                        | Runs in sandbox; slower for doc reports |

> ⚠️ **Microsoft recommendation**: For document reports (invoices, Z-Reports, receipts), **prefer Word over RDLC** — RDLC runs in a sandboxed app domain which is slower for sending emails and other UI-related actions. RDL is only truly needed when you require pixel-perfect control that Word cannot provide.

______________________________________________________________________

## 3. Modern `rendering` Section (BC 21+)

The modern approach defines layouts in a `rendering` block instead of the old `DefaultLayout`/`RDLCLayout` properties:

```al
rendering
{
    layout(RDLCLayout)          // This ID is referenced by DefaultRenderingLayout
    {
        Type = RDLC;
        Caption = 'Standard Print Layout';
        Summary = 'Standard Z-Report print layout';
        LayoutFile = 'src/Reports/Layouts/RetailZReport.rdlc';
    }
    layout(ExcelLayout)
    {
        Type = Excel;
        Caption = 'Analysis (Excel)';
        LayoutFile = 'src/Reports/Layouts/RetailZReport.xlsx';
    }
}
```

### Old syntax (still supported but deprecated):

```al
// AVOID in new code:
DefaultLayout = RDLC;
RDLCLayout = 'MyRDLReport.rdl';
```

### RDLC File Generation

When you **build the extension** (`Ctrl+Shift+B`) with a `rendering` block pointing to a non-existent `.rdlc` file, VS Code generates a skeleton `.rdlc` with the dataset columns. Then open it in **SQL Server Report Builder** or **Microsoft RDLC Report Designer** to design the layout.

> If the file is not generated automatically, add to VS Code `settings.json`:
>
> ```json
> "al.compilationOptions": { "generateReportLayout": true }
> ```

______________________________________________________________________

## 4. Dataset — Data Items and Columns

### Basic Structure

```al
dataset
{
    dataitem(ZReportHeader; "Retail Z-Report Header-RetBET")
    {
        // Columns expose fields to the layout
        column(ReportNo; "Report No.") { }
        column(ReportDate; "Report Date") { }

        // Use IncludeCaption to expose the field caption as a parameter
        column(TotalSales; "Total Sales")
        {
            IncludeCaption = true;
        }

        // Nested dataitem — linked to parent
        dataitem(ZReportLine; "Retail Z-Report Line-RetBET")
        {
            DataItemLink = "Report No." = field("Report No.");  // link to parent
            column(LineType; "Line Type") { }
            column(LineAmount; Amount) { }
        }
    }
}
```

### DataItemLink

- Links nested dataitems to parent (like a JOIN)
- Records are filtered: only rows where child."Report No." = parent."Report No."

### Column Sources

Columns can be:

- A **table field**: `column(Name; FieldName) { }`
- A **variable**: `column(MyText; GlobalTextVar) { }`
- An **expression**: `column(FullName; Name + ' ' + "Name 2") { }`

### Filtering in Dataset

```al
dataitem(ZReportLine; "Retail Z-Report Line-RetBET")
{
    DataItemTableView = sorting("Report No.", "Line No.");
    RequestFilterFields = "Line Type";  // user can filter on these in request page
}
```

______________________________________________________________________

## 5. Report Triggers

### Key Triggers (execution order)

```text
OnInitReport      → Runs once when report is first invoked (initialize variables)
OnPreReport       → Runs before any data is processed (set up globals, validate setup)
  OnPreDataItem   → Runs before first record of each data item
    OnAfterGetRecord → Runs for every record (compute derived values)
  OnPostDataItem  → Runs after last record of each data item
OnPostReport      → Runs after all data processed (cleanup)
```

### Common Patterns

```al
trigger OnPreReport()
begin
    // Validate required setup before processing
    RetailSetup.Get();
    RetailSetup.TestField("Cash Over/Short Account");
end;

trigger OnAfterGetRecord()    // on a dataitem
begin
    // Compute values not directly in the table
    NetAmount := GrossAmount - VATAmount;
end;
```

______________________________________________________________________

## 6. Labels Section

Use the `labels` section for **static texts** that appear in layouts (headings, captions not tied to table fields):

```al
labels
{
    LblZReport = 'Z-Report', Comment = 'Report title', Locked = false;
    LblPosted = 'POSTED', Comment = 'Watermark for posted reports', Locked = false;
    LblGrossSales = 'Gross Sales', Comment = 'Financial summary label', Locked = false;
    LblPage = 'Page', Locked = false;
}
```

Labels defined here are available as **parameters** in the RDLC layout and as **column values** in Excel/Word layouts. All labels go through the XLIFF translation pipeline automatically.

> For field captions already defined on table fields, use `IncludeCaption = true` on the column instead of duplicating them in labels.

______________________________________________________________________

## 7. Request Page

Controls what the user sees before running the report:

```al
requestpage
{
    SaveValues = true;          // Saves user's filter/option values between runs
    AboutTitle = 'Z-Report';
    AboutText = 'Print or preview the EOD Z-Report for this shift.';

    layout
    {
        area(Content)
        {
            group(Options)
            {
                Caption = 'Options';
                field(ShowVariance; ShowVariance)
                {
                    Caption = 'Show Cash Variance';
                    ApplicationArea = All;
                    ToolTip = 'Specifies whether to show the cash variance section.';
                }
            }
        }
    }
}
```

### Preview Mode (controlled by properties)

| `SaveValues` | `AllowScheduling` | Mode                                                        |
| ------------ | ----------------- | ----------------------------------------------------------- |
| `true`       | `true`            | **Multiple-preview** (request page stays open; recommended) |
| `true`       | `false`           | Preview & Close                                             |
| `false`      | any               | Preview & Close                                             |

**Multiple-preview** is the default and recommended mode. It creates a child instance to render the preview, so `OnInitReport` runs twice — design accordingly.

______________________________________________________________________

## 8. Running Reports from AL Code

### From a page action (most common):

```al
action(PrintZReport)
{
    trigger OnAction()
    begin
        // true = show request page, false = don't save request page values
        Report.Run(Report::"Retail Z-Report-RetBET", true, false, Rec);
    end;
}
```

### Without request page:

```al
Report.RunModal(Report::"Retail Z-Report-RetBET", false, false, Rec);
```

### With explicit filter:

```al
ZReportHeader.SetRange("Report No.", Rec."Report No.");
Report.Run(Report::"Retail Z-Report-RetBET", true, false, ZReportHeader);
```

______________________________________________________________________

## 9. Processing-Only Reports (No Layout)

When `ProcessingOnly = true`, the report has no visual output — it only processes data. Use when you need request page functionality (filters, options) without printing.

```al
report 90000 "Retail Add Item Price-RetBET"
{
    ProcessingOnly = true;
    dataset
    {
        dataitem(Item; Item)
        {
            trigger OnAfterGetRecord()
            begin
                // Do something with each item record
            end;
        }
    }
    requestpage { ... }
}
```

> The existing project Report 90000 uses this pattern.

______________________________________________________________________

## 10. RDLC Layout File Structure (Skeleton)

A generated skeleton RDLC looks like this when opened in Report Builder:

```xml
<?xml version="1.0" encoding="utf-8"?>
<Report xmlns="http://schemas.microsoft.com/sqlserver/reporting/2010/01/reportdefinition">
  <DataSources>
    <DataSource Name="DataSet_Result">
      <ConnectionProperties>
        <DataProvider>AL</DataProvider>
        <ConnectString>data source=DataSet_Result</ConnectString>
      </ConnectionProperties>
    </DataSource>
  </DataSources>
  <DataSets>
    <DataSet Name="DataSet_Result">
      <!-- Fields match column() names from the AL dataset -->
      <Fields>
        <Field Name="ReportNo"><DataField>ReportNo</DataField></Field>
        <Field Name="TotalSales"><DataField>TotalSales</DataField></Field>
        <!-- ... -->
      </Fields>
      <Query>...</Query>
    </DataSet>
  </DataSets>
  <Body>
    <!-- Tablix, TextBox, etc. controls go here -->
  </Body>
</Report>
```

**Key points:**

- Field names in RDLC (`<DataField>`) must match the **column identifier** in AL (first parameter of `column()`), NOT the field name
- Column identifier: `column(TotalSales; "Total Sales")` → RDLC field = `TotalSales`
- Labels defined in AL `labels{}` become report **Parameters** in RDLC (prefix `Parameters!LblName.Value`)
- Field captions included via `IncludeCaption = true` become `FieldCaption` fields in RDLC (e.g., `TotalSales_Caption`)

______________________________________________________________________

## 11. Performance Best Practices

- `DataAccessIntent = ReadOnly` — use secondary replica for read-only reports
- Use `SetLoadFields` on data items where possible (reduces DB reads)
- Prefer `Query` objects as dataset source when joining many tables (more efficient than nested dataitems)
- Avoid complex calculations in `OnAfterGetRecord`; pre-aggregate in OnPreDataItem where possible
- Excel layouts are faster than RDLC for analytical reports; RDLC is slower in general

______________________________________________________________________

## 12. Project-Specific Notes (BE-terna Retail)

| Item              | Value                                                        |
| ----------------- | ------------------------------------------------------------ |
| Existing reports  | Report 90000 `Retail Add Item Price-RetBET` (ProcessingOnly) |
| New report needed | Report 90001 `Retail Z-Report-RetBET` (RDLC document report) |
| Layout file path  | `src/Reports/Layouts/RetailZReport.rdlc`                     |
| Report directory  | `Be-Terna Retail/src/Reports/Reports/`                       |
| Layout directory  | `Be-Terna Retail/src/Reports/Layouts/` (create if needed)    |
| ID range          | Main app: 90000–90900; Report 90001 is within range ✅       |

### Z-Report specific AL skeleton:

```al
report 90001 "Retail Z-Report-RetBET"
{
    Caption = 'Retail Z-Report';
    UsageCategory = None;           // invoked from page action, not Tell Me search
    ApplicationArea = All;
    DefaultRenderingLayout = RDLCLayout;
    DataAccessIntent = ReadOnly;

    dataset { ... }

    rendering
    {
        layout(RDLCLayout)
        {
            Type = RDLC;
            Caption = 'Retail Z-Report';
            LayoutFile = 'src/Reports/Layouts/RetailZReport.rdlc';
        }
    }

    labels
    {
        LblZReport = 'Z-Report';
        LblPosted = 'POSTED';
        // section headers...
    }
}
```

> **Why `UsageCategory = None`**: The Z-Report is always printed from the Z-Report Card page action (via `Report.Run`), never by users searching Tell Me. Setting `None` hides it from report search/explorer, which is correct for document reports invoked programmatically.

______________________________________________________________________

## 13. Word vs RDLC Decision for Z-Report

Given Microsoft's recommendation to prefer Word over RDLC for document reports:

| Factor                                           | Word        | RDLC                             |
| ------------------------------------------------ | ----------- | -------------------------------- |
| Complex multi-section layout (groups, subtotals) | ⚠️ Harder   | ✅ Easy                          |
| "POSTED" watermark                               | ❌ Hard     | ✅ Easy (conditional visibility) |
| Conditional formatting                           | ⚠️ Limited  | ✅ Full control                  |
| Performance                                      | ✅ Better   | ⚠️ Sandboxed                     |
| Developer effort                                 | ✅ Low-code | ⚠️ SQL Report Builder required   |

**Decision for Z-Report**: Use **RDLC** — the Z-Report needs conditional "POSTED" watermark, multi-section grouping (header / payment methods / VAT breakdown / counts), and subtotals. These requirements favor RDLC's pixel-perfect control. The performance difference is acceptable since Z-Reports are rarely printed (once per shift close).

______________________________________________________________________

*Sources: Microsoft Learn — BC Developer Docs, compiled 2026-05-14*
