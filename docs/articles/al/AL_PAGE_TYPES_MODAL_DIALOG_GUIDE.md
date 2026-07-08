# AL Page Types & Modal Dialog Guide

**Doc Type**: AL Language

## Source

- https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-pagetype-property
- https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-pages-overview
- https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-page-type-promptdialog

______________________________________________________________________

## Page Types Quick Reference

| PageType                | Use For                                    | Modal? | Buttons                |
| ----------------------- | ------------------------------------------ | ------ | ---------------------- |
| `Card`                  | Master/reference data (single record)      | No     | —                      |
| `List`                  | Entity overviews, inline editing           | No     | —                      |
| `Document`              | Transactions (header+lines)                | No     | —                      |
| `Worksheet`             | Line-based data entry, journals            | No     | —                      |
| `ListPlus`              | Statistics, details with sub-list          | No     | —                      |
| `RoleCenter`            | Home page / role dashboard                 | No     | —                      |
| `CardPart` / `ListPart` | Embedded in FactBox or RoleCenter          | No     | —                      |
| `HeadlinePart`          | Rotating headlines on RoleCenter           | No     | —                      |
| `API`                   | Web service endpoints only (no UI)         | No     | —                      |
| `ConfirmationDialog`    | Warnings / confirmations before proceeding | Yes    | Yes / No               |
| `StandardDialog`        | Simple single-step data entry dialog       | Yes    | OK / Cancel            |
| `NavigatePage`          | Multi-step wizard (assisted setup)         | Yes    | Back / Next / Finish   |
| `PromptDialog`          | Copilot / generative AI interaction        | Yes    | Generate / OK / Cancel |
| `ConfigurationDialog`   | Configure a process (under development)    | Yes    | —                      |
| `UserControlHost`       | Single user control host                   | No     | —                      |

______________________________________________________________________

## Modal Dialog Types — Key Differences

### `ConfirmationDialog`

- **Purpose**: Warn or ask user to confirm before continuing a task
- **Buttons**: Yes / No (or OK depending on usage)
- **`RunModal` return**: `Action::Yes` / `Action::No`
- **When to use**: "Are you sure you want to delete?" type prompts

### `StandardDialog`

- **Purpose**: Routine dialog for simple, single-screen data entry
- **Buttons**: OK / Cancel (rendered automatically)
- **`RunModal` return**: `Action::LookupOK` (OK) / `Action::Cancel`
- **When to use**: Any single-step input dialog — denomination count, filter selection, parameter entry
- **Key**: Does NOT require any special action definitions — OK/Cancel are automatic

### `NavigatePage` (Wizard)

- **Purpose**: Multi-step assisted setup guide (wizard)
- **Buttons**: Back / Next / Finish (footer bar)
- **`RunModal` return**: `Action::LookupOK` when Finish is clicked
- **When to use**: Setup guides with 2+ sequential steps (e.g., assisted setup wizards)
- **Key**: Requires `InFooterBar = true` actions for Back/Next/Finish to work properly

### `PromptDialog`

- **Purpose**: Generative AI / Copilot interaction pages
- **Buttons**: Generate / Regenerate / OK / Cancel (system actions)
- **Requires**: `PromptMode` property (`Prompt` / `Generate` / `Content`)
- **When to use**: Only for Copilot AI features

______________________________________________________________________

## Common Mistake: NavigatePage Instead of StandardDialog

```al
// ❌ WRONG — wizard UI (Back/Next/Finish), no OK/Cancel visible
page 90085 "My Input Page"
{
    PageType = NavigatePage;
    // ... single repeater for data entry
}

// ✅ CORRECT — shows OK/Cancel automatically
page 90085 "My Input Page"
{
    PageType = StandardDialog;
    // ... single repeater for data entry
}
```

**NavigatePage** renders wizard navigation (Back/Next/Finish) — NOT OK/Cancel.\
**StandardDialog** renders OK/Cancel — the standard pattern for single-step data entry modals.

______________________________________________________________________

## RunModal Pattern with StandardDialog

```al
// Opening the page modally and checking the result
if Page.RunModal(Page::"My Input Page", MyRecord) <> Action::LookupOK then begin
    // User pressed Cancel — abort
    exit;
end;
// User pressed OK — proceed with MyRecord data
```

This works correctly with `PageType = StandardDialog`.\
It also works with `NavigatePage` (Finish = `LookupOK`) but shows wizard UI instead of OK/Cancel.

______________________________________________________________________

## Decision Tree: Which Dialog Page Type?

```text
Is this a Copilot/AI feature?
  → YES: PromptDialog

Is this a simple warning or yes/no question?
  → YES: ConfirmationDialog

Does the user need to go through multiple sequential steps?
  → YES (2+ steps, wizard flow): NavigatePage
  → NO (single screen): StandardDialog
```

______________________________________________________________________

## Page Types for BC27+ (Runtime Versions)

| Feature                              | Runtime                  |
| ------------------------------------ | ------------------------ |
| All classic types (Card, List, etc.) | 1.0                      |
| PromptDialog                         | 12.1                     |
| ConfigurationDialog                  | 14.0 (under development) |
| UserControlHost                      | 15.0                     |

______________________________________________________________________

## Related AL Clean Code Rules

- See `AL_CLEAN_CODE_CHECKLIST.md` for AA0074 label suffixes and other analyzer rules
- Tooltip goes on table fields, not page controls (TM #27)
