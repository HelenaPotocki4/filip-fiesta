# inject-paused-task-banner.ps1
#
# Claude Code UserPromptSubmit hook — halt-state banner from SESSION_LOG.md's marker pair.
# Companion to inject-tool-map.ps1 / inject-git-state.ps1 / inject-version-drift-banner.ps1.
# Pattern: docs/articles/tools/DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md
# Setup doc: docs/articles/tools/HALT_STATE_AND_VERSION_DRIFT_BANNERS.md
#
# Purpose: counter .claude/rules/compaction_stop.md's documented-but-unenforced convention —
# a `⏸ PAUSED: [task]` line in SESSION_LOG.md relies on the agent remembering to check it every
# session; this hook makes an unresolved pause unavoidable at the decision point instead.
#
# Behavior (all mandatory — do not weaken):
#   - Read stdin JSON, take `.cwd` from the parsed payload (NOT a hardcoded/$USERPROFILE path).
#   - Pure local file read of "<cwd>/SESSION_LOG.md" — no subprocess, no timeout needed.
#   - Scan ALL lines for two marker types, in file order:
#       ⏸ PAUSED: [task name] — ...
#       ▶ RESUMED: [task name]
#   - PER-TASK, LAST-MARKER-WINS matching — two rejected simpler designs, both real bugs caught
#     during review:
#       (1) Global last-marker-in-the-file-wins, ignoring task name entirely — rejected because
#           an unrelated RESUMED line for a different task would silently clear an active,
#           unrelated pause.
#       (2) "Was this task name EVER resumed anywhere in the file" (set membership, no position
#           check) — rejected because a task that is paused, resumed, then paused AGAIN under
#           the same name would be incorrectly treated as resolved (the resume happened before
#           the second pause, not after it).
#     Correct design: for EACH task name, find its own LAST marker by file position (its most
#     recent PAUSED or RESUMED line, whichever comes later for that specific task) — that marker
#     alone determines current status for that task.
#   - One or more still-active pauses -> emit ONE banner listing all of them. None active (or no
#     markers at all) -> emit NOTHING and exit 0.
#   - Scope is SESSION_LOG.md only — the plan-file marker format (`⏸ [task] — PAUSED:`, different
#     position) is out of scope; plan-file paths are per-session/unpredictable, not scannable.
#   - EVERY non-noteworthy and every error path (missing .cwd, missing file, unreadable) emits
#     NOTHING and exits 0 — same "silent, not noisy" choice as inject-git-state.ps1, not
#     inject-tool-map.ps1's fallback-line choice. A broken read here must not be mistaken for
#     "nothing paused."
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

    $logPath = "$cwd/SESSION_LOG.md"
    if (-not (Test-Path -LiteralPath $logPath -PathType Leaf)) { exit 0 }

    # Explicit UTF8 read — the file has real ⏸ / ▶ characters, and Windows PowerShell's default
    # codepage will mis-decode them without this (same rationale as inject-tool-map.ps1).
    $lines = Get-Content -LiteralPath $logPath -Encoding UTF8 -ErrorAction Stop

    $pausedGlyph  = [char]0x23F8   # ⏸
    $resumedGlyph = [char]0x25B6   # ▶
    $pausedRegex  = "^\s*$([regex]::Escape($pausedGlyph))\s*PAUSED:\s*(.+)$"
    $resumedRegex = "^\s*$([regex]::Escape($resumedGlyph))\s*RESUMED:\s*(.+)$"
    $emDash       = [char]0x2014   # —

    # Per-task last-status tracking: $lastStatus[taskName] is overwritten every time a new
    # marker for that task is seen, so after the loop it holds each task's LAST marker by file
    # position — not "was it ever resumed" (that was the rejected, buggy design).
    $lastStatus = [System.Collections.Generic.Dictionary[string,string]]::new([StringComparer]::OrdinalIgnoreCase)
    $firstSeenOrder = @()   # preserves stable output ordering (first-seen task name order)

    foreach ($line in $lines) {
        if ($line -match $pausedRegex) {
            $task = ($Matches[1] -split $emDash)[0].Trim().TrimEnd(':').Trim()
            if ($task) {
                if (-not $lastStatus.ContainsKey($task)) { $firstSeenOrder += $task }
                $lastStatus[$task] = 'PAUSED'
            }
        }
        elseif ($line -match $resumedRegex) {
            # Parse the task name IDENTICALLY to the PAUSED branch — split on the em dash so a
            # RESUMED line that mirrors the PAUSED format with a reason (e.g.
            # "▶ RESUMED: Foo — confirmed by user") still matches its "⏸ PAUSED: Foo — ..." entry.
            # Asymmetric parsing here would leave the pause uncleared and the banner firing forever.
            $task = ($Matches[1] -split $emDash)[0].Trim().TrimEnd(':').Trim()
            if ($task) {
                if (-not $lastStatus.ContainsKey($task)) { $firstSeenOrder += $task }
                $lastStatus[$task] = 'RESUMED'
            }
        }
    }

    $active = @()
    foreach ($t in $firstSeenOrder) {
        if ($lastStatus[$t] -eq 'PAUSED') { $active += $t }
    }
    if ($active.Count -eq 0) { exit 0 }

    if ($active.Count -gt 0) {
        $names = ($active | Select-Object -Unique) -join "', '"
        $banner = [char]0x26A0 + " halt-state: '$names' still PAUSED per SESSION_LOG.md - do NOT " +
                  "resume without explicit user instruction. Once the user confirms resuming, " +
                  "append '$resumedGlyph RESUMED: <task name>' to SESSION_LOG.md."
        Write-Output $banner
    }
    exit 0
}
catch {
    # Fail open unconditionally — never a non-zero exit that could block prompt submission.
    exit 0
}
