# Pattern: Build Completion — Check File Timestamp, Not Shell Output

## Category

Best Practice | AI Agent Behaviour

## Problem

After triggering a build (e.g., PyInstaller, npm run build, dotnet publish), the AI agent
repeatedly called `read_powershell` assuming the shell was still running, when the build had
already completed. This wasted time and caused confusion.

## Root Cause

Shell output polling is unreliable. A background shell can appear to still be running even
when the underlying process finished. The output EXE (or any build artefact) timestamp is
the ground truth.

## Solution

After triggering any build, verify completion by checking the output file's `LastWriteTime`:

```powershell
# PowerShell
Get-Item "dist\my-app\my-app.exe" | Select-Object Name, LastWriteTime, Length
```

```bash
# Unix/macOS
ls -la dist/my-app/my-app
```

If the timestamp is **after** the build was triggered, the build is done. Do not poll the
shell further.

## Rule (apply universally)

> After triggering a build, check the output artefact timestamp.
> Never assume the shell is still running — check the file.

## Typical build times (BE-Retail sandbox, as reference)

- BOS Demo HR GUI package: ~2 minutes
- API service (smaller codebase): faster
- POS EXEs: similar to BOS

## When This Applies

- Any PyInstaller build (`dist\*\*.exe`)
- Any compiled output (`.dll`, `.jar`, `.app`, binary)
- Any bundled package (`.zip`, `.nupkg`, `.whl`)
- Any transpiled output (`dist/`, `build/`, `out/`)

## Anti-Pattern

```
// ❌ WRONG
await read_powershell(shellId, delay=30)  // polling shell repeatedly
await read_powershell(shellId, delay=30)  // assuming still running
```

```
// ✅ CORRECT
trigger_build()
// ... do other work ...
check_file_timestamp("dist/my-app.exe")  // ground truth
```

## Notes

- This pattern is language- and platform-agnostic.
- The same applies to test result files, report outputs, and generated artefacts.
