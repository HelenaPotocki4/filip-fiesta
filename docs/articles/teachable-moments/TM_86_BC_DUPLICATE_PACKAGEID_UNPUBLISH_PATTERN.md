# TM #86 — BC "Duplicate Package ID" — Unpublish via Docker Before Republishing

**Doc Type**: Teachable Moment
**Tags**: BC, Business Central, AL, publish, duplicate package ID, Docker, NavAdminTool, packageId, republish, forceupgrade, al publishapp
**Date Added**: 2026-06-27

______________________________________________________________________

## What Happened

Tried to publish the test app (27.0.0.0) a second time in the same BC session after fixing a bug
in a private local procedure body. The second publish failed:

```text
A duplicate package ID is detected. Cannot publish an extension with packageId:
'1d9e3997-036a-4a51-bbd3-86f568005441' ... because the same package ID already exists
in a published extension with packageId: '1d9e3997-036a-4a51-bbd3-86f568005441'.
```

The first publish (different binary, 176693 bytes) had succeeded. The second (176744 bytes) failed
even though the file size differed. `--forceupgrade` did not help.

______________________________________________________________________

## Root Cause

BC computes `packageId` from the **public symbol signature** of the extension — the exported
symbols, procedure declarations, and var sections. It does NOT include the IL code (procedure
bodies) in the hash.

| Change type                                | Symbol signature changes?      | New packageId?    |
| ------------------------------------------ | ------------------------------ | ----------------- |
| Add/rename a var in a procedure            | Yes (affects compiled symbols) | ✅ Yes            |
| Add a `var` to a LOCAL procedure           | Yes                            | ✅ Yes            |
| Add a call inside a private procedure body | **No**                         | ❌ Same packageId |

When only IL code changes, every rebuild produces the same packageId. The first publish registers
that packageId on the server. The second publish with the same packageId is rejected — even with
`--forceupgrade` — because `--forceupgrade` only bypasses the version-increment requirement, not
the packageId uniqueness check.

______________________________________________________________________

## Fix — Docker Management Cmdlets

```powershell
# Replace <your-container>, <YourAppName>, <your-server>, and <YourPublisher> with your values.
# Set BC_SERVER_PASSWORD from a secrets manager or environment variable — never hardcode it.

# 1. Uninstall from tenant (skip if not installed)
docker exec <your-container> powershell -Command "
  Import-Module 'C:\Program Files\Microsoft Dynamics NAV\270\Service\NavAdminTool.ps1' -ErrorAction SilentlyContinue;
  Uninstall-NAVApp -ServerInstance BC -Name '<YourAppName>' -Tenant default -ErrorAction SilentlyContinue;
  Unpublish-NAVApp -ServerInstance BC -Name '<YourAppName>' -Tenant default;
  Write-Host 'Done'
"

# 2. Then republish via CLI as normal
BC_SERVER_USERNAME=Admin BC_SERVER_PASSWORD="${BC_SERVER_PASSWORD}" \
  al publishapp "...\<YourPublisher>_<YourAppName>_<version>.app" \
  --server https://<your-server> --serverinstance BC \
  --authentication UserPassword --tenant default \
  --forceupgrade --schemaupdatemode ForceSync
```

Key note: The extension scope is `Tenant` (published to a specific tenant, not globally), so
`Unpublish-NAVApp` requires `-Tenant default`.

______________________________________________________________________

## Diagnostic Steps

1. **Confirm it's a duplicate-packageId issue** — error says "A duplicate package ID is detected"
1. **Check what changed in the build** — if only procedure bodies changed (no new vars, no new
   procedures, no renamed parameters), the packageId will be identical to the previous build
1. **Verify extension state** on server:
   ```powershell
   docker exec <your-container> powershell -Command "
     Import-Module 'C:\Program Files\Microsoft Dynamics NAV\270\Service\NavAdminTool.ps1' -EA SilentlyContinue;
     Get-NAVAppInfo -ServerInstance BC -Name '<YourAppName>' | Format-List Name,Version,PackageId,Scope,Tenant
   "
   ```
1. **Uninstall → Unpublish → Republish** as above

______________________________________________________________________

## When This Happens

- Any fix that only touches private procedure bodies (adding calls, changing logic, adding `if` blocks)
- The first publish in a session always works (no existing registration)
- Second and later publishes of the same version fail if the symbol signature didn't change

______________________________________________________________________

## What Does NOT Help

- `--forceupgrade` — bypasses version check but not packageId uniqueness
- Retrying the publish — BC state doesn't change between retries
- `docker cp` — Hyper-V containers block filesystem operations
- `curl DELETE /BC/dev/apps/{appId}` — 404; dev endpoint has no DELETE

______________________________________________________________________

## Source

June 2026 — second same-version publish rejected after private procedure body change only.
Full reference: `docs/articles/al/AL_BC_DOCKER_PUBLISH_GUIDE.md` — covers `al publishapp` flags including `--tenant default` scope requirement and `--forceupgrade` limitations.

______________________________________________________________________

## Links

- 🔗 Concise: `docs/teachable-moments/TM_86_BC_DUPLICATE_PACKAGEID_UNPUBLISH_PATTERN_CONCISE.md`
