# check-secrets.ps1 — preToolUse hook (Windows/PowerShell): scan file writes for secret patterns.
# Receives JSON input from Copilot CLI via stdin describing the tool call.
#
# Decision contract (verified against a live Copilot CLI session — see TM #106):
#   - Deny = emit permissionDecision JSON on stdout AND exit 0. Non-zero exit (except 2) is the
#     CRASH channel — Copilot shows a generic "hook errored" message and DISCARDS stdout. Denying
#     via a non-zero exit throws away the reason text.
#   - Allow = exit 0 with empty stdout.
#   - Reserve non-zero exit for genuine crashes, where fail-closed-with-generic-message is correct.
#
# Requires: PowerShell 5.1 or later (no PS7-only features used).
# Reference: https://docs.github.com/en/copilot/reference/hooks-reference
# See also: docs/articles/agents/COPILOT_CLI_HOOKS_SCHEMA_AND_CONTRACT.md

param()
$ErrorActionPreference = "Stop"

function Write-Deny {
    param([string]$Reason)
    $deny = [PSCustomObject]@{
        permissionDecision       = "deny"
        permissionDecisionReason = $Reason
    } | ConvertTo-Json -Compress
    Write-Output $deny
    exit 0
}

# Read JSON payload from stdin
$inputJson = $input | Out-String
if (-not $inputJson -or $inputJson.Trim() -eq "") { exit 0 }

# Parse JSON — allow on parse failure (payload may be non-write tool)
try {
    $data = $inputJson | ConvertFrom-Json
} catch {
    exit 0
}

# Only inspect write/edit operations
$toolName = $data.toolName
if ($toolName -notin @("edit", "create")) {
    exit 0
}

# Extract the content being written.
# Fail-closed: if toolName says it's a write but we can't read the content,
# deny to avoid silently allowing a potentially harmful write.
$content = ""
try {
    $toolArgs = $data.toolArgs
    if ($toolArgs -is [string]) { $toolArgs = $toolArgs | ConvertFrom-Json }

    # PS 5.1-compatible coalesce (no ?? operator)
    if ($null -ne $toolArgs.content -and $toolArgs.content -ne "") {
        $content = $toolArgs.content
    } elseif ($null -ne $toolArgs.new_str -and $toolArgs.new_str -ne "") {
        $content = $toolArgs.new_str
    } elseif ($null -ne $toolArgs.file_text -and $toolArgs.file_text -ne "") {
        $content = $toolArgs.file_text
    }
} catch {
    Write-Deny "Secret scan could not parse tool arguments for a write operation. Review the content manually before retrying."
}

if (-not $content) { exit 0 }

# Note: patterns using (?m)^[^#]* exclude lines where '#' is the very first character.
# Lines with leading whitespace before '#' (e.g. `  # comment`) will still be
# scanned. This is a known limitation — the hook is a first-pass guard, not exhaustive.
#
# Example — caught:     password=supersecret123
# Example — not caught: password=supersecret123  # inline comment (still matched)
# Example — excluded:   # password=supersecret123 (starts with #)
#
# If the hook triggers on a legitimate documentation example, review the content
# and confirm it contains no real credentials before proceeding.

# Secret patterns to block
$patterns = @(
    'AKIA[0-9A-Z]{16}',                                                          # AWS access key
    '(?i)(aws_secret_access_key)\s*[=:]\s*\S+',                                  # AWS secret key
    'ghp_[A-Za-z0-9]{36}',                                                       # GitHub PAT (classic)
    'gho_[A-Za-z0-9]{36}',                                                       # GitHub OAuth token
    'github_pat_[A-Za-z0-9_]{82}',                                               # GitHub fine-grained PAT
    '(?im)^[^#]*\b(password|passwd|token|secret|api_key|apikey|access_key)\s*[=:]\s*[^\s"''#]+',  # Generic key=value
    '-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----',                           # Private keys
    '(?m)^[^#/*>]*[a-zA-Z]+://[^:\s]+:[^@\s]+@'                                 # Credentialed connection strings
)

$found = $false
foreach ($pattern in $patterns) {
    if ($content -match $pattern) {
        $found = $true
        break
    }
}

if ($found) {
    Write-Deny "Possible secret or credential detected in file content. Review the content and remove any sensitive values before proceeding. Use environment variables or a secrets manager instead."
}

exit 0
