# Copilot CLI Hooks — Real Schema and the preToolUse Decision Contract

**Doc Type**: Dev Tools & MCP
**Tags**: Copilot CLI, Hooks, preToolUse, postToolUse, permissionDecision, Fail-Open, Schema
**Date Added**: 2026-07-06
**Reference**: https://docs.github.com/en/copilot/reference/hooks-reference

Copilot CLI hooks are JSON files under `.github/hooks/*.json` that run deterministic commands
at lifecycle points. This article documents the **actual** schema and decision contract,
verified against a working secrets-scan hook. (An earlier local article used a fictional
`"event"/"run"` format — that format does not exist.)

## Real Schema

Top level is `version` + `hooks`, keyed by lifecycle event (`preToolUse`, `postToolUse`),
each an array of command entries:

```json
{
  "version": 1,
  "hooks": {
    "preToolUse": [
      {
        "type": "command",
        "bash": "bash \".github/hooks/scripts/check-secrets.sh\"",
        "powershell": "powershell -NoProfile -File \".github/hooks/scripts/check-secrets.ps1\"",
        "cwd": ".",
        "timeoutSec": 10
      }
    ]
  }
}
```

- **`bash` / `powershell`** are **full command strings**, not script paths. The CLI runs the
  `powershell` field via `powershell -Command "<field>"`. A **bare path** there is a silent
  no-op that exits 0 → **fail-open ALLOW**. Always use explicit invocation:
  `powershell -NoProfile -File "<path>"` and `bash "<path>"`.
- **`cwd`** sets the working directory for the command. `cwd: "."` = git root, so relative
  script paths resolve on every machine — no absolute paths (critical for multi-dev repos).
- **`timeoutSec`**: on timeout the hook fails **open** (allow).

## preToolUse Decision Contract

The command receives a JSON payload on **stdin** describing the tool call. Real payload
fields (camelCase): `sessionId`, `timestamp`, `cwd`, `toolName` (e.g. `create`, `edit`),
`toolArgs` (a JSON **string** that needs a second parse).

Decision is read from **stdout**, and **only when the command exits 0**:

```json
{ "permissionDecision": "deny", "permissionDecisionReason": "Secret detected: AWS key" }
```

- `permissionDecision`: `"allow"` | `"deny"` | `"ask"`; `permissionDecisionReason` required
  for deny; optional `modifiedArgs`.
- **Exit 0 + empty stdout** = no decision = **allow**.
- **Non-zero exit (except 2)** = **crash → fail-closed deny** with the generic message
  `Denied by preToolUse hook (hook errored)`; **stdout is discarded**. So never deny via
  `exit 1` — emit the JSON and `exit 0`. Reserve non-zero exit for genuine crashes.
- **Exit 2** = warning; the run **continues** (not a deny for preToolUse).

## postToolUse

Runs after a tool completes. Uses a different, non-blocking contract (it cannot deny an
already-completed action); typical use is validation/warnings. Same invocation rules apply
(explicit `bash`/`powershell` command strings).

## Load Timing

- Hook **JSON configs** load once at session start → editing a `.json` requires a **restart**.
- Referenced **script files** are read at execution time → editing a `.ps1`/`.sh` takes effect
  on the next tool call, **no restart**.

## Example — Windows secret scanner (deny path)

```powershell
function Write-Deny {
    param([string]$Reason)
    [PSCustomObject]@{
        permissionDecision       = "deny"
        permissionDecisionReason = $Reason
    } | ConvertTo-Json -Compress | Write-Output
    exit 0   # deny via stdout + exit 0, NOT exit 1
}
```

## Related

- TM #106 — the two silent fail-open traps that motivated this article
- TM #105 — fail-open-on-crash fix that swallowed deliberate denies
