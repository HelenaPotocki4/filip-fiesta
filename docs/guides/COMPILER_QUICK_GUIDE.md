# AL Compiler Quick Guide

## How to Compile BE-terna Retail Extension

### Option 1: Using Batch File (Easiest)

```cmd
cd "C:\Users\FilipMoric\OneDrive - alfisit.hr\Documents\GitHub\BE-terna-Retail-Copilot\Be-Terna Retail"
..\compile.bat
```

### Option 2: Direct Command (from project directory)

```cmd
cd "C:\Users\FilipMoric\OneDrive - alfisit.hr\Documents\GitHub\BE-terna-Retail-Copilot\Be-Terna Retail"

"..\copilot-win32-x64\Compiler\alc.exe" /project:. /packagecachepath:.alpackages
```

### Option 3: From Compiler Directory

```cmd
cd "C:\Users\FilipMoric\OneDrive - alfisit.hr\Documents\GitHub\BE-terna-Retail-Copilot\copilot-win32-x64\Compiler"

alc.exe /project:"..\..\Be-Terna Retail" /packagecachepath:"..\..\Be-Terna Retail\.alpackages"
```

## What You'll See

**Compilation Time**: 2-5 seconds (project has 161 AL files)

**Output**:

- Files being processed (shows progress)
- Warnings (yellow) - mostly AL0640 XML documentation warnings (non-critical)
- Errors (red) - must be fixed before deployment
- Final summary with error/warning count
- Exit code: 0 = success, 1 = errors found

## Output Files

Compilation creates these log files in project root:

- `compilation.log` - Full compilation output
- `compile-errors.txt` - Error summary (if any)
- `compile-output.txt` - Standard output

## Common Error Codes

| Code       | Description                      | Fix                                                    |
| ---------- | -------------------------------- | ------------------------------------------------------ |
| **AL0185** | Object is missing                | Check object name has correct suffix (e.g., `-RetBET`) |
| **AL0305** | Object name too long (>30 chars) | Shorten object name                                    |
| **AL0169** | Invalid DataClassification value | Use valid BC 27 values (not `CompanyConfidential`)     |
| **AL0118** | 'Rec' doesn't exist              | Page missing SourceTable property                      |
| **AL0186** | Field reference doesn't exist    | Field is missing or misspelled                         |

## After Compilation

**If successful (exit code 0)**:

- Review warnings (optional fixes)
- Proceed with testing

**If errors found (exit code 1)**:

- Check `compilation.log` for details
- Fix errors listed
- Re-compile

## Checking Results

View error summary:

```powershell
Get-Content "compilation.log" | Select-String "error" | Select-Object -Last 30
```

Count errors by type:

```powershell
$errors = Select-String -Path "compilation.log" -Pattern "error (AL\d+)"
$errors | Group-Object { if ($_.Line -match 'error (AL\d+)') { $matches[1] } } | Sort-Object Count -Descending
```

## Tips

- **Use CMD not PowerShell** - Faster and shows real-time output
- **Run from project root** - Easiest with batch file
- **Check last 30 lines** - Error summary is at the end
- **Most warnings are safe** - AL0640 (XML docs) can be ignored during development
- **Focus on errors** - Must fix all errors before deployment

## Reference

- **Compiler Version**: 17.0.31.5536
- **Blog Post**: https://dankinsella.blog/2019/04/16/business-central-al-compiler/
- **Official Docs**: https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-using-compiler
