# Fleet Delegation: CWD Awareness Pattern

**Doc Type**: Knowledge

**Problem**: When dispatching parallel agents (fleet pattern), agents create files
relative to their CWD, NOT the git root. If CWD differs from repo root, files end
up in the wrong directory.

## The Rule

**ALWAYS use absolute paths in delegation prompts for file creation tasks.**

## Why This Happens

- Copilot CLI CWD may be a subdirectory (e.g., `copilot-win32-x64/`)
- Agents inherit this CWD
- Relative paths like `docs/user-guide/FILE.md` resolve from CWD
- Result: Files created under `copilot-win32-x64/docs/` instead of repo root `docs/`

## Pattern: Absolute Paths in Delegation

```powershell
# Before dispatching, compute absolute paths
$gitRoot = (git rev-parse --show-toplevel).Replace('/', '\')

# In agent prompt, use absolute paths:
"""
Create these files using the `create` tool with ABSOLUTE paths:
- {$gitRoot}\docs\user-guide\FEATURE_MANUAL.md
- {$gitRoot}\docs\test-scenarios\TEST_SCENARIO_FEATURE.md
"""
```

## Pattern: Git Root in Agent Prompt

```text
"""
BEFORE creating any files:
1. Find the repository root: $gitRoot = (git rev-parse --show-toplevel).Replace('/', '\')
2. ALL file paths must use $gitRoot as base
3. Example: create(path="$gitRoot/docs/user-guide/FILE.md", ...)

⚠️ Do NOT use relative paths — your CWD may not be the repo root.
"""
```

## Post-Flight Verification

After ALL agents complete, ALWAYS verify:

```powershell
# Check expected locations
Get-ChildItem "$gitRoot\docs\user-guide" -File | ForEach-Object { $_.Name }
Get-ChildItem "$gitRoot\docs\test-scenarios" -File -Filter "TEST_*" | ForEach-Object { $_.Name }

# Check wrong locations (CWD-based)
Get-ChildItem "docs" -File -ErrorAction SilentlyContinue  # Local CWD check
```

## Recovery

```powershell
# Move misplaced files
Get-ChildItem "$wrongDir" -File | ForEach-Object {
    Move-Item $_.FullName "$correctDir\$($_.Name)"
}
```

## Applies To

- Any `task()` delegation that creates files
- Both `developer-agent` and `general-purpose` agent types
- Any project where CWD ≠ git root
