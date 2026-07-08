# AL Upgrade Codeunit — Data Migration Pattern

## When to Use

When an AL extension **removes fields** from a table extension (e.g., moving fields to a dedicated table),
you MUST write an upgrade codeunit to migrate existing data BEFORE the fields are dropped from the schema.
Without it, existing field data is silently lost on upgrade.

## Upgrade Codeunit Skeleton

```al
codeunit 9XXXX "My Data Migration-XXXX"
{
    Subtype = Upgrade;
    Access = Internal;

    trigger OnUpgradePerCompany()
    var
        UpgradeTag: Codeunit "Upgrade Tag";
    begin
        if UpgradeTag.HasUpgradeTag(GetMyMigrationTag()) then
            exit;
        RunMigration();
        UpgradeTag.SetUpgradeTag(GetMyMigrationTag());
    end;

    local procedure RunMigration()
    begin
        // ... migration logic
    end;

    local procedure GetMyMigrationTag(): Code[250]
    begin
        exit('YourApp-MigrationDescription-YYYYMMDD');  // Globally unique
    end;
}
```

**`OnUpgradePerCompany`** = runs once per company during upgrade (most common).
**`OnUpgradePerDatabase`** = runs once for the whole database (use for global/shared data).

## Accessing Removed Fields via RecordRef / FieldRef

When fields are no longer declared in AL (removed from tableextension), access them by **field ID**:

```al
local procedure RunMigration()
var
    SourceRef: RecordRef;
    FieldRef1: FieldRef;
    BoolFieldRef: FieldRef;
    GuidFieldRef: FieldRef;
    TextValue: Code[20];
    BoolValue: Boolean;
    GuidValue: Guid;
begin
    SourceRef.Open(Database::"Source Table");

    // CRITICAL: Check if old fields still exist before accessing
    if not SourceRef.FieldExist(90077) then begin
        SourceRef.Close();
        exit;
    end;

    if SourceRef.FindSet() then
        repeat
            FieldRef1 := SourceRef.Field(90077);          // Code field
            BoolFieldRef := SourceRef.Field(90080);       // Boolean field
            GuidFieldRef := SourceRef.Field(90081);       // Guid field

            // Extract values — FieldRef.Value returns Variant, cast explicitly:
            TextValue := CopyStr(Format(FieldRef1.Value), 1, 20);  // Code/Text fields
            BoolValue := BoolFieldRef.Value;                        // Boolean
            GuidValue := GuidFieldRef.Value;                        // Guid

            // ... use values to create/update target records
        until SourceRef.Next() = 0;

    SourceRef.Close();
end;
```

**Key rules:**

- Always call `FieldExist(FieldNo)` before accessing — if extension was never deployed, fields won't exist.
- `CopyStr(Format(FieldRef.Value), 1, N)` for Code/Text fields (Variant → Text → Code).
- Direct assignment works for Boolean and Guid: `BoolVar := BoolFieldRef.Value`.

## Bypassing NotBlank / Validation During Migration

If the target table has `NotBlank = true` on a required field that you cannot fill during migration:

```al
// ❌ WRONG — triggers OnInsert + field validation, fails on NotBlank
TargetRecord.Insert(true);

// ✅ CORRECT — bypasses triggers and NotBlank for data migration
TargetRecord.Insert(false);  // RunTrigger = false
TargetRecord.Modify(false);
```

`NotBlank = true` is enforced by the UI and `OnValidate` trigger — NOT by `Insert(false)` at the platform level.
Always add a comment explaining why `false` is used.

## Upgrade Tag Best Practices

```al
// Format: 'AppName-MigrationName-YYYYMMDD'
// Must be globally unique (include your app name prefix)
exit('BET-Retail-MigrateUserSetupToFiscOperator-20260228');
```

The `Upgrade Tag` codeunit (part of System Application) prevents the migration from running more than once.
**Always check HasUpgradeTag FIRST, SetUpgradeTag LAST** (after migration succeeds).

## Checklist Before Shipping an Upgrade Codeunit

- [ ] `FieldExist()` guard in place (no runtime error on clean install)
- [ ] Upgrade tag prevents re-run
- [ ] `Insert(false)` / `Modify(false)` for records with mandatory fields that can't be populated
- [ ] Migration handles empty/null values gracefully (don't create target records with no data)
- [ ] Code reviewed for the case where the target record ALREADY exists (update, don't duplicate)
- [ ] Comment explains admin action required after upgrade (e.g., "fill in Operator Tax No.")

## What NOT to Do

```al
// ❌ No upgrade tag — runs on EVERY upgrade (inserts duplicates, overwrites data)
trigger OnUpgradePerCompany()
begin
    RunMigration();  // No HasUpgradeTag check!
end;

// ❌ No FieldExist guard — crashes on environments where old fields were never deployed
SourceRef.Field(90077);  // Runtime error if field doesn't exist

// ❌ No null check — creates target records with all-blank fields (noise data)
SourceRef.FindSet();
repeat
    TargetRecord.Insert(false);  // Creates empty records even when source had no retail data
until SourceRef.Next() = 0;
```

## Related Patterns

- `AL_PERFORMANCE_SETLOADFIELDS_PATTERNS.md` — use `SetLoadFields` on the target record reads
- `AL_READISOLATION_PATTERN.md` — consider `UpdLock` if migration competes with live transactions
