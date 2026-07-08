# AL Language: ALCops Analyzer Compilation Pattern

**Category**: ⭐ Best Practices\
**Doc Type**: AL Language
**Tags**: AL Language, Business Central, ALCops, Analyzers, alc.exe, Compilation, Code Quality, LinterCop, ruleset.json\
**Added**: 2026-05-14

> **For AI agents (Claude Code, GitHub Copilot)**: Use `al_compile` via the AL Language Server MCP
> instead of calling `alc.exe` directly. The MCP tool handles the `ALCops.*` analyzer list and
> `ALCops.Common.dll` ordering for you. See **TM #57** for the canonical invocation, and
> `docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md` for the full tool reference.
> This article documents the `alc.exe` approach for **CI/CD pipelines and non-agent contexts**.

______________________________________________________________________

## What Is ALCops?

[ALCops](https://alcops.dev) is a community-maintained suite of additional analyzers for the AL compiler (`alc.exe`). It extends the built-in CodeCop/AppSourceCop/UICop analyzers with rules covering:

| Analyzer DLL                   | Prefix  | Focus                                                                      |
| ------------------------------ | ------- | -------------------------------------------------------------------------- |
| `ALCops.Common.dll`            | —       | **Shared runtime dependency** — no rules; must be loaded FIRST (see below) |
| `ALCops.LinterCop.dll`         | LC / AC | General AL quality (most rules)                                            |
| `ALCops.ApplicationCop.dll`    | AC      | Application layer patterns                                                 |
| `ALCops.PlatformCop.dll`       | PC      | Platform/runtime correctness                                               |
| `ALCops.DocumentationCop.dll`  | DC      | XML documentation completeness                                             |
| `ALCops.FormattingCop.dll`     | FC      | Code formatting consistency                                                |
| `ALCops.TestAutomationCop.dll` | TA      | Test codeunit quality                                                      |

______________________________________________________________________

## How ALCops Is Installed

ALCops DLLs are **not** standalone — the `arthurvdv.alcops` VS Code extension (v1.3.4+) downloads them from GitHub releases and copies them into the AL Language extension's `bin\Analyzers` folder:

```text
%USERPROFILE%\.vscode\extensions\ms-dynamics-smb.al-<version>\bin\Analyzers\
    ALCops.LinterCop.dll
    ALCops.ApplicationCop.dll
    ALCops.PlatformCop.dll
    ALCops.DocumentationCop.dll
    ALCops.FormattingCop.dll
    ALCops.TestAutomationCop.dll
```

The AL extension version in the folder name changes when VS Code updates it, so **always discover the path dynamically**.

______________________________________________________________________

## `alc.exe` Location

The `alc.exe` compiler ships inside the AL Language VS Code extension at a platform-specific path:

```text
%USERPROFILE%\.vscode\extensions\ms-dynamics-smb.al-<version>\bin\win32\alc.exe
```

This is the **preferred** location because it stays in sync with your VS Code AL version automatically.
A repo-bundled copy (`.github\Compiler\alc.exe`) serves as fallback for offline/CI use.

> **Discovery**: the same `ms-dynamics-smb.al-*` folder hosts both `alc.exe` (`bin\win32\`) and
> ALCops DLLs (`bin\Analyzers\`) — one extension lookup gives you everything.

______________________________________________________________________

## Standard Compilation Setup

Include this block at the top of every compilation script:

```powershell
$gitRoot = (git rev-parse --show-toplevel).Replace('/', '\')
$ruleset = "$gitRoot\ruleset.json"

# Discover the AL Language extension folder (provides alc.exe AND ALCops DLLs)
$alExt = Get-ChildItem "$env:USERPROFILE\.vscode\extensions" -Directory |
    Where-Object { $_.Name -match "^ms-dynamics-smb\.al-" } |
    Sort-Object Name -Descending | Select-Object -First 1

# alc.exe: prefer extension copy (auto-updates with VS Code), fallback to repo-bundled
$compiler = if ($alExt) { "$($alExt.FullName)\bin\win32\alc.exe" } else { $null }
if (-not $compiler -or -not (Test-Path $compiler)) {
    $compiler = "$gitRoot\.github\Compiler\alc.exe"
    Write-Host "ℹ️  Using repo-bundled alc.exe"
} else {
    Write-Host "alc.exe: $($alExt.Name)"
}

# ALCops DLLs — also in the AL Language extension (bundled by arthurvdv.alcops)
$analyzersDir = if ($alExt) { Join-Path $alExt.FullName "bin\Analyzers" } else { $null }

# Build analyzer flags (fails gracefully if not installed)
$analyzerFlags = @()
if ($analyzersDir -and (Test-Path "$analyzersDir\ALCops.Common.dll")) {
    $analyzerFlags = @(
        "/analyzer:$analyzersDir\ALCops.Common.dll",        # MUST be first — shared runtime dependency
        "/analyzer:$analyzersDir\ALCops.LinterCop.dll",
        "/analyzer:$analyzersDir\ALCops.ApplicationCop.dll",
        "/analyzer:$analyzersDir\ALCops.PlatformCop.dll",
        "/analyzer:$analyzersDir\ALCops.DocumentationCop.dll",
        "/analyzer:$analyzersDir\ALCops.FormattingCop.dll",
        "/analyzer:$analyzersDir\ALCops.TestAutomationCop.dll"
    )
    Write-Host "ALCops: $analyzersDir"
} else {
    Write-Host "⚠️  ALCops DLLs not found. Compiling without them."
}
```

Then invoke the compiler:

```powershell
$output = & $compiler /project:"<path>" /packagecachepath:"<path>" /ruleset:"$ruleset" @analyzerFlags 2>&1
```

______________________________________________________________________

## ruleset.json

The repo root contains `ruleset.json` which controls severity for each rule:

- `"action": "Error"` — fails the build
- `"action": "Warning"` — emits warning
- `"action": "None"` — suppresses the rule
- `"action": "Info"` — informational only

### Known Issue — LC0053 Typo

Line 336 of the current `ruleset.json` has a trailing dot:

```json
{ "id": "LC0053.", "action": "None" }
```

This rule will never match. It should be `"LC0053"`. Low priority (it just means LC0053 won't be suppressed, but it doesn't cause a build failure).

### Old vs New Rule ID Mapping

ALCops reorganized its rules in newer versions. The current `ruleset.json` uses old `LC` IDs. When ALCops is updated beyond v0.6.x, some old IDs may stop firing and new IDs may need adding:

| Old ID                        | New ID                             | Analyzer         |
| ----------------------------- | ---------------------------------- | ---------------- |
| LC0001 (FlowField editable)   | PC0001                             | PlatformCop      |
| LC0002 (Commit needs comment) | DC0001                             | DocumentationCop |
| LC0005 (identifier casing)    | FC0002                             | FormattingCop    |
| LC0006 (procedure too long)   | AC0001                             | ApplicationCop   |
| (many others)                 | AC0002–AC0032, PC0002–PC0034, etc. | various          |

______________________________________________________________________

## Checking the Installed ALCops Version

```powershell
$dll = Get-ChildItem "$env:USERPROFILE\.vscode\extensions" -Recurse -Filter "ALCops.LinterCop.dll" |
    Select-Object -First 1
if ($dll) {
    [System.Diagnostics.FileVersionInfo]::GetVersionInfo($dll.FullName).FileVersion
} else {
    Write-Host "ALCops not installed"
}
```

Check latest on GitHub: `https://github.com/ALCops/Analyzers/releases/latest`

## Updating ALCops

1. Open VS Code
1. Command Palette (`Ctrl+Shift+P`) → **ALCops: Check for Updates** or **ALCops: Install**
1. After update, the new DLLs are automatically at the same path — no script changes needed

______________________________________________________________________

## Rule Documentation

Full rule reference: **https://alcops.dev/docs/analyzers/**

- LinterCop (LC/AC rules): https://alcops.dev/docs/analyzers/lintercop/
- ApplicationCop (AC rules): https://alcops.dev/docs/analyzers/applicationcop/
- PlatformCop (PC rules): https://alcops.dev/docs/analyzers/platformcop/
- DocumentationCop (DC rules): https://alcops.dev/docs/analyzers/documentationcop/
- FormattingCop (FC rules): https://alcops.dev/docs/analyzers/formattingcop/
- TestAutomationCop (TA rules): https://alcops.dev/docs/analyzers/testautomationcop/

______________________________________________________________________

## ⚠️ ALCops.Common.dll — Hidden Shared Dependency (CRITICAL)

### What It Is

`ALCops.Common.dll` contains **no rules**. It is a shared runtime library that all other ALCops DLLs depend on at load time. It must be passed as the **first** `/analyzer:` flag to `alc.exe`.

### Symptom Without It

Every other ALCops DLL throws `AD0001` immediately on load:

```text
error AD0001: Analyzer 'ALCops.LinterCop.SomeAnalyzer' threw an exception of type
'System.IO.FileNotFoundException' with message
'Could not load file or assembly 'ALCops.Common, Version=0.6.1.0, ...'
```

Result: **68+ AD0001 crashes, zero ALCops rules ever run.** No rule diagnostics are emitted — compilation appears to succeed but all code quality checks are silently skipped.

### Root Cause

The .NET runtime uses an isolated `AssemblyLoadContext` for each Roslyn analyzer plugin. When `alc.exe` loads `ALCops.LinterCop.dll`, the context probes for `ALCops.Common.dll` starting from the `alc.exe` app base directory — not from the DLL's own folder. Since `Common.dll` lives next to the other ALCops DLLs (in `bin\Analyzers\`), it is not found unless it is explicitly passed as an `/analyzer:` argument itself.

### Why VS Code Always Worked

`Be-Terna Retail\.vscode\settings.json` lists `${analyzerFolder}ALCops.Common.dll` explicitly as the first entry in `al.codeAnalyzers`. VS Code has always been correct; only the CLI scripts were missing it.

### Fix

Pass `ALCops.Common.dll` as the very first `/analyzer:` flag (see Standard Compilation Setup above).

**Note**: `/assemblyprobingpaths:` does NOT fix this. That flag applies to AL code's own .NET references, not to analyzer plugin dependencies loaded via `AssemblyLoadContext`.
