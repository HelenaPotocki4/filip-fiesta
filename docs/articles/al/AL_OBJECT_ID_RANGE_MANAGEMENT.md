# AL Object ID Range Management Pattern

**Doc Type**: AL Language

**Context**: AL extensions have defined ID ranges in app.json. Using IDs outside the allocated range causes compilation errors or conflicts.

**Problem**: Agents create AL objects with random IDs (50999, 70000, etc.) without checking app.json ranges.

**Impact**: Compilation failures, ID conflicts, violates extension design standards.

______________________________________________________________________

## The Pattern

### 1. ALWAYS Check app.json FIRST

Before creating ANY AL object (codeunit, table, page, report, etc.), check the project's ID ranges:

**Location**: `app.json` in each app folder

- Main app: `[AppName]\app.json`
- Test app: `[AppName].Test\app.json`

**Find idRanges section**:

```json
"idRanges": [
  {
    "from": 90000,
    "to": 90900
  }
]
```

### 2. Determine Correct Range for Object Type

| Object Type       | App      | Typical Range                      |
| ----------------- | -------- | ---------------------------------- |
| Business Logic    | Main app | Start of range (e.g., 90000-90500) |
| Test Objects      | Test app | Test range (e.g., 90900-90949)     |
| Utilities/Helpers | Main app | Middle range (e.g., 90001-90050)   |
| Tables            | Main app | Reserved section (check existing)  |
| Pages             | Main app | After tables                       |

**Rule**:

- Test objects → Test app range
- Everything else → Main app range

### 3. Find Available ID in Range

**PowerShell Script** (universal for any AL project):

```powershell
# Get git root (works on any computer)
$gitRoot = git rev-parse --show-toplevel
$gitRoot = $gitRoot.Replace('/', '\')

# Specify which app (main or test)
$appPath = Join-Path $gitRoot "[AppName]\src"  # OR "[AppName].Test\test"

# Read app.json to get range
$appJson = Get-Content (Join-Path $gitRoot "[AppName]\app.json") | ConvertFrom-Json
$rangeStart = $appJson.idRanges[0].from
$rangeEnd = $appJson.idRanges[0].to

Write-Host "ID Range: $rangeStart-$rangeEnd" -ForegroundColor Cyan

# Find all used IDs in range
$files = Get-ChildItem $appPath -Recurse -Filter "*.al" -ErrorAction SilentlyContinue
$usedIds = @()

foreach ($file in $files) {
    $content = Get-Content $file.FullName
    foreach ($line in $content) {
        # Match: codeunit 90123, table 90234, page 90345, etc.
        if ($line -match "(codeunit|table|page|report|query|xmlport|enum)\s+(\d+)") {
            $id = [int]$matches[2]
            if ($id -ge $rangeStart -and $id -le $rangeEnd) {
                $usedIds += $id
            }
        }
    }
}

$usedIds = $usedIds | Sort-Object -Unique

Write-Host "Used IDs: $($usedIds.Count)" -ForegroundColor Yellow
Write-Host "Available: $($rangeEnd - $rangeStart + 1 - $usedIds.Count)" -ForegroundColor Green

# Find first available ID
$nextAvailable = $rangeStart
foreach ($id in $usedIds) {
    if ($id -eq $nextAvailable) {
        $nextAvailable++
    } else {
        break
    }
}

Write-Host ""
Write-Host "Suggested ID: $nextAvailable" -ForegroundColor Green
```

### 4. Use the ID When Creating Object

```al
// ✅ CORRECT - ID from proper range
codeunit 90007 "String Helper RetBET"
{
    // ...
}

// ❌ WRONG - Random ID outside range
codeunit 50999 "String Helper RetBET"  // Will fail compilation!
{
    // ...
}
```

______________________________________________________________________

## Complete Workflow Example

**Scenario**: Creating a new codeunit in main app

```powershell
# 1. Check app.json
$appJson = Get-Content "MyApp\app.json" | ConvertFrom-Json
$appJson.idRanges
# Output: from: 90000, to: 90900

# 2. Find available ID (run script above)
# Output: Suggested ID: 90007

# 3. Create file with correct ID
```

```al
codeunit 90007 "My New Helper RetBET"
{
    procedure DoSomething()
    begin
        // Implementation
    end;
}
```

```powershell
# 4. Verify no conflicts
# Compile and check for ID conflict errors
```

______________________________________________________________________

## Common Mistakes

### ❌ DON'T:

1. **Use random IDs** (50000, 70000, 55123) without checking ranges
1. **Assume standard BC ranges** (50000-99999) - extensions have custom ranges
1. **Use test range for main app objects** (or vice versa)
1. **Skip checking existing IDs** - may conflict with existing objects
1. **Hardcode "next ID" in memory** - check each time (team members may have added objects)

### ✅ DO:

1. **Check app.json FIRST** before creating any object
1. **Use provided range** from idRanges section
1. **Scan existing IDs** to find available slot
1. **Verify after creation** (compile to check for conflicts)
1. **Document reserved ranges** if project has conventions (e.g., 90000-90099 = tables)

______________________________________________________________________

## Project-Specific Conventions

Some projects reserve sub-ranges within the allocated range:

**Example Convention**:

```text
Main App Range: 90000-90900
  - Tables: 90000-90099
  - Pages: 90100-90299
  - Codeunits: 90300-90799
  - Reports: 90800-90900

Test App Range: 90900-90949
  - Test Codeunits: 90900-90949
```

**Always check project documentation or ask team lead for conventions.**

______________________________________________________________________

## Why This Matters

1. **Compilation**: Objects outside range won't compile
1. **Standards**: Extensions must follow Microsoft range allocation rules
1. **Team Coordination**: Prevents ID conflicts in multi-developer projects
1. **AppSource**: Required for AppSource submission
1. **Upgrades**: ID conflicts break upgrade paths

______________________________________________________________________

## Verification Checklist

Before committing new AL object:

- [ ] Checked app.json for ID range
- [ ] Determined correct app (main vs test)
- [ ] Scanned existing IDs in range
- [ ] Used available ID from proper range
- [ ] Compiled successfully (no ID conflict errors)
- [ ] Verified object type matches range convention (if exists)

______________________________________________________________________

## Teachable Moment Reference

This pattern prevents issues like:

- Creating codeunit 50999 when range is 90000-90900
- Using test IDs (90900-90949) for main app objects
- Conflicts with existing object IDs

**Cost of Mistake**: 5-10 minutes per fix (recompile, adjust references)

**Prevention**: 2 minutes checking app.json upfront

**ROI**: Prevents repetitive fixes in code review
