# Localization Guard (PowerShell)
# postToolUse hook — warns when UI files contain untr()'d string literals
#
# EXAMPLE HOOK — ships inert (see localization-guard.json.example). The `src/gui/**/*.py`
# path pattern below is illustrative, taken from a real project's layout. Copy the .json.example
# to .json and edit the path pattern (line ~19) to match your own project's UI source directory
# before this will match anything.
$ErrorActionPreference = "SilentlyContinue"

try {
    $input_data = [Console]::In.ReadToEnd()
    if (-not $input_data) { exit 0 }

    $json = $input_data | ConvertFrom-Json

    if ($json.toolName -notin @("edit", "create")) { exit 0 }

    $toolArgs = $json.toolArgs | ConvertFrom-Json
    $filePath = $toolArgs.path -replace '\\', '/'

    if (-not $filePath) { exit 0 }

    # Only check src/gui/**/*.py
    if ($filePath -notmatch "src/gui/.*\.py$") { exit 0 }

    $repoRoot = (& git -C $PSScriptRoot rev-parse --show-toplevel 2>$null).Trim()
    $absPath = Join-Path $repoRoot ($filePath -replace '/', '\')

    if (-not (Test-Path $absPath)) { exit 0 }

    $content = Get-Content $absPath -Raw -Encoding UTF8

    # Find double-quoted strings: capital letter, contains at least one space
    # These are likely UI labels. Skip strings already inside tr("...") or self.tr("...")
    $violations = [System.Collections.Generic.List[string]]::new()
    $pattern = [regex]'"([A-Z][^"]*\s[^"]*)"'
    $matches = $pattern.Matches($content)

    foreach ($m in $matches) {
        $idx = $m.Index
        # Look at the 5 characters before the opening quote
        $before = if ($idx -ge 5) { $content.Substring($idx - 5, 5) } else { $content.Substring(0, $idx) }
        if ($before -notmatch "tr\(") {
            $preview = $m.Groups[1].Value
            if ($preview.Length -gt 50) { $preview = $preview.Substring(0, 50) + "..." }
            $violations.Add($preview)
        }
    }

    if ($violations.Count -gt 0) {
        $logDir = Join-Path $repoRoot "logs"
        if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir -Force | Out-Null }
        $logPath = Join-Path $logDir "localization-warnings.log"
        $relPath = $filePath
        $msg = "[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] WARN: $($violations.Count) possible hardcoded UI string(s) in $relPath"
        Add-Content -Path $logPath -Value $msg
        foreach ($v in $violations) {
            Add-Content -Path $logPath -Value "  - `"$v`""
        }
    }
} catch {
    # Fail open
}

exit 0
