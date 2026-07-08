# AL App Artifact Discovery Pattern

## Problem

AL compilation succeeds, but downstream steps (like test-app compilation) fail because automation cannot find and copy the refreshed main `.app` artifact.

Common assumption: artifact is always in `output\` (or `.output\`).\
Reality: depending on tooling/setup, artifact may be emitted in project root.

## Why It Happens

- Different AL build flows emit artifacts to different folders
- Scripts hardcode one expected path
- Test app package cache (`.alpackages`) then keeps stale main app symbols

## Solution

Use fallback artifact discovery and copy the newest `.app` into the dependent package cache.

### Recommended Search Order

1. `<project>\*.app`
1. `<project>\output\*.app`
1. `<project>\.output\*.app`

### PowerShell Pattern

```powershell
$appFile = Get-ChildItem "$gitRoot\Be-Terna Retail\*.app" -ErrorAction SilentlyContinue |
  Sort-Object LastWriteTime -Descending | Select-Object -First 1
if (-not $appFile) {
  $appFile = Get-ChildItem "$gitRoot\Be-Terna Retail\output\*.app" -ErrorAction SilentlyContinue |
    Sort-Object LastWriteTime -Descending | Select-Object -First 1
}
if (-not $appFile) {
  $appFile = Get-ChildItem "$gitRoot\Be-Terna Retail\.output\*.app" -ErrorAction SilentlyContinue |
    Sort-Object LastWriteTime -Descending | Select-Object -First 1
}
if (-not $appFile) {
  throw "Main app artifact not found."
}
Copy-Item $appFile.FullName "$gitRoot\Be-Terna Retail.Test\.alpackages\" -Force
Write-Host "COPIED_APP=$($appFile.FullName)"
```

## Validation Checklist

- `MAIN_ERRORS=0` and `TEST_ERRORS=0` reported explicitly
- Copy step prints selected artifact path
- Dependent app compiles after copy

## Related

- `AL_PACKAGE_CACHE_STRUCTURE.md`
- `TM_31_AL_APP_ARTIFACT_PATH_ASSUMPTION_CONCISE.md`
