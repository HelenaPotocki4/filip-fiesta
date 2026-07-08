# Force UTF-8 output so emojis reach Claude Code's status bar correctly
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$ErrorActionPreference = 'SilentlyContinue'

$raw = $input | Out-String
if (-not $raw) { return }
try { $j = $raw | ConvertFrom-Json } catch { return }

# ── ANSI helpers ──
$esc     = [char]27
$CYAN    = "$esc[36m"
$GREEN   = "$esc[32m"
$YELLOW  = "$esc[33m"
$RED     = "$esc[31m"
$MAGENTA = "$esc[35m"
$DIM     = "$esc[2m"
$BOLD    = "$esc[1m"
$RESET   = "$esc[0m"

function rgb { param($r,$g,$b); return "$esc[38;2;${r};${g};${b}m" }

# ── Emoji via code points (PS 5.1 compatible) ──
$iGreen  = [char]::ConvertFromUtf32(0x1F7E2)  # 🟢
$iBolt   = [char]0x26A1                        # ⚡
$iFire   = [char]::ConvertFromUtf32(0x1F525)  # 🔥
$iAlert  = [char]::ConvertFromUtf32(0x1F6A8)  # 🚨
$iLeaf   = [char]::ConvertFromUtf32(0x1F33F)  # 🌿
$iRobot  = [char]::ConvertFromUtf32(0x1F916)  # 🤖
$iFolder = [char]::ConvertFromUtf32(0x1F4C1)  # 📁
$iClock  = [char]0x23F0                        # ⏰
$iBlock  = [char]0x2588                        # █
$iEmpty  = [char]0x2591                        # ░

# ── Invariant culture for number formatting ──
$ic = [System.Globalization.CultureInfo]::InvariantCulture

# ── Parse fields ──
$model    = if ($j.model.display_name) { $j.model.display_name } else { 'Unknown' }
$used     = $j.context_window.used_percentage
$cost     = $j.cost.total_cost_usd
$linesAdd = $j.cost.total_lines_added
$linesDel = $j.cost.total_lines_removed
$cwd      = $j.workspace.current_dir

# ── Git info ──
$branch = ''
$repo   = ''
if ($cwd) {
    $branch   = & git -C $cwd --no-optional-locks symbolic-ref --short HEAD 2>$null
    $toplevel = & git -C $cwd --no-optional-locks rev-parse --show-toplevel 2>$null
    if ($toplevel) { $repo = (Split-Path $toplevel -Leaf) }
}

# ── Context bar: RGB gradient, 20 blocks ──
$BAR_WIDTH = 20

if ($null -ne $used) {
    $used_int = [int][math]::Round($used)
    $filled   = [int][math]::Round($used_int * $BAR_WIDTH / 100)

    $bar = ''
    for ($i = 0; $i -lt $BAR_WIDTH; $i++) {
        $pos = if ($BAR_WIDTH -gt 1) { $i * 100.0 / ($BAR_WIDTH - 1) } else { 0 }

        if ($pos -le 50) {
            $r = [int](0   + 220 * $pos / 50)
            $g = 200
            $b = [int](80  -  80 * $pos / 50)
        } else {
            $adj = $pos - 50
            $r = 220
            $g = [int](200 - 160 * $adj / 50)
            $b = [int](0   +  20 * $adj / 50)
        }

        if ($i -lt $filled) { $bar += "$(rgb $r $g $b)$iBlock" }
        else                 { $bar += "$esc[38;2;60;60;60m$iEmpty" }
    }
    $bar += $RESET

    $statusEmoji = if    ($used_int -ge 90) { $iAlert }
                   elseif ($used_int -ge 70) { $iFire }
                   elseif ($used_int -ge 20) { $iBolt }
                   else                      { $iGreen }

    $pctColor = if    ($used_int -ge 90) { $RED }
                elseif ($used_int -ge 70) { $YELLOW }
                else                      { $GREEN }

    $ctx_part = "$statusEmoji $bar ${pctColor}${used_int}%${RESET}"
} else {
    $emptyBar = "$esc[38;2;60;60;60m" + ($iEmpty * $BAR_WIDTH) + $RESET
    $ctx_part = "$iGreen $emptyBar --%"
}

# ── Cost ──
$costVal   = if ($null -ne $cost) { $cost } else { 0 }
$cost_part = "${YELLOW}`$" + $costVal.ToString('0.00', $ic) + "${RESET}"

# ── Velocity ──
$a = if ($null -ne $linesAdd) { $linesAdd } else { 0 }
$d = if ($null -ne $linesDel) { $linesDel } else { 0 }
$velocity = "${GREEN}+${a}${RESET} ${RED}-${d}${RESET}"

# ── Rate limit reset times (Pro/Max only — absent for API keys) ──
function Format-ResetTime {
    param($epochSeconds)
    if ($null -eq $epochSeconds) { return $null }
    $now       = [DateTimeOffset]::UtcNow
    $resetTime = [DateTimeOffset]::FromUnixTimeSeconds([long]$epochSeconds)
    $diff      = $resetTime - $now
    if ($diff.TotalSeconds -le 0) { return "${GREEN}now${RESET}" }
    $h   = [int]$diff.TotalHours
    $min = $diff.Minutes
    if ($h -gt 0) { return "${DIM}${h}h ${min}min${RESET}" }
    else          { return "${DIM}${min}min${RESET}" }
}

$rl5h  = $j.rate_limits.five_hour
$rl7d  = $j.rate_limits.seven_day
$line3 = $null

if ($null -ne $rl5h -or $null -ne $rl7d) {
    $parts = @()

    if ($null -ne $rl5h) {
        $pct5   = if ($null -ne $rl5h.used_percentage) { [int][math]::Round($rl5h.used_percentage) } else { $null }
        $reset5 = Format-ResetTime $rl5h.resets_at
        $c5     = if ($null -ne $pct5 -and $pct5 -ge 80) { $RED } elseif ($null -ne $pct5 -and $pct5 -ge 50) { $YELLOW } else { $GREEN }
        $s5     = if ($null -ne $pct5) { "${c5}${pct5}%${RESET}" } else { "${DIM}--%${RESET}" }
        $r5     = if ($reset5) { " resets in $reset5" } else { '' }
        $parts += "${iClock} ${BOLD}5h${RESET} $s5$r5"
    }

    if ($null -ne $rl7d) {
        $pct7   = if ($null -ne $rl7d.used_percentage) { [int][math]::Round($rl7d.used_percentage) } else { $null }
        $reset7 = Format-ResetTime $rl7d.resets_at
        $c7     = if ($null -ne $pct7 -and $pct7 -ge 80) { $RED } elseif ($null -ne $pct7 -and $pct7 -ge 50) { $YELLOW } else { $GREEN }
        $s7     = if ($null -ne $pct7) { "${c7}${pct7}%${RESET}" } else { "${DIM}--%${RESET}" }
        $r7     = if ($reset7) { " resets in $reset7" } else { '' }
        $parts += "${BOLD}7d${RESET} $s7$r7"
    }

    $line3 = $parts -join "  ${DIM}|${RESET}  "
}

# ── Line 1: repo + branch ──
$line1 = ''
if ($repo)   { $line1 += "${BOLD}${YELLOW}${iFolder} ${repo}${RESET}" }
if ($branch) { $line1 += "$(if ($line1) { '  ' })${BOLD}${CYAN}${iLeaf} (${branch})${RESET}" }
if (-not $line1) { $line1 = "${DIM}${cwd}${RESET}" }

# ── Line 2: context bar | cost | velocity | model ──
$line2 = "$ctx_part  ${DIM}|${RESET}  $cost_part  ${DIM}|${RESET}  $velocity  ${DIM}|${RESET}  ${MAGENTA}${iRobot} ${model}${RESET}"

$line1
$line2
if ($line3) { $line3 }
