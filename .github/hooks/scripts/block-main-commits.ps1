# Block Main Commits (PowerShell)
# preToolUse hook — denies git commit/push when on the main branch
#
# Decision contract (verified against a live Copilot CLI session — see TM #106):
#   - Deny = emit permissionDecision JSON on stdout AND exit 0. Non-zero exit (except 2) is the
#     CRASH channel — Copilot shows a generic "hook errored" message and DISCARDS stdout.
#   - Reserve non-zero exit for genuine crashes; this script fails open on error (see the
#     catch block below), so it never needs a non-zero exit at all.
$ErrorActionPreference = "SilentlyContinue"

try {
    $input_data = [Console]::In.ReadToEnd()
    if (-not $input_data) { exit 0 }

    $json = $input_data | ConvertFrom-Json

    # Only intercept shell commands
    if ($json.toolName -ne "bash") { exit 0 }

    # toolArgs is a JSON string — parse it a second time
    $toolArgs = $json.toolArgs | ConvertFrom-Json
    $command = $toolArgs.command

    if (-not $command) { exit 0 }

    # Only intercept git commit / git push
    if ($command -notmatch "git\s+(commit|push)") { exit 0 }

    # Resolve repo root via git itself — robust regardless of this script's depth
    $repoRoot = (& git -C $PSScriptRoot rev-parse --show-toplevel 2>$null).Trim()
    $branch = (& git -C $repoRoot branch --show-current 2>$null).Trim()

    if ($branch -eq "main") {
        $out = @{
            permissionDecision       = "deny"
            permissionDecisionReason = "Direct commits/pushes to 'main' are blocked. Create a feature branch first: git checkout -b feature/your-name"
        }
        Write-Output ($out | ConvertTo-Json -Compress)
        exit 0
    }
} catch {
    # Fail open — never block on error
}

exit 0
