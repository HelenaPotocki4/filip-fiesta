# AL .app File Extraction Pattern (NAVX Format)

**Applies to**: Any project using BC AL `.app` packages\
**Created**: 2026-03-23

## Background

Microsoft BC AL `.app` files use the **NAVX format**: a 40-byte binary header followed by a standard ZIP archive. Standard ZIP tools fail unless the header is stripped first.

## Identification

```powershell
# Check magic bytes — should be 4E 41 56 58 ("NAVX")
$b = [System.IO.File]::ReadAllBytes("SomeApp.app") | Select-Object -First 4
$b | ForEach-Object { '{0:X2}' -f $_ }
# Output: 4E 41 56 58
```

## Extraction Script (Single File)

```powershell
Add-Type -AssemblyName System.IO.Compression.FileSystem

function Extract-ALApp {
    param(
        [string]$AppFilePath,
        [string]$DestinationDir
    )
    $bytes    = [System.IO.File]::ReadAllBytes($AppFilePath)
    $zipBytes = $bytes[40..($bytes.Length - 1)]   # Skip 40-byte NAVX header
    $tmpZip   = "$env:TEMP\navx_extract_$([System.IO.Path]::GetRandomFileName()).zip"
    [System.IO.File]::WriteAllBytes($tmpZip, $zipBytes)
    New-Item -ItemType Directory -Path $DestinationDir -Force | Out-Null
    [System.IO.Compression.ZipFile]::ExtractToDirectory($tmpZip, $DestinationDir)
    Remove-Item $tmpZip
}
```

## Bulk Extraction (All Packages in .alpackages)

```powershell
Add-Type -AssemblyName System.IO.Compression.FileSystem

$alpackages = "Be-Terna Retail\.alpackages"
$dest       = "Base App"

if (Test-Path $dest) { Remove-Item $dest -Recurse -Force }
New-Item -ItemType Directory -Path $dest | Out-Null

Get-ChildItem $alpackages -Filter "*.app" | ForEach-Object {
    $name    = $_.BaseName
    $outDir  = "$dest\$name"
    $bytes   = [System.IO.File]::ReadAllBytes($_.FullName)
    $zipBytes = $bytes[40..($bytes.Length - 1)]
    $tmpZip  = "$env:TEMP\navx_tmp.zip"
    [System.IO.File]::WriteAllBytes($tmpZip, $zipBytes)
    New-Item -ItemType Directory -Path $outDir -Force | Out-Null
    [System.IO.Compression.ZipFile]::ExtractToDirectory($tmpZip, $outDir)
    Remove-Item $tmpZip
    $alCount = (Get-ChildItem $outDir -Recurse -Filter "*.al").Count
    Write-Host "$name → $alCount .al files"
}

Write-Host "Total: $((Get-ChildItem $dest -Recurse -Filter '*.al').Count) .al files"
```

## ZIP Contents

After extraction, each `.app` folder typically contains:

```
app.json
src/
  *.al files (AL source code)
Translations/
  *.xlf files
```

## Common Errors and Fixes

| Error                                   | Cause                               | Fix                               |
| --------------------------------------- | ----------------------------------- | --------------------------------- |
| `Expand-Archive` extracts 0 files       | Silently fails on NAVX header       | Use byte-skip method              |
| "Number of entries does not correspond" | `ZipFile` hits NAVX header bytes    | Skip 40 bytes first               |
| `ZipFile` reports 0 entries             | Same root cause                     | Same fix                          |
| 7z partial extraction                   | Finds ZIP within ZIP-like structure | Byte-skip method is more reliable |

## Gitignore

The extracted source is large (100+ MB) and should be **local only**:

```gitignore
Base App/
```

## Serena Integration

After extraction, Serena can index the source for code intelligence:

- Set `ignore_all_files_in_gitignore: false` in `.serena/project.yml`
- Add explicit `ignored_paths` for other gitignored directories
- **Always scope `relative_path`** when using `find_symbol` on Base App — broad search times out
- Example: `relative_path="Base App/Microsoft_Base Application_27.0.38460.39927/src/Sales"`
