# AL Language: Package Cache Structure & Compilation Guide

**Doc Type**: AL Language

> **For AI agents (Claude Code, GitHub Copilot)**: Use `al_downloadsymbols` (AL Language Server
> MCP) to populate `.alpackages`, then `al_compile` or `al_build` to compile. The MCP handles
> package cache paths automatically. See `docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md`.
> The `alc.exe` examples in this guide are for **CI/CD pipelines and manual compilation**.

## Overview

This guide documents the **multi-app .alpackages folder structure** for Business Central AL Language projects. This pattern applies to ANY BC project with multiple apps (main app, test app, additional extensions).

## Problem

When compiling AL projects with multiple apps, you may encounter:

- ❌ **Error AL1022**: "Package not found in cache folders"
- ❌ Confusion about which `.alpackages` folder to use
- ❌ Wrong `/packagecachepath` parameter in compilation commands

## Solution: Per-App Package Cache

**Each AL app (each app.json) has its own `.alpackages` folder.**

### Typical Multi-App Structure

```text
YourProject/
├── .alpackages/                      # Root (often empty - not used)
├── MainApp/
│   ├── app.json                      # Main app manifest
│   └── .alpackages/                  # Main app packages
│       ├── Microsoft_Application_XX.0.0.0.app
│       ├── Microsoft_System_1.0.0.0.app
│       └── ... (dependencies from app.json)
├── TestApp/
│   ├── app.json                      # Test app manifest
│   └── .alpackages/                  # Test app packages (includes test libs)
│       ├── Microsoft_Application_XX.0.0.0.app
│       ├── Microsoft_System_1.0.0.0.app
│       ├── Microsoft_Test_XX.0.0.0.app
│       ├── MainApp_XX.0.0.0.app      # Reference to main app
│       └── ... (all test dependencies)
└── AdditionalApp/
    ├── app.json
    └── .alpackages/                  # Additional app packages
```

## Compilation Commands

### Default Behavior (Recommended)

The AL Compiler automatically looks for `.alpackages` **in the same directory as app.json**:

```bash
# Compile from app directory (packages in ./alpackages)
cd MainApp
alc.exe /project:"."
```

### Explicit Package Cache Path

If packages are in a different location:

```bash
# From app directory
cd MainApp
alc.exe /project:"." /packagecachepath:".alpackages"

# From repository root
alc.exe /project:"MainApp" /packagecachepath:"MainApp\.alpackages"
```

### Multi-App Compilation Script

```bash
# Compile all apps in order
# 1. Main app first
alc.exe /project:"MainApp" /packagecachepath:"MainApp\.alpackages"

# 2. Test app (depends on main app)
alc.exe /project:"TestApp" /packagecachepath:"TestApp\.alpackages"

# 3. Additional app (if any)
alc.exe /project:"AdditionalApp" /packagecachepath:"AdditionalApp\.alpackages"
```

## Package Cache Configuration

### Option 1: Default (No Configuration)

```text
MainApp/
├── app.json
└── .alpackages/       # Automatically detected
```

### Option 2: VS Code Workspace Settings

```json
// .code-workspace file
{
  "folders": [
    { "path": "MainApp" },
    { "path": "TestApp" }
  ],
  "settings": {
    "al.packageCachePath": "${workspaceFolder}/.alpackages"
  }
}
```

### Option 3: Per-App VS Code Settings

```json
// MainApp/.vscode/settings.json
{
  "al.packageCachePath": "${workspaceFolder}/.alpackages"
}

// TestApp/.vscode/settings.json
{
  "al.packageCachePath": "${workspaceFolder}/.alpackages"
}
```

## Finding & Verifying Packages

### PowerShell: Find All .alpackages Folders

```powershell
# Search entire repository
Get-ChildItem -Path . -Directory -Filter ".alpackages" -Recurse | 
  Select-Object FullName

# Check which folders have packages
Get-ChildItem -Path . -Directory -Filter ".alpackages" -Recurse | 
  ForEach-Object {
    $count = (Get-ChildItem -Path $_.FullName -File | Measure-Object).Count
    [PSCustomObject]@{
      Path = $_.FullName
      Files = $count
    }
  }
```

### Bash: Find All .alpackages Folders

```bash
# Search entire repository
find . -type d -name ".alpackages"

# Check which folders have packages
find . -type d -name ".alpackages" -exec sh -c 'echo "$1: $(ls -1 "$1" | wc -l) files"' _ {} \;
```

## Common Issues & Solutions

### ❌ Error AL1022: Package Not Found

**Symptom**:

```text
error AL1022: A package with publisher 'Microsoft', name 'Application', 
and a version compatible with 'XX.0.0.0' could not be found in the package 
cache folders: C:\...\SomeWrongPath\.alpackages
```

**Causes & Fixes**:

| Cause                      | Fix                                                            |
| -------------------------- | -------------------------------------------------------------- |
| Wrong `/packagecachepath`  | Use correct path: `".alpackages"` or `"MainApp\.alpackages"`   |
| Empty `.alpackages` folder | Open project in VS Code with AL extension to download packages |
| Packages not downloaded    | Run `Ctrl+Shift+P` → "AL: Download Symbols" in VS Code         |
| Wrong working directory    | Navigate to app folder: `cd MainApp` before running `alc.exe`  |

### ❌ Empty .alpackages Folder

**Fix**: Open project in VS Code with AL Language extension installed. It will automatically download dependencies listed in `app.json`.

**Manual download**:

1. Open VS Code
1. Open the app folder (where app.json is)
1. Press `Ctrl+Shift+P`
1. Run command: **"AL: Download Symbols"**
1. Wait for download to complete
1. Check `.alpackages` folder now has files

### ❌ Test App Can't Find Main App

**Symptom**: Test app compilation fails, can't find main app reference.

**Fix**:

1. Compile main app first (generates .app file)
1. Ensure test app's `app.json` references main app in `dependencies`:
   ```json
   "dependencies": [
     {
       "id": "main-app-guid-here",
       "name": "Main App Name",
       "publisher": "Your Publisher",
       "version": "1.0.0.0"
     }
   ]
   ```
1. Test app's `.alpackages` should contain `MainApp_X.X.X.X.app` after symbol download

## Package Types

| Package                              | Description            | Where Used                |
| ------------------------------------ | ---------------------- | ------------------------- |
| `Microsoft_Application_XX.0.0.0.app` | Base BC Application    | All apps                  |
| `Microsoft_System_1.0.0.0.app`       | System Application     | All apps                  |
| `Microsoft_Test_XX.0.0.0.app`        | Test Framework         | Test apps only            |
| `YourMainApp_XX.0.0.0.app`           | Your compiled main app | Test apps, dependent apps |

## Best Practices

1. ✅ **One `.alpackages` per app** - Don't share package folders
1. ✅ **Use default location** - Put `.alpackages` next to `app.json`
1. ✅ **Let VS Code manage packages** - Use "Download Symbols" command
1. ✅ **Add to .gitignore** - Don't commit `.alpackages` folders
1. ✅ **Compile in order** - Main app → Test app → Dependent apps
1. ❌ **Don't use root `.alpackages`** - Per-app folders are clearer

## .gitignore Pattern

```gitignore
# AL Package Cache
**/.alpackages/
.alpackages/
*.app
```

## Verification Checklist

Before compiling, verify:

- [ ] `.alpackages` folder exists in app directory
- [ ] `.alpackages` contains files (not empty)
- [ ] `app.json` dependencies match installed packages
- [ ] Compilation command uses correct `/packagecachepath`
- [ ] Working directory is correct (cd to app folder)
- [ ] Main app compiled before test app (for dependencies)

## Example: Real Project Structure

```text
BE-terna-Retail/                      # Repository root
├── .alpackages/                      # ❌ Empty (not used)
├── Be-Terna Retail/                  # Main app
│   ├── app.json                      # Main app manifest
│   ├── src/                          # Source code
│   └── .alpackages/                  # ✅ Main app packages (5 files)
│       ├── Microsoft_Application_27.0.0.0.app
│       ├── Microsoft_System_1.0.0.0.app
│       └── ...
├── Be-Terna Retail.Test/             # Test app
│   ├── app.json                      # Test app manifest
│   ├── test/                         # Test code
│   └── .alpackages/                  # ✅ Test app packages (12 files)
│       ├── Microsoft_Application_27.0.0.0.app
│       ├── Microsoft_System_1.0.0.0.app
│       ├── Microsoft_Test_27.0.0.0.app
│       ├── BE-terna Retail_27.0.0.0.app  # Main app reference
│       └── ...
└── copilot-win32-x64/
    └── .alpackages/                  # ❌ Empty (not used)
```

## PowerShell Script: Compile All Apps

```powershell
# compile-all-apps.ps1
$ErrorActionPreference = "Stop"

Write-Host "=== Compiling AL Apps ===" -ForegroundColor Cyan

# 1. Compile Main App
Write-Host "`n[1/2] Compiling Main App..." -ForegroundColor Yellow
Set-Location "MainApp"
& "path\to\alc.exe" /project:"." /packagecachepath:".alpackages"
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Main App compilation failed!" -ForegroundColor Red
    exit 1
}
Write-Host "✅ Main App compiled successfully" -ForegroundColor Green
Set-Location ..

# 2. Compile Test App
Write-Host "`n[2/2] Compiling Test App..." -ForegroundColor Yellow
Set-Location "TestApp"
& "path\to\alc.exe" /project:"." /packagecachepath:".alpackages"
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Test App compilation failed!" -ForegroundColor Red
    exit 1
}
Write-Host "✅ Test App compiled successfully" -ForegroundColor Green
Set-Location ..

Write-Host "`n✅ All apps compiled successfully!" -ForegroundColor Green
```

## Additional Resources

- [Microsoft AL Development Documentation](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/)
- [AL Language Extension for VS Code](https://marketplace.visualstudio.com/items?itemName=ms-dynamics-smb.al)
- [AL Compiler Reference](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-al-compiler)

______________________________________________________________________

**Last Updated**: February 6, 2026\
**Applies To**: Business Central AL Language (BC 14.0+, tested on BC 27.0)\
**Status**: Production-Ready Pattern
