# inject-tool-map.ps1
#
# Claude Code UserPromptSubmit hook — Stage Core of the tool-routing-map feature.
# Spec: docs/specs/archive/TOOL_ROUTING_MAP_CORE_SPEC_IMPLEMENTED_2026-07-05.md (section C2).
#
# Behavior (all mandatory per spec, do not weaken):
#   - Read stdin JSON, take `.cwd` from the parsed payload (NOT a hardcoded/$USERPROFILE path —
#     this script is repo-tracked and must resolve relative to the project it's invoked from).
#   - Look for "<cwd>/.claude/tool-map.local.json". If present and parses as valid JSON with a
#     `.text` field, Write-Output that field's value — Claude Code injects this as
#     additionalContext on this user prompt.
#   - If the file is missing, unreadable, or malformed in any way: Write-Output a one-line
#     fallback message instead.
#   - ALWAYS exit 0. A UserPromptSubmit hook that exits non-zero can block prompt submission
#     entirely — failing open is mandatory, not a nice-to-have. Every branch below, including
#     unexpected exceptions, must reach the same `exit 0`.
#   - No network call of any kind — this is a pure local file read.
#
# Windows-specific rules already established in this repo (TM #39/#56):
#   - Invoked via `-File`, not `-Command` — stdin only forwards correctly with `-File`.
#   - Forward slashes in the path built here.
#   - Do NOT use $USERPROFILE — that is the statusline script's convention (home-directory
#     script). This script lives in the project's own .claude/hooks/, so the path must resolve
#     relative to the project's `cwd` passed in on stdin, not the user's home directory.

$fallbackMessage = "Run /sync-tool-map to enable tool-routing guidance"

try {
    # Force UTF8 stdout so non-ASCII characters (em dashes, etc.) in the distilled trigger
    # phrases survive output correctly. Wrapped in its own try/catch — if this fails for any
    # reason on a given host, fall through and still attempt the rest fail-open.
    try {
        [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
    } catch {
        # Non-fatal — continue with the host's default encoding rather than aborting.
    }

    $stdinRaw = [Console]::In.ReadToEnd()

    $payload = $null
    if ($stdinRaw) {
        try {
            $payload = $stdinRaw | ConvertFrom-Json -ErrorAction Stop
        } catch {
            $payload = $null
        }
    }

    $cwd = $null
    if ($payload -and $payload.cwd) {
        $cwd = [string]$payload.cwd
    }

    if (-not $cwd) {
        Write-Output $fallbackMessage
        exit 0
    }

    $cwd = $cwd.TrimEnd('/', '\')
    $mapPath = "$cwd/.claude/tool-map.local.json"

    if (-not (Test-Path -LiteralPath $mapPath -PathType Leaf)) {
        Write-Output $fallbackMessage
        exit 0
    }

    # Explicit UTF8 read: the map file has no BOM, and Windows PowerShell's Get-Content
    # defaults to the system codepage without it — misdecoding non-ASCII characters
    # (e.g. em dashes) in the distilled trigger phrases. Force UTF8 explicitly.
    $mapRaw = Get-Content -LiteralPath $mapPath -Raw -Encoding UTF8 -ErrorAction Stop

    $map = $null
    try {
        $map = $mapRaw | ConvertFrom-Json -ErrorAction Stop
    } catch {
        $map = $null
    }

    if ($map -and $map.text) {
        Write-Output $map.text
    } else {
        Write-Output $fallbackMessage
    }

    exit 0
} catch {
    # Fail open unconditionally — any unexpected error still yields the fallback line and
    # exit 0, never a non-zero exit that could block prompt submission.
    Write-Output $fallbackMessage
    exit 0
}
