# AL Language: Custom ApplicationArea Tag — Extension Pattern

## Overview

Extending BC's ApplicationArea system to add your own show/hide tags requires three coordinated
parts. A mismatch in any one part causes silent failure — the feature compiles but the
control is always hidden (or always visible).

______________________________________________________________________

## 🔴 Critical: Tag Naming Rules

**ApplicationArea tag names must contain ONLY: `A-Z a-z 0-9`**

- ❌ No hyphens: `RetailAnalytics-RetBET` → **INVALID**
- ❌ No spaces in the tag (spaces in field name are stripped, but hyphen is kept)
- ✅ Only alphanumeric: `RetailAnalyticsRetBET` → **VALID**

**How the tag is derived**: BC strips spaces from the tableextension field name to produce
the tag name. The field name `"Retail Analytics RetBET"` → tag `RetailAnalyticsRetBET`.

> ⚠️ If the field name contains a hyphen (e.g., `"Retail Analytics-RetBET"`), the tag becomes
> `RetailAnalytics-RetBET` which is **invalid** — the platform silently ignores it.

**Document this in your tableextension field as a comment:**

```al
field(X; "Retail Analytics RetBET"; Boolean)
{
    // DO NOT ADD '-' before 'RetBET'.
    // ApplicationArea tag can only contain Aa-Zz, 0-9.
    // "Retail Analytics RetBET" → tag: RetailAnalyticsRetBET ✅
    // "Retail Analytics-RetBET" → tag: RetailAnalytics-RetBET ❌ (silently ignored)
    DataClassification = SystemMetadata;
}
```

______________________________________________________________________

## Three-Part Registration

### Part 1: TableExtension — Register the Field on `Application Area Setup`

```al
tableextension 90021 "App Area Setup Ext.-RetBET" extends "Application Area Setup"
{
    fields
    {
        field(50000; "Retail Analytics RetBET"; Boolean)
        {
            // DO NOT ADD '-' before 'RetBET' — tag only allows Aa-Zz, 0-9
            DataClassification = SystemMetadata;
        }
    }
}
```

### Part 2: Codeunit — Subscribe to `OnGetXxxAppAreas` Events

Wire your Boolean source (e.g., a Setup table field) to the ApplicationArea Setup field.

```al
codeunit 90175 "Retail App Area Mgt.-RetBET"
{
    // ✅ Identifier form — NEVER quoted string (quoted = silently never fires)
    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Application Area Mgmt.", OnGetBasicExperienceAppAreas, '', false, false)]
    local procedure OnGetBasicExperienceAppAreas(var TempApplicationAreaSetup: Record "Application Area Setup")
    begin
        SetRetailAnalyticsArea(TempApplicationAreaSetup);
    end;

    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Application Area Mgmt.", OnGetEssentialExperienceAppAreas, '', false, false)]
    local procedure OnGetEssentialExperienceAppAreas(var TempApplicationAreaSetup: Record "Application Area Setup")
    begin
        SetRetailAnalyticsArea(TempApplicationAreaSetup);
    end;

    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Application Area Mgmt.", OnGetPremiumExperienceAppAreas, '', false, false)]
    local procedure OnGetPremiumExperienceAppAreas(var TempApplicationAreaSetup: Record "Application Area Setup")
    begin
        SetRetailAnalyticsArea(TempApplicationAreaSetup);
    end;

    local procedure SetRetailAnalyticsArea(var TempApplicationAreaSetup: Record "Application Area Setup")
    var
        RetailSetup: Record "Retail Setup-RetBET";
    begin
        if RetailSetup.Get() then
            // Write to the EXACT same field name registered in the tableextension
            TempApplicationAreaSetup."Retail Analytics RetBET" := RetailSetup."Show Analytics on Role Center";
    end;
}
```

### Part 3: Page — Reference the Tag on Controls

```al
// The tag = field name with spaces removed (never hyphen)
// "Retail Analytics RetBET" → ApplicationArea = RetailAnalyticsRetBET

action(AnalyticsDashboard)
{
    ApplicationArea = RetailAnalyticsRetBET;  // ✅ matches tag from field name
    RunObject = page "Retail Analytics Dashboard-RetBET";
}
```

______________________________________________________________________

## Common Silent Failures

| Root Cause                                                 | Symptom                                                     | Fix                                               |
| ---------------------------------------------------------- | ----------------------------------------------------------- | ------------------------------------------------- |
| String literal event name `'OnGetBasicExperienceAppAreas'` | Subscriber never fires, area always off                     | Use identifier: `OnGetBasicExperienceAppAreas`    |
| Hyphen in field name `"Retail Analytics-RetBET"`           | Tag `RetailAnalytics-RetBET` invalid, control always hidden | Rename field: `"Retail Analytics RetBET"` (space) |
| Page uses wrong tag `RetailAnalytics`                      | Control always hidden even when setup = true                | Match tag exactly: `RetailAnalyticsRetBET`        |
| Writing to wrong field in codeunit                         | Setup flag ignored                                          | Verify field name matches tableextension exactly  |

______________________________________________________________________

## Debugging Checklist

If `ApplicationArea = MyCustomTag` control is always hidden:

1. ☐ Open `Application Area Setup` table — does your field exist?
1. ☐ Is the field name free of hyphens before the vendor suffix?
1. ☐ Does the page tag exactly match the field name with spaces stripped?
1. ☐ Are your `[EventSubscriber]` attributes using identifier form (not quoted string)?
1. ☐ Does your codeunit write to the SAME field name declared in the tableextension?
1. ☐ Is the subscriber codeunit in the same app and loaded? (Check permissions)

______________________________________________________________________

## References

- [Extending Application Areas](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-extending-application-areas)
- [ApplicationArea Property](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/properties/devenv-applicationarea-property)
