# inject-version-drift-banner.ps1
#
# Claude Code UserPromptSubmit hook — warns when any of the 5 files tracked by
# .claude/rules/changelog_version_update.md have drifted from TEMPLATE_CHANGELOG.md's top entry.
# Companion to inject-tool-map.ps1 / inject-git-state.ps1 / inject-paused-task-banner.ps1.
# Pattern: docs/articles/tools/DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md
# Setup doc: docs/articles/tools/HALT_STATE_AND_VERSION_DRIFT_BANNERS.md
#
# Purpose: this repo has had two real drift incidents (copilot-instructions.md's footer stuck
# at 2.24.0 for months; INDEX.md's stats table out of sync) — a text rule (changelog_version_
# update.md) says to keep 5 files in sync, but nothing mechanically checked it. This hook does.
#
# Behavior (all mandatory — do not weaken):
#   - Read stdin JSON, take `.cwd` from the parsed payload (NOT a hardcoded/$USERPROFILE path).
#   - Pure PARTIAL file reads only — the 5 tracked files run 600-3000+ lines; never a full read.
#   - Truth source: TEMPLATE_CHANGELOG.md's first `## [X.Y.Z]` line (first 15 lines is enough).
#   - 4 head-based files (.claude/AI_INIT.md, .claude/AI_UPDATE.md, docs/instructions/AI_INIT.md,
#     docs/instructions/AI_UPDATE.md): read first 40 lines (NOT 15 — docs/instructions/AI_INIT.md
#     has a "Version Verification" section before its Changelog table, pushing the newest row to
#     ~line 29; a 15-line window silently never catches drift there). Extract "Template
#     vX.Y.Z" from the newest changelog-table row.
#   - .github/copilot-instructions.md: read LAST 5 lines (its footer, not a changelog table) —
#     "**Template Version**: X.Y.Z" is a bare version, no "Template v" prefix, a genuinely
#     different format from the other 4 files.
#   - Each file's own top-of-file VERSION_TAG (e.g. CLAUDE_INIT_v1.2.96) is an independent
#     per-file counter and is NEVER compared — only the embedded "Template vX.Y.Z" matters.
#   - A file that can't be read/parsed, or is missing, is SKIPPED (not flagged stale) — a hook
#     can't tell "intentionally removed in a downstream fork" from "drift," so silence avoids
#     false alarms; only an actual version MISMATCH is reported.
#   - All in sync (or files missing/unparseable) -> emit NOTHING and exit 0. One or more stale
#     -> emit ONE banner listing all of them with found-vs-expected.
#   - ALWAYS exit 0. No subprocess, no network call.

try {
    try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch { }

    $stdinRaw = [Console]::In.ReadToEnd()
    $payload = $null
    if ($stdinRaw) {
        try { $payload = $stdinRaw | ConvertFrom-Json -ErrorAction Stop } catch { $payload = $null }
    }

    $cwd = $null
    if ($payload -and $payload.cwd) { $cwd = [string]$payload.cwd }
    if (-not $cwd) { exit 0 }
    $cwd = $cwd.TrimEnd('/', '\')

    # --- source of truth: TEMPLATE_CHANGELOG.md's top entry --------------------------------
    $changelogPath = "$cwd/TEMPLATE_CHANGELOG.md"
    if (-not (Test-Path -LiteralPath $changelogPath -PathType Leaf)) { exit 0 }
    $changelogHead = Get-Content -LiteralPath $changelogPath -TotalCount 15 -Encoding UTF8 -ErrorAction Stop
    $truth = $null
    foreach ($line in $changelogHead) {
        if ($line -match '^##\s*\[(\d+\.\d+\.\d+)\]') { $truth = $Matches[1]; break }
    }
    if (-not $truth) { exit 0 }   # can't determine truth -> stay silent, don't false-alarm

    # --- the 4 head-based files: extract "Template vX.Y.Z" from newest changelog-table row --
    $headFiles = @(
        '.claude/AI_INIT.md',
        '.claude/AI_UPDATE.md',
        'docs/instructions/AI_INIT.md',
        'docs/instructions/AI_UPDATE.md'
    )
    $stale = @()
    foreach ($rel in $headFiles) {
        $p = "$cwd/$rel"
        if (-not (Test-Path -LiteralPath $p -PathType Leaf)) { continue }   # missing -> skip, not stale
        try {
            $head = Get-Content -LiteralPath $p -TotalCount 40 -Encoding UTF8 -ErrorAction Stop
        } catch { continue }
        $found = $null
        foreach ($line in $head) {
            if ($line -match 'Template v(\d+\.\d+\.\d+)') { $found = $Matches[1]; break }
        }
        if ($found -and ($found -ne $truth)) {
            $stale += "$rel (found Template v$found, expected v$truth)"
        }
        # $found -eq $null -> can't parse within the window -> skip silently, don't false-alarm
    }

    # --- copilot-instructions.md footer: tail-based, bare X.Y.Z (no "Template v" prefix) ----
    $copilotPath = "$cwd/.github/copilot-instructions.md"
    if (Test-Path -LiteralPath $copilotPath -PathType Leaf) {
        try {
            $tail = Get-Content -LiteralPath $copilotPath -Tail 5 -Encoding UTF8 -ErrorAction Stop
            $found = $null
            foreach ($line in $tail) {
                if ($line -match '\*\*Template Version\*\*:\s*(\d+\.\d+\.\d+)') { $found = $Matches[1]; break }
            }
            if ($found -and ($found -ne $truth)) {
                $stale += ".github/copilot-instructions.md (found Template Version $found, expected $truth)"
            }
        } catch { }
    }

    if ($stale.Count -gt 0) {
        $banner = [char]0x26A0 + " version-drift: TEMPLATE_CHANGELOG.md top entry is v$truth but " +
                  "$($stale.Count) tracked file(s) disagree: " + ($stale -join '; ') + "."
        Write-Output $banner
    }
    exit 0
}
catch {
    exit 0
}
