# Build Script Hang: Fresh Venv on Windows

**Category**: Workaround
**Tags**: build, venv, PyQt6, Windows, antivirus, pip, PyInstaller

______________________________________________________________________

## Problem

Running `build_sandbox.ps1` without `-KeepVenv` hangs for 5–20+ minutes with no output. The last visible lines are:

```
>> Creating fresh build venv
Removed 1 of 45 files [4,8 KB of 5,0 ...
```

Then nothing — the script appears stuck indefinitely.

______________________________________________________________________

## Root Cause

Two compounding issues:

### 1. Slow venv deletion on Windows

`Remove-Item -Recurse -Force .build-venv` must delete thousands of files (PyQt6 alone has hundreds of DLLs and `.pyd` files). Windows Defender / antivirus scans each file during deletion, making this take **several minutes** instead of seconds.

### 2. Silent pip installs show no progress

Lines 202–206 in `build_sandbox.ps1` use `--quiet`:

```powershell
& $VenvPython -m pip install -r requirements.txt --quiet
& $VenvPython -m pip install pyinstaller --quiet
```

PyQt6 alone is ~130 MB. With `--quiet`, there is **zero output** during download and install — the terminal looks frozen even when pip is working normally.

Combined effect: delete takes 3–5 min + pip download/install takes 3–5 min = 10+ minutes of silence that looks like a hang.

______________________________________________________________________

## Fix: Use `-KeepVenv` for Repeat Builds

```powershell
.\build-config\build_sandbox.ps1 -KeepVenv
```

This skips the delete+recreate entirely and reuses the existing `.build-venv`. Build time drops to ~2–3 minutes (PyInstaller only).

**When `-KeepVenv` is safe to use** (i.e., most of the time):

- Dependencies haven't changed (`requirements.txt` unchanged)
- Previous build produced a working sandbox
- Doing a re-build after code changes only

**When to do a fresh venv (skip `-KeepVenv`)**:

- `requirements.txt` was modified (new/updated packages)
- Suspected corrupted venv (import errors, DLL load failures)
- First build on a new machine

______________________________________________________________________

## Verify Build Completion

Never assume the shell status means the build is running. Always check EXE timestamps:

```powershell
Get-ChildItem "dist\" -Recurse -Filter "*.exe" | Select-Object FullName, LastWriteTime
```

If timestamps are recent → build finished. If old → build is still running or failed.

______________________________________________________________________

## Notes

- Max legitimate build time (fresh venv + all 3 EXEs): ~10–15 min
- Max legitimate build time with `-KeepVenv`: ~2–5 min
- If running > 15 min → genuinely stuck → kill and retry with `-KeepVenv`
- Script is at `build-config\build_sandbox.ps1` (NOT project root)
