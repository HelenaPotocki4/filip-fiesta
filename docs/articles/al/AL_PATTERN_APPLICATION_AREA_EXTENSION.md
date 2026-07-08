# AL Application Area Extension Pattern

**Category**: AL Language
**Doc Type**: Pattern
**Tags**: AL, Business Central, ApplicationArea, Extension, Experience Tier, Application Area Setup, OnInstallAppPerCompany, OnGetEssentialExperienceAppAreas, OnValidateApplicationAreas, Application Area Mgmt, Custom Application Area, UI Visibility
**Date Added**: 2026-06-28

______________________________________________________________________

## Overview

When an extension introduces controls that should only appear under a specific experience tier, it must register a **custom application area**. This pattern covers the four-object sequence required: extend the `Application Area Setup` table, enable the area at install time, register it with an experience tier event, and optionally validate it.

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

Business Central's experience tiers (Essential, Premium) control which controls are visible. A new extension that adds fields, actions, or pages needs its own application area tag so the platform can show or hide those controls correctly — without hardcoding visibility conditions into every page trigger.

### When Does This Problem Occur?

Any time an extension:

- Adds fields or actions that belong to a specific functional scenario
- Targets a specific experience tier (Essential, Premium, or a custom tier)
- Needs the ability to check at runtime whether its feature set is active

### Impact Without the Pattern

Controls without a registered application area tag are invisible when any experience tier is active. Extensions that tag controls with a name not registered in `Application Area Setup` silently hide all those controls.

______________________________________________________________________

## Implementation

### Step 1 — Extend Application Area Setup

Add a boolean field whose name (without spaces) becomes the application area tag:

```al
tableextension 50100 "My Ext Application Area Setup" extends "Application Area Setup"
{
    fields
    {
        // Field name spaces are stripped in the tag: ApplicationArea = MyFeatureArea;
        field(50100; "My Feature Area"; Boolean) { }
    }
}
```

### Step 2 — Enable at Install

A codeunit of subtype `Install` enables the area when the extension is first installed per company:

```al
codeunit 50101 "My Feature Install"
{
    Subtype = Install;

    trigger OnInstallAppPerCompany()
    var
        EnableMyFeature: Codeunit "Enable My Feature";
    begin
        if EnableMyFeature.IsMyFeatureAreaEnabled() then
            exit;

        EnableMyFeature.EnableMyFeature();
    end;
}
```

### Step 3 — Register With Experience Tier

Subscribe to the appropriate `OnGet...ExperienceAppAreas` event on `Application Area Mgmt. Facade`. The event fires every time an experience tier is reset (for example, after a company switch or upgrade):

```al
codeunit 50100 "Enable My Feature"
{
    // Register with Essential tier (additive — also covers Premium)
    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Application Area Mgmt. Facade",
        'OnGetEssentialExperienceAppAreas', '', false, false)]
    local procedure RegisterOnGetEssentialExperienceAppAreas(
        var TempApplicationAreaSetup: Record "Application Area Setup" temporary)
    begin
        TempApplicationAreaSetup."My Feature Area" := true;
    end;

    // Validate that the area is present when Essential is active
    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Application Area Mgmt.",
        'OnValidateApplicationAreas', '', false, false)]
    local procedure ValidateOnValidateApplicationAreas(
        ExperienceTierSetup: Record "Experience Tier Setup";
        TempApplicationAreaSetup: Record "Application Area Setup" temporary)
    begin
        if ExperienceTierSetup.Essential then
            if not TempApplicationAreaSetup."My Feature Area" then
                Error('My Feature Area must be part of Essential for this extension to work.');
    end;

    // Helper: runtime check
    procedure IsMyFeatureAreaEnabled(): Boolean
    var
        ApplicationAreaSetup: Record "Application Area Setup";
        ApplicationAreaMgmtFacade: Codeunit "Application Area Mgmt. Facade";
    begin
        if ApplicationAreaMgmtFacade.GetApplicationAreaSetupRecFromCompany(ApplicationAreaSetup, CompanyName()) then
            exit(ApplicationAreaSetup."My Feature Area");
    end;

    // Helper: trigger the experience tier refresh
    procedure EnableMyFeature()
    var
        ApplicationAreaMgmtFacade: Codeunit "Application Area Mgmt. Facade";
    begin
        ApplicationAreaMgmtFacade.RefreshExperienceTierCurrentCompany();
    end;
}
```

### Step 4 — Tag Controls

Every control added by the extension must be explicitly tagged. Inheritance from the base page does not apply to extensions:

```al
pageextension 50100 CustomerListExt extends "Customer List"
{
    layout
    {
        addafter(Name)
        {
            field(MyFeatureField; Rec."My Feature Field")
            {
                Caption = 'My Feature Field';
                ApplicationArea = MyFeatureArea;
                ToolTip = 'Field added by My Feature extension.';
            }
        }
    }

    trigger OnOpenPage()
    var
        EnableMyFeature: Codeunit "Enable My Feature";
    begin
        if EnableMyFeature.IsMyFeatureAreaEnabled() then
            Message('My Feature extension is active.');
    end;
}
```

______________________________________________________________________

## Experience Tier Events Reference

| Event                              | When to subscribe                                                                                            |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `OnGetEssentialExperienceAppAreas` | Area should appear in Essential (and Premium, because tiers are additive)                                    |
| `OnGetPremiumExperienceAppAreas`   | Area should appear in Premium only                                                                           |
| `OnSetExperienceTier`              | Extension needs to act when any experience tier is applied (e.g. to support a custom tier defined elsewhere) |

Tiers are **additive**: subscribing to `OnGetEssentialExperienceAppAreas` automatically covers Premium. Subscribe to only the lowest tier you intend to support.

______________________________________________________________________

## Special Case: Enabling the Advanced Area

`Advanced` is a built-in area tag that is not assigned to any experience tier by default. Hidden Dynamics NAV-era controls are tagged with it. To restore them:

```al
codeunit 50102 EnableAdvancedArea
{
    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Application Area Mgmt. Facade",
        'OnGetEssentialExperienceAppAreas', '', false, false)]
    local procedure EnableAdvancedOnEssential(var TempApplicationAreaSetup: Record "Application Area Setup" temporary)
    begin
        TempApplicationAreaSetup.Advanced := true;
    end;

    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Application Area Mgmt. Facade",
        'OnGetPremiumExperienceAppAreas', '', false, false)]
    local procedure EnableAdvancedOnPremium(var TempApplicationAreaSetup: Record "Application Area Setup" temporary)
    begin
        TempApplicationAreaSetup.Advanced := true;
    end;
}
```

**Warning**: enabling `Advanced` restores many simplified pages to their Dynamics NAV layout, including duplicated actions across many pages. Microsoft plans to re-tag these controls in a future release.

______________________________________________________________________

## Validation Strategy

`OnValidateApplicationAreas` fires after all `OnGet...ExperienceAppAreas` events, making it the correct place to verify that concurrent extensions have not removed a required area.

- If the missing area controls a **core** feature → `Error()` to stop the tier activation
- If the missing area controls a **secondary** feature → log a warning but allow activation

______________________________________________________________________

## When to Use

- ✅ Extension adds a new functional module (e.g. a Custom Pricing feature) that should be visible only under Essential/Premium
- ✅ Extension needs to check at runtime whether its area is active before running background logic
- ✅ Restoring hidden Dynamics NAV `Advanced` controls for migrated customers
- ❌ Simple single-page extension where `ApplicationArea = All` is sufficient — no registration needed
- ❌ Controls that should always be visible — use `ApplicationArea = All` instead

______________________________________________________________________

## Key Rules

1. **Every control in an extension must have an explicit `ApplicationArea` tag.** Missing tags → invisible controls when any experience tier is active.
1. **Field name spaces are stripped.** `"My Feature Area"` is referenced as `ApplicationArea = MyFeatureArea`.
1. **Extensions do not inherit page-level `ApplicationArea`.** Set it on every added field and action.
1. **Register on the lowest applicable tier.** Tiers are additive — Essential covers Premium automatically.
1. **`OnValidateApplicationAreas` fires after all `OnGet...` events** — use it to detect conflicts, not to enable areas.

______________________________________________________________________

## Related Articles

- [AL_APPLICATION_AREA_PROPERTY.md](AL_APPLICATION_AREA_PROPERTY.md) — property reference: syntax, standard values, inheritance rules
- [AL_LC0020_APPLICATIONAREA_REDUNDANCY.md](AL_LC0020_APPLICATIONAREA_REDUNDANCY.md) — LC0020 linter rule for redundant ApplicationArea tags

## References

- [Extending Application Areas — Microsoft Learn](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-extending-application-areas)
- [ApplicationArea Property — Microsoft Learn](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-applicationarea-property)
