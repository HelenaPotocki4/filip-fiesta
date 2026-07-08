# Bug Fix: PowerShell Scripts with Unicode — Must Use UTF-8 BOM

**Category**: 🐛 Bug Fix
**Doc Type**: Knowledge
**Tags**: PowerShell, UTF-8, BOM, Encoding, Unicode, ParseError, Windows
**Date Added**: 2026-05-01

______________________________________________________________________

## Problem

PowerShell 5.x (Windows PowerShell) reads `.ps1` scripts **without BOM** as **Windows-1252** (system ANSI encoding), NOT as UTF-8.

When a script contains Unicode characters (✓, ✗, ⚠, ═, →, etc.) saved as UTF-8 without BOM, PowerShell misinterprets the multi-byte sequences and produces **ParseError** at runtime.

### Specific Example

`✓` (U+2713, CHECK MARK) in UTF-8 is bytes `E2 9C 93`.
In Windows-1252 those bytes decode as:

- `E2` → `â`
- `9C` → `œ`
- `93` → `"` **(U+201C, LEFT DOUBLE QUOTATION MARK)**

PowerShell treats `"` (curly left quote) as a **string delimiter** — identical to `"` (ASCII quote). This closes the string early and causes the cascade of parse errors.

### Error Output

```text
The string is missing the terminator: '.
At build-all.ps1:53 char:19
+         'Success' { Write-Host "${ColorGreen}âœ" $Message${ColorReset ...
+                   ~
Missing closing '}' in statement block or type definition.
```

The `âœ"` is the garbled `✓` character, and the trailing `"` terminates the string prematurely.

______________________________________________________________________

## Fix

**Save the `.ps1` file with UTF-8 BOM** (`EF BB BF`).

When PowerShell sees the BOM, it reads the file as UTF-8 — all Unicode characters are preserved correctly.

### One-liner fix (PowerShell):

```powershell
$file = "path\to\script.ps1"
$content = [System.IO.File]::ReadAllText($file, [System.Text.Encoding]::UTF8)
$utf8Bom = New-Object System.Text.UTF8Encoding $true   # $true = emit BOM
[System.IO.File]::WriteAllText($file, $content, $utf8Bom)
```

### Verify the fix:

```powershell
$bytes = [System.IO.File]::ReadAllBytes("script.ps1")
"{0:X2} {1:X2} {2:X2}" -f $bytes[0], $bytes[1], $bytes[2]
# Should output: EF BB BF
```

### Verify syntax after fix:

```powershell
[System.Management.Automation.ScriptBlock]::Create((Get-Content 'script.ps1' -Raw))
# Should output the script content without errors
```

______________________________________________________________________

## Prevention

- **Always save PowerShell scripts as UTF-8 with BOM** if they contain any non-ASCII characters.
- In VS Code: Bottom-right status bar → click encoding → "Save with Encoding" → "UTF-8 with BOM"
- In PowerShell ISE: File → Save As → Encoding: UTF-8
- Git: Add `.gitattributes` to enforce consistent line endings but note it does NOT control BOM

### Characters that trigger this bug

Any Unicode character whose UTF-8 byte sequence contains `0x93`, `0x94`, `0x91`, or `0x92` in Windows-1252:

- `U+201C` `"` / `U+201D` `"` — curly double quotes (string delimiters in PowerShell!)
- `U+2018` `'` / `U+2019` `'` — curly single quotes (string delimiters in PowerShell!)
- Common icons whose UTF-8 bytes accidentally include these values

______________________________________________________________________

## Affected Files in This Project

- `build-all.ps1` — contains `✓`, `✗`, `⚠`, `→`, `═` characters
- Any future `.ps1` scripts with Unicode symbols should be saved with BOM

______________________________________________________________________

## Related PowerShell Parse Footguns

### Footgun 2 — Reserved keyword `from` leaks into `-c` argument strings

**Discovered**: May 2026 — `knowledge-mcp-server/install.ps1` smoke test

PowerShell 5.1 parses the content of strings passed via `-c` to external executables before handing control over. The word `from` is treated as a pipeline/language keyword in some parse contexts. This causes:

```powershell
# FAILS — PS parses 'from' before python receives the string
$result = & python -c "from mcp.server.fastmcp import FastMCP"
```

Error: `The term 'from' is not recognized...` or unexpected token error.

**Fix** — use exit-code checking instead of parsing output:

```powershell
$ErrorActionPreference = "Continue"
& "$venv\Scripts\python" -c "from mcp.server.fastmcp import FastMCP" 2>&1 | Out-Null
$importOk = ($LASTEXITCODE -eq 0)
$ErrorActionPreference = "Stop"
```

This sidesteps both the `from` keyword issue and any output-parsing complexity. See also: Footgun 3 below — `$ErrorActionPreference = "Stop"` must be suspended around this check.

______________________________________________________________________

### Footgun 3 — `Start-Process -ArgumentList` rejects null array elements

**Discovered**: May 2026 — `knowledge-mcp-server/start.ps1`

When a `[string[]]` parameter with `ValueFromRemainingArguments` receives no arguments, it is `$null`, not an empty array. Concatenating `$null` into an array produces a null element:

```powershell
# $PassThruArgs is $null when no args given
$serverArgs = @("server.py") + $PassThruArgs   # → @("server.py", $null)
Start-Process -ArgumentList $serverArgs         # FAILS — null element rejected
```

Error: `Cannot validate argument on parameter 'ArgumentList'. The argument is null or an element contains null.`

**Fix** — guard the concatenation:

```powershell
$serverArgs = @("server.py")
if ($PassThruArgs) { $serverArgs += $PassThruArgs }
```

______________________________________________________________________

## References

- Discovered: May 1, 2026 — `build-all.ps1` parse error, PR #464
- Footgun 2 & 3 discovered: May 31, 2026 — `knowledge-mcp-server/install.ps1` and `start.ps1`
- [PowerShell encoding documentation](https://docs.microsoft.com/en-us/powershell/scripting/dev-cross-plat/vscode/understanding-file-encoding)
