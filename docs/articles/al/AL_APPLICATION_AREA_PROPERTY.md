# AL ApplicationArea Property — Reference and Usage Guide

**Category**: AL Language
**Doc Type**: Guide
**Tags**: AL, Business Central, ApplicationArea, UI Visibility, Experience Tier, UsageCategory, Page Controls, Page Fields, Actions, Application Area Setup, Inheritance, BC2022
**Date Added**: 2026-06-28

______________________________________________________________________

## Overview

The `ApplicationArea` property controls the visibility of page controls, fields, actions, and entire pages or reports based on which application areas are active in the current session. It is the primary mechanism for defining differentiated user experiences in Business Central without writing conditional visibility code. In extensions that do not target a specific experience tier, `ApplicationArea = All` is the standard minimum to ensure controls remain visible regardless of which areas are active.

______________________________________________________________________

## What It Controls

`ApplicationArea` applies to:

- Page fields, labels, parts, system parts, chart parts
- Page actions, custom actions, file upload actions, user controls
- Pages and reports (as a page-level default since BC 2022 wave 2)

When any application area is enabled in a session, controls **without** an `ApplicationArea` tag become invisible. Every control in an extension that uses experience tiers must be tagged.

______________________________________________________________________

## Standard Values

| Value        | Meaning                                                                                                  |
| ------------ | -------------------------------------------------------------------------------------------------------- |
| `All`        | Always visible — no application area filtering                                                           |
| `Basic`      | Visible in Basic experience                                                                              |
| `Suite`      | Visible in Essential (Suite) experience                                                                  |
| `Advanced`   | Hidden by default in all built-in experiences — must be enabled via extension                            |
| Custom names | Any AL identifier (letters, digits, underscores; no spaces) matching a field in `Application Area Setup` |

Multiple values are comma-separated:

```al
ApplicationArea = Basic, Suite;
```

______________________________________________________________________

## Syntax

```al
// Single area
ApplicationArea = All;

// Multiple areas
ApplicationArea = Basic, Suite;

// Custom area
ApplicationArea = ExampleAppArea;
```

______________________________________________________________________

## Property Inheritance (BC 2022 Release Wave 2+)

From BC 2022 wave 2, controls **inherit** `ApplicationArea` from their parent page or report if not set explicitly:

```al
page 50100 MyPage
{
    ApplicationArea = Suite;  // default for all controls on this page

    layout
    {
        area(Content)
        {
            field(Name; Rec.Name)
            {
                // inherits Suite from page — no explicit tag needed
            }
            field(InternalCode; Rec.InternalCode)
            {
                ApplicationArea = Advanced;  // override per-control
            }
        }
    }
}
```

**Key restriction**: inheritance does NOT apply to page extensions or report extensions. Those must set `ApplicationArea` explicitly on every added control.

______________________________________________________________________

## Relationship with UsageCategory

`UsageCategory` works alongside `ApplicationArea` to make a page or report searchable in Business Central's navigation (Tell Me). Both must be set together for a page to appear in search results:

```al
page 50100 MyPage
{
    ApplicationArea = Suite;
    UsageCategory = Lists;
    ...
}
```

`ApplicationArea` alone (without `UsageCategory`) is valid as a visibility control without forcing search visibility.

______________________________________________________________________

## Session Check at Runtime

The `ApplicationArea` method on the `Session` codeunit returns the currently active areas as a comma-separated string, allowing runtime checks:

```al
trigger OnOpenPage()
begin
    // Session.ApplicationArea('ExampleAppArea') is the explicit, fully-qualified form
    if ApplicationArea('ExampleAppArea') then
        Message('Example extension is active.');
end;
```

______________________________________________________________________

## Common Mistakes

| Mistake                                                                              | Consequence                                                             |
| ------------------------------------------------------------------------------------ | ----------------------------------------------------------------------- |
| Omitting `ApplicationArea` on any control in an extension that uses experience tiers | Control is invisible when an experience tier is active                  |
| Relying on page-level inheritance in a page extension                                | Inheritance does not apply to extensions — tag explicitly               |
| Using spaces in custom area names                                                    | Not allowed — `Example App Area` must be referenced as `ExampleAppArea` |
| Setting `ApplicationArea` without `UsageCategory` and expecting search visibility    | Page will not appear in Tell Me search                                  |

______________________________________________________________________

## Related Articles

- [AL_PATTERN_APPLICATION_AREA_EXTENSION.md](AL_PATTERN_APPLICATION_AREA_EXTENSION.md) — full pattern for defining and registering custom application areas
- [AL_LC0020_APPLICATIONAREA_REDUNDANCY.md](AL_LC0020_APPLICATIONAREA_REDUNDANCY.md) — LinterCop rule LC0020: redundant ApplicationArea tags on controls when page already sets it

## References

- [ApplicationArea Property — Microsoft Learn](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-applicationarea-property)
- [Extending Application Areas — Microsoft Learn](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-extending-application-areas)
- [ApplicationArea Method (Session)](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/session/session-applicationarea-method)
