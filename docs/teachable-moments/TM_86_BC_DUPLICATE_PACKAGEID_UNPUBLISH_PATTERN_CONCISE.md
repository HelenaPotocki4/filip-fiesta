# TM #86 — BC "Duplicate Package ID" — Unpublish via Docker Before Republishing (Concise)

**Doc Type**: Teachable Moment
**Tags**: BC, Business Central, AL, publish, duplicate package ID, Docker, NavAdminTool, packageId, republish, forceupgrade, al publishapp
**Date Added**: 2026-06-27

## What Happened

A second same-version publish failed with "A duplicate package ID is detected" after fixing only
a private procedure body. `--forceupgrade` did not help.

## Root Cause

BC computes `packageId` from the **public symbol signature** only — not IL code (procedure
bodies). Changing only a procedure body produces the same `packageId` as the first publish.
The server rejects it as a duplicate regardless of `--forceupgrade`.

## Fix

Uninstall and unpublish the existing extension via Docker, then republish:

```powershell
# Replace <your-container> and <YourAppName> with your values.
docker exec <your-container> powershell -Command "
  Import-Module 'C:\Program Files\Microsoft Dynamics NAV\270\Service\NavAdminTool.ps1' -EA SilentlyContinue;
  Uninstall-NAVApp -ServerInstance BC -Name '<YourAppName>' -Tenant default -EA SilentlyContinue;
  Unpublish-NAVApp -ServerInstance BC -Name '<YourAppName>' -Tenant default;
  Write-Host 'Done'
"
# Then republish normally with al publishapp
```

`-Tenant default` is required when the extension scope is `Tenant`.

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_86_BC_DUPLICATE_PACKAGEID_UNPUBLISH_PATTERN.md`
