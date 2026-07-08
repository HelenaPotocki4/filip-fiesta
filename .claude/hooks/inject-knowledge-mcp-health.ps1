# inject-knowledge-mcp-health.ps1
#
# Claude Code UserPromptSubmit hook — warns if a registered Knowledge MCP server is unreachable.
# Companion to inject-tool-map.ps1 / inject-git-state.ps1 (and any others under .claude/hooks/).
# Pattern: docs/articles/tools/DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md
# Setup doc: docs/articles/tools/KNOWLEDGE_MCP_HEALTH_CHECK.md
#
# Purpose: let the agent learn a Knowledge MCP server is down from one cheap probe instead of
# discovering it via failed search_knowledge calls (avoiding a tool_retry.md-style retry loop).
#
# Behavior (all mandatory — do not weaken):
#   - Read stdin JSON, take `.cwd` from the parsed payload (NOT a hardcoded/$USERPROFILE path).
#   - SOURCE OF TRUTH is "<cwd>/.mcp.json" — the SAME machine-local, gitignored registration
#     Claude Code itself uses to reach MCP servers. This is deliberately NOT re-derived from
#     knowledge-mcp-server/.env or a hardcoded 127.0.0.1:9130, because .mcp.json can point at a
#     REMOTE host (e.g. a shared server), can register MULTIPLE knowledge servers, and differs
#     per machine. Reading the probe target from .mcp.json makes the health check agree with the
#     agent's actual MCP connection by construction, on every PC.
#   - GUARD: parse .mcp.json's `mcpServers`; select every entry whose NAME contains "knowledge"
#     (case-insensitive) AND that has an http `url`. If .mcp.json is missing/unparseable, or no
#     such server is registered, exit 0 with NO output — this feature simply doesn't apply here.
#     (This replaces the old local-`server.py` guard, which wrongly skipped consumer-only
#     machines that connect to a remote knowledge server without a local server checkout.)
#   - For each selected server, derive its base authority from the registered `url` and probe
#     GET <scheme>://<host:port>/about with a HARD 1-second timeout each (Invoke-WebRequest
#     -TimeoutSec — native HTTP timeout, no manual Process+Kill dance). /about is a public,
#     no-auth, zero-DB-work endpoint on the same host:port as the /mcp route.
#   - ASYMMETRIC SILENCE POLICY (deliberate departure from the other hooks): on success (200),
#     stay SILENT — healthy is the common case. On failure (timeout, connection refused, non-200),
#     EMIT A WARNING naming which server and URL — unlike inject-git-state.ps1 (where a failed git
#     call is invisible because the git STATE is the payload), THIS hook's entire value IS
#     reachability, so silence on failure would defeat its purpose.
#   - ALWAYS exit 0 regardless of the emit-vs-silent choice above — fail-open is absolute.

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

    # --- source of truth: <cwd>/.mcp.json (machine-local, gitignored) -----------------------
    $mcpPath = "$cwd/.mcp.json"
    if (-not (Test-Path -LiteralPath $mcpPath -PathType Leaf)) { exit 0 }

    $mcp = $null
    try {
        $mcp = Get-Content -LiteralPath $mcpPath -Raw -Encoding UTF8 -ErrorAction Stop | ConvertFrom-Json -ErrorAction Stop
    } catch { exit 0 }   # malformed .mcp.json -> can't determine targets -> stay silent
    if (-not $mcp -or -not $mcp.mcpServers) { exit 0 }

    # --- select knowledge http servers: name contains "knowledge" AND has a url -------------
    $targets = @()   # list of [pscustomobject]@{ Name; Url } to probe
    foreach ($prop in $mcp.mcpServers.PSObject.Properties) {
        $name = $prop.Name
        if ($name -notmatch '(?i)knowledge') { continue }
        $entry = $prop.Value
        $url = $null
        if ($entry -and $entry.url) { $url = [string]$entry.url }
        if (-not $url) { continue }   # stdio (no url) or malformed entry -> skip
        $targets += [pscustomobject]@{ Name = $name; Url = $url }
    }
    if ($targets.Count -eq 0) { exit 0 }   # no knowledge http server registered -> silent

    # --- probe each; collect the unreachable ones -------------------------------------------
    $down = @()
    foreach ($t in $targets) {
        # Derive <scheme>://<authority>/about from the registered /mcp url. Authority keeps the
        # port (e.g. "betzagbcdev04:9130"); /about is served on the same host:port as /mcp.
        $probe = $null
        try {
            $uri = [System.Uri]$t.Url
            $probe = "$($uri.Scheme)://$($uri.Authority)/about"
        } catch { $probe = $null }
        if (-not $probe) { continue }   # unparseable url -> can't probe -> skip (don't false-alarm)

        try {
            $resp = Invoke-WebRequest -Uri $probe -Method Get -TimeoutSec 1 -UseBasicParsing -ErrorAction Stop
            if ($resp.StatusCode -ne 200) {
                $down += "'$($t.Name)' at $probe (HTTP $($resp.StatusCode))"
            }
            # 200 OK -> healthy -> nothing to report for this server
        }
        catch {
            $down += "'$($t.Name)' at $probe"
        }
    }

    if ($down.Count -gt 0) {
        $banner = [char]0x26A0 + " Knowledge MCP unreachable: " + ($down -join '; ') +
                  " - those MCP tool calls will fail; use file-based fallbacks instead."
        Write-Output $banner
    }
    exit 0
}
catch {
    # Fail open unconditionally — never a non-zero exit that could block prompt submission.
    exit 0
}
