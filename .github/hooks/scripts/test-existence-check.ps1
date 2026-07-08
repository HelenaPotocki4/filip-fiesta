# Test Existence Check (PowerShell)
# postToolUse hook — warns when a service file has no corresponding test file
#
# EXAMPLE HOOK — ships inert (see test-existence-check.json.example). The `src/services/*.py`
# source pattern and `tests/test_services/` expected-test-location below are illustrative,
# taken from a real project's layout. Copy the .json.example to .json and edit both path
# patterns (lines ~19, ~26) to match your own project's structure before this will match
# anything.
$ErrorActionPreference = "SilentlyContinue"

try {
    $input_data = [Console]::In.ReadToEnd()
    if (-not $input_data) { exit 0 }

    $json = $input_data | ConvertFrom-Json

    if ($json.toolName -notin @("edit", "create")) { exit 0 }

    $toolArgs = $json.toolArgs | ConvertFrom-Json
    $filePath = $toolArgs.path -replace '\\', '/'

    if (-not $filePath) { exit 0 }

    # Only check src/services/*.py files
    if ($filePath -notmatch "src/services/([^/]+)\.py$") { exit 0 }
    $serviceName = $Matches[1]

    # Skip __init__ and test files themselves
    if ($serviceName -match "^(__init__|test_)") { exit 0 }

    $repoRoot = (& git -C $PSScriptRoot rev-parse --show-toplevel 2>$null).Trim()
    $testFile = Join-Path $repoRoot "tests\test_services\test_$serviceName.py"

    if (-not (Test-Path $testFile)) {
        $logDir = Join-Path $repoRoot "logs"
        if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir -Force | Out-Null }
        $logPath = Join-Path $logDir "missing-tests.log"
        $msg = "[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] WARN: No test for '$serviceName'. Expected: tests/test_services/test_$serviceName.py"
        Add-Content -Path $logPath -Value $msg
    }
} catch {
    # Fail open
}

exit 0
