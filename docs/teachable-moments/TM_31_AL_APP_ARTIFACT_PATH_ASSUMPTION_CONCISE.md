# Teachable Moment #31: AL Main-App Artifact Path Assumption Broke Test Compilation (Mar 17, 2026)

**🚨 Problem**: Main app compiled with `MAIN_ERRORS=0`, but test app still failed with missing symbol errors because the refreshed main `.app` was not copied into `Be-Terna Retail.Test\.alpackages`.

**🔍 Root Cause**: Copy logic assumed the artifact was always under `output\` or `.output\`. In this repo run, the compiler emitted the app at project root:\
`Be-Terna Retail\BE-terna_BE-terna Retail_27.0.0.0.app`.

**✅ Solution**: Discover artifact dynamically with fallback order and copy the newest `.app`:

1. `Be-Terna Retail\*.app`
1. `Be-Terna Retail\output\*.app`
1. `Be-Terna Retail\.output\*.app`

**✅ DO's**:

1. Always copy the freshly built main `.app` before compiling test app
1. Use deterministic fallback search for artifact location
1. Print selected artifact path (`COPIED_APP=...`) for traceability
1. Keep explicit error counting (`Select-String "error AL"`)

**❌ DON'Ts**:

1. Don't hardcode a single artifact folder
1. Don't compile test app against stale package cache
1. Don't report success without confirming copy step happened

**📋 Safe Pattern**:

```powershell
$appFile = Get-ChildItem "$gitRoot\Be-Terna Retail\*.app" |
  Sort-Object LastWriteTime -Descending | Select-Object -First 1
if (-not $appFile) { $appFile = Get-ChildItem "$gitRoot\Be-Terna Retail\output\*.app" | Sort-Object LastWriteTime -Descending | Select-Object -First 1 }
if (-not $appFile) { $appFile = Get-ChildItem "$gitRoot\Be-Terna Retail\.output\*.app" | Sort-Object LastWriteTime -Descending | Select-Object -First 1 }
Copy-Item $appFile.FullName "$gitRoot\Be-Terna Retail.Test\.alpackages\" -Force
```

**🔗 Agnostic Pattern**: `.github/Agnostic Instructions/AL_APP_ARTIFACT_DISCOVERY_PATTERN.md`
