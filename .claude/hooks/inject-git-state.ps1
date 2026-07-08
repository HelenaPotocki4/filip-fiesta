# inject-git-state.ps1
#
# Claude Code UserPromptSubmit hook — live git-state banner injection.
# Companion to .claude/hooks/inject-tool-map.ps1. Spec:
# docs/specs/archive/GIT_STATE_INJECTION_HOOK_SPEC_IMPLEMENTED_*.md ; setup doc:
# docs/articles/tools/GIT_STATE_BANNER.md
#
# Purpose: counter branch_before_edit.md (the repo's most-violated rule — editing on `main`
# because the agent forgot to check the branch) by injecting a one-line git-state banner into
# context on every user prompt. Silent when on a clean, in-sync feature branch; emits only when
# something is noteworthy (protected branch / dirty / unpushed / detached / no upstream).
#
# Behavior (all mandatory — do not weaken):
#   - Read stdin JSON, take `.cwd` from the parsed payload (NOT a hardcoded/$USERPROFILE path).
#   - Run ONE git call: `git -C <cwd> --no-optional-locks status --porcelain=v2 --branch`,
#     bounded by a HARD ~2s timeout (System.Diagnostics.Process). --no-optional-locks avoids
#     index.lock contention; the timeout prevents a hung git (network share, bad filter, cred
#     prompt) from blocking prompt submission — a UserPromptSubmit hook that never returns
#     blocks the user's prompt, which no `exit 0` can save you from once git hangs.
#   - EVERY non-noteworthy and every error path emits NOTHING and exits 0. Unlike the tool-map
#     hook there is NO fallback line — a broken/slow git read must be invisible, not noisy.
#   - ALWAYS exit 0. No network call beyond the local git invocation.
#
# Windows rules (TM #39/#56): invoked via `-File`; forward-slash paths; `powershell` not `pwsh`.

$Protected       = @('main', 'master')   # one-line edit point for the protected-branch list
$AlwaysShowBranch = $false               # flip to $true for a neutral branch line even when clean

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

    # --- single git call, bounded by a hard timeout ---------------------------------------
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName               = 'git'
    $psi.Arguments              = "-C `"$cwd`" --no-optional-locks status --porcelain=v2 --branch"
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError  = $true
    $psi.UseShellExecute        = $false
    $psi.CreateNoWindow         = $true

    $proc = [System.Diagnostics.Process]::Start($psi)   # throws if git not on PATH -> outer catch -> exit 0
    # Async drain of BOTH streams to avoid pipe-buffer deadlock on a huge dirty tree.
    $outTask = $proc.StandardOutput.ReadToEndAsync()
    $null    = $proc.StandardError.ReadToEndAsync()

    if (-not $proc.WaitForExit(2000)) {
        try { $proc.Kill() } catch { }
        exit 0                                          # git hung -> stay silent, never block
    }
    $out = $outTask.Result
    if ($proc.ExitCode -ne 0 -or -not $out) { exit 0 }  # non-repo / git error -> silent

    # --- parse porcelain v2 --branch ------------------------------------------------------
    $branch = $null; $oid = $null; $hasUpstream = $false; $upstream = $null
    $ahead = $null; $behind = $null; $dirty = 0
    foreach ($line in ($out -split "`r?`n")) {
        if     ($line -match '^# branch\.head (.+)$')          { $branch = $Matches[1] }
        elseif ($line -match '^# branch\.oid (.+)$')           { $oid = $Matches[1] }
        elseif ($line -match '^# branch\.upstream (.+)$')      { $hasUpstream = $true; $upstream = $Matches[1] }
        elseif ($line -match '^# branch\.ab \+(\d+) -(\d+)$')  { $ahead = [int]$Matches[1]; $behind = [int]$Matches[2] }
        elseif ($line -ne '' -and -not $line.StartsWith('# ')) { $dirty++ }   # any file entry = one changed file
    }

    $detached  = ($branch -eq '(detached)')
    $protected = (-not $detached) -and ($Protected -contains $branch)

    # --- build banner (precedence order); silent unless noteworthy -------------------------
    $banner = $null
    if ($detached) {
        $oid8 = if ($oid) { $oid.Substring(0, [Math]::Min(8, $oid.Length)) } else { '???????' }
        $banner = "git-state: DETACHED HEAD at $oid8 - not on a branch; new commits can be lost. Protected check N/A."
        if ($dirty -gt 0) { $banner += " $dirty uncommitted file(s)." }
        $banner = [char]0x26A0 + " " + $banner
    }
    elseif ($protected) {
        $banner = "git-state: on PROTECTED branch '$branch' - per branch_before_edit, create a feature branch before your first Edit/Write."
        $extra = @()
        if ($dirty -gt 0) { $extra += "$dirty uncommitted file(s)" }
        if ($hasUpstream -and (($ahead -gt 0) -or ($behind -gt 0))) { $extra += "$ahead ahead, $behind behind $upstream" }
        if ($extra.Count -gt 0) { $banner += " Working tree: " + ($extra -join '; ') + "." }
        $banner = [char]0x26A0 + " " + $banner
    }
    elseif (-not $hasUpstream) {
        $banner = "git-state: '$branch' - no upstream set (branch not pushed yet)"
        if ($dirty -gt 0) { $banner += "; $dirty uncommitted file(s)" }
        $banner += "."
        $banner = [char]0x26A0 + " " + $banner
    }
    elseif (($dirty -gt 0) -or ($ahead -gt 0) -or ($behind -gt 0)) {
        $clauses = @()
        if ($dirty -gt 0)  { $clauses += "$dirty uncommitted file(s)" }
        if ($ahead -gt 0)  { $clauses += "$ahead unpushed commit(s) ahead of $upstream" }
        if ($behind -gt 0) { $clauses += "$behind commit(s) behind $upstream" }
        $banner = [char]0x26A0 + " git-state: '$branch' - " + ($clauses -join '; ') + "."
    }
    elseif ($AlwaysShowBranch) {
        $banner = "git-state: on '$branch' - clean, in sync with $upstream."
    }

    if ($banner) { Write-Output $banner }
    exit 0
}
catch {
    # Fail open unconditionally — never a non-zero exit that could block prompt submission.
    exit 0
}
