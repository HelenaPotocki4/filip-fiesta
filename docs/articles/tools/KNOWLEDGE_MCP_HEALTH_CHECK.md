# Knowledge-MCP Health Check — Reachability Banner (Opt-In)

**Doc Type**: Guide
**Tags**: UserPromptSubmit, Hooks, Fail-Open, Opt-In, Knowledge MCP, Reachability, tool_retry
**Date Added**: 2026-07-06

______________________________________________________________________

## What this is

A fully local, per-user, opt-in `UserPromptSubmit` hook that probes each registered Knowledge
MCP server and warns if any is unreachable — so the agent learns this from one cheap check
instead of discovering it via repeated failed `search_knowledge` calls (the retry-loop failure
mode `.claude/rules/tool_retry.md` exists to prevent).

**The probe target comes from `.mcp.json`, not from a hardcoded address.** `.mcp.json` is the
machine-local, gitignored file Claude Code itself reads to reach MCP servers — so reading the
target from there makes the health check agree with the agent's *actual* MCP connection by
construction. This matters because `.mcp.json`:

- can point at a **remote host** (a shared knowledge server on another machine), not just
  `127.0.0.1`;
- can register **multiple** knowledge servers (e.g. a `knowledge-local` and a `knowledge`
  pointing at different hosts);
- **differs per machine** — so a hardcoded `127.0.0.1:9130`, or a port re-derived from
  `knowledge-mcp-server/.env`, would probe the wrong endpoint the moment your setup isn't the
  default local one.

This instantiates the pattern documented in
`docs/articles/tools/DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md`, but with a materially
different risk profile than this repo's file-reading hooks (`inject-tool-map.ps1`,
`inject-git-state.ps1`, and any others under `.claude/hooks/` — check that directory for the
current list): it makes HTTP calls rather than reading a file, and — unlike those hooks — it
**warns on failure instead of staying silent**. Both departures are covered below.

**This is opt-in, not automatic.** An untouched checkout of this template ships none of this
active — the hook only runs if you register it yourself in your personal, gitignored
`.claude/settings.local.json` (Step 2 below). It also stays completely silent on any machine
whose `.mcp.json` registers no knowledge HTTP server (or has no `.mcp.json` at all) — the
feature simply doesn't apply there.

______________________________________________________________________

## Honest ceiling — read this before enabling

- **Forces presence, not obedience.** A warning that the server is down doesn't stop the agent
  from trying `search_knowledge` anyway — it just makes the failure predictable up front instead
  of discovered mid-task.
- **Inverted silence policy.** This repo's file-reading hooks all stay silent on their own
  failure/error path (a broken read must not be mistaken for "nothing to report"). This hook is
  the opposite: **success is silent, failure warns.** Reachability *is* the payload this hook
  exists to deliver — silence on a down server would defeat its entire purpose. `exit 0`
  (fail-open) is still absolute regardless of which branch fires; only the emit-vs-silent choice
  is asymmetric.
- **Bounded by a 1-second HTTP timeout per server**, not the ~2s subprocess timeout the
  git-state hook uses. A loopback call to a healthy local process responds in single-digit
  milliseconds, so 1 second fails fast with no realistic false-positive risk. Note: with
  multiple registered knowledge servers, timeouts are additive in the worst case (N genuinely
  hung servers → up to N seconds), though a connection-refused (server simply down) returns
  essentially instantly.
- **Silent unless `.mcp.json` registers a knowledge HTTP server.** No `.mcp.json`, an
  unparseable one, or one with no `knowledge`-named HTTP entry → complete silence, not even a
  fallback line. The feature scopes itself to whatever a given machine actually has registered.
- **Per-user-message cadence, not per-tool-call** — same as every other hook here, the probe
  runs once per user prompt, not once per MCP tool call.

______________________________________________________________________

## Step 1 — What the hook does

`.claude/hooks/inject-knowledge-mcp-health.ps1` (tracked in the repo) is registered as a
`UserPromptSubmit` hook. On every user prompt:

1. Reads the hook payload from stdin, extracts `.cwd`.
1. Reads `<cwd>/.mcp.json`. If it's missing or unparseable → exits 0 with no output.
1. Selects every `mcpServers` entry whose **name contains `knowledge`** (case-insensitive)
   **and** has an http `url`. `stdio` entries (no URL) and non-knowledge servers (e.g. Serena)
   are skipped. If none match → exits 0 silently (this machine doesn't use a knowledge MCP
   server over HTTP).
1. For each selected server, derives `<scheme>://<host:port>/about` from its registered `url`
   (the `/about` route is served on the same host:port as `/mcp`) and sends `GET` with a hard
   1-second timeout (`Invoke-WebRequest -TimeoutSec 1`). `/about` is a public, no-auth,
   zero-database-work endpoint, safe and cheap to call.
1. **200 OK → nothing for that server.** Any other outcome (non-200, timeout, connection
   refused) → that server is added to a warning line that names each unreachable server by its
   `.mcp.json` key and probe URL. All healthy → silent.
1. **Always exits 0** — a missing `.cwd`, a missing/malformed `.mcp.json`, an unparseable server
   URL, or any unexpected exception all fall through to the fail-open path; only a server's own
   probe success/failure determines whether it's named in the warning.

______________________________________________________________________

## Step 2 — Register the hook (opt-in, you do this yourself)

Add this as an entry in your personal `.claude/settings.local.json`'s `UserPromptSubmit` array —
alongside any other hooks you already have registered (do not replace them):

```json
"hooks": {
  "UserPromptSubmit": [
    {
      "hooks": [
        {
          "type": "command",
          "command": "powershell -NoProfile -File \"${CLAUDE_PROJECT_DIR}/.claude/hooks/inject-knowledge-mcp-health.ps1\""
        }
      ]
    }
  ]
}
```

The command uses a **project-relative path**, not `$USERPROFILE` — Claude Code executes hook
commands with the project root as the working directory.

`.claude/settings.local.json` is gitignored and machine-specific — this registration step is
never shipped active by the template; you opt in per machine.

______________________________________________________________________

## Copilot parity — N/A

Same as the other hooks: Copilot CLI has no `UserPromptSubmit`-equivalent auto-injection
mechanism, so there's nothing to mirror. Copilot users can still check server health manually —
`curl <the /mcp host:port from your .mcp.json>/about`, or open the dashboard directly.

______________________________________________________________________

**Related**: `docs/articles/tools/DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` ·
`docs/articles/tools/GIT_STATE_BANNER.md` · `docs/articles/tools/TOOL_ROUTING_MAP.md` ·
`docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` ·
`.claude/rules/tool_retry.md` · `.claude/hooks/inject-knowledge-mcp-health.ps1`
