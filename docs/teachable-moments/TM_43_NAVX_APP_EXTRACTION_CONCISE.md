# TM #43: AL .app Files Are NAVX Format — Strip Header Before Unzipping (Mar 23, 2026)

**Problem**: Tried to extract Microsoft Base App `.app` file with `Expand-Archive` / `ZipFile.ExtractToDirectory` — failed with "Number of entries expected in End Of Central Directory does not correspond to number of entries in Central Directory."\
**Root Cause**: AL `.app` files are **NAVX format**, not plain ZIP. They have a **40-byte binary header** (`NAVX...`) before the ZIP payload. Standard ZIP tools fail because they read the header as corrupt ZIP data.\
**Solution**: Read file as bytes, **skip first 40 bytes**, write remainder as `.zip`, then extract normally.

## The Pattern

```powershell
Add-Type -AssemblyName System.IO.Compression.FileSystem

$appFile = "path\to\Microsoft_Base Application_27.0.38460.39927.app"
$outDir  = "Base App\Microsoft_Base Application_27.0.38460.39927"

# Skip 40-byte NAVX header → treat rest as ZIP
$bytes   = [System.IO.File]::ReadAllBytes($appFile)
$zipBytes = $bytes[40..($bytes.Length - 1)]
$tmpZip  = "$env:TEMP\navx_tmp.zip"
[System.IO.File]::WriteAllBytes($tmpZip, $zipBytes)

New-Item -ItemType Directory -Path $outDir -Force | Out-Null
[System.IO.Compression.ZipFile]::ExtractToDirectory($tmpZip, $outDir)
Remove-Item $tmpZip
```

## Verification

```powershell
# Confirm NAVX header (bytes 0-3 = 4E 41 56 58 = "NAVX")
$b = [System.IO.File]::ReadAllBytes($appFile) | Select-Object -First 4
$b | ForEach-Object { '{0:X2}' -f $_ }   # Should print: 4E 41 56 58
```

## Key Facts

- **Header size**: Always 40 bytes for BC AL `.app` files
- **Content**: ZIP archive containing `.al` source, `app.json`, translations, etc.
- **`Base App/` is gitignored** — local only, never commit (106+ MB)
- **Re-extract when packages update** (e.g. new BC runtime version)
- **Total from 5 main packages**: ~9,700+ `.al` files

## What Fails Without This

| Tool                         | Error                                      |
| ---------------------------- | ------------------------------------------ |
| `Expand-Archive`             | Silently extracts 0 files                  |
| `ZipFile.ExtractToDirectory` | "Number of entries... does not correspond" |
| `7z x`                       | May partially work but misses content      |

## ✅ DO

- Always skip 40 bytes before treating as ZIP
- Loop over all packages with same pattern
- Verify with `.al` file count after extraction

## ❌ DON'T

- Don't use `Expand-Archive` directly on `.app` files
- Don't rename `.app` to `.zip` and try to open — still fails (header bytes mismatch)
- Don't commit `Base App/` to git

**Impact**: 5 min confusion if forgotten; prevents Serena from indexing BC standard source.
