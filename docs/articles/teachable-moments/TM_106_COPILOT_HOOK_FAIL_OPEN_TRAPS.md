# TM #106 — Two Silent Fail-Open Traps in Copilot CLI preToolUse Hooks

**Doc Type**: Teachable Moment

**Severity**: High

**Date**: 2026-07-06

______________________________________________________________________

## What Happened

A merged secrets-scanning `preToolUse` hook (Copilot CLI, `.github/hooks/security.json` +

`check-secrets.ps1`/`.sh`) was proven to load at session start yet \*\*never actually block a

write containing a secret\*\* — it silently allowed everything. Two independent bugs, each a

distinct silent fail-*open*, were behind it.

**Bug #1 — bare script path in the hook JSON command field.** The hook config field looked like:

```json

{ "type": "command", "powershell": ".github/hooks/scripts/check-secrets.ps1", "cwd": "." }

```

The Copilot CLI executes that field via `powershell -Command "<field>"`. Under `-Command`, a

bare relative path is not an operator or a resolvable command in that context — PowerShell

produces **no output and exits 0**. Exit 0 with empty stdout = "no decision" = \*\*fail-open

ALLOW\*\*. The hook "ran" every time and approved every write. Verified empirically: FORM 1

(`-Command "<bare path>"`) → silent allow; FORM 2 (`powershell -NoProfile -File "<path>"`) →

correct deny.

**Bug #2 — deny via `exit 1`.** After the invocation was fixed, a live test showed

`Denied by preToolUse hook (hook errored)` — a generic error, not the helpful deny reason.

The script emitted correct `permissionDecision` JSON on stdout but then `exit 1`. Per the

official hooks reference, `preToolUse` stdout is parsed as a decision **only on exit 0**; any

non-zero exit (except 2) is treated as a \*\*crash → fail-closed deny with the generic message,

and the stdout reason is discarded\*\*. So the block "worked" but by the wrong mechanism and

with no usable reason shown.

## Root Cause

Both bugs share a shape: a hook that *appears* to run (no error surfaced) while its actual

decision signal is lost.

- **Bug #1**: the JSON `powershell`/`bash` field is a full command line passed to

  `-Command`, **not** a script path. A bare path there is a silent no-op. The mental model

  "the field names the script to run" is wrong — the field is *the command string*.

- **Bug #2**: the real decision contract is **exit 0 + stdout `permissionDecision` JSON**.

  Non-zero exit is the *crash* channel (fail-closed, generic message), not the *deny*

  channel. Denying via `exit 1` conflates "I decided to deny" with "I crashed."

## Why This Is Easy to Miss

A `preToolUse` hook has three outcomes that are visually indistinguishable at a glance: a

real allow, a fail-open allow (Bug #1), and a fail-closed "hook errored" deny (Bug #2). None

throws a visible error in the normal flow. The security value of the hook is entirely in a

path (a genuine secret write) that a casual smoke test of "does my session still work" never

exercises. The hook loading successfully at session start gives false confidence that it is

also *deciding* correctly.

## Prevention

- **Treat the hook `bash`/`powershell` field as a command line, never a script path.** Use

  explicit invocation: `powershell -NoProfile -File "<relative path>"` and

  `bash "<relative path>"`. Relative paths resolve because the hook's exec cwd is the value

  of the config `cwd` field (git root when `cwd: "."`) — no absolute paths needed, which

  matters for multi-dev / multi-machine repos.

- **Deny by emitting `permissionDecision` JSON on stdout and `exit 0`.** Reserve non-zero

  exit for genuine crashes (where fail-closed is correct and the generic message is

  acceptable). Never `exit 1` on a deliberate deny — the reason is discarded.

- **Always test the actual blocking path**, not just "session still works": feed the hook a

  payload that *should* be denied and confirm a clean deny *with the reason text*, plus a

  clean payload that should be allowed.

- **Know which edits need a restart.** Hook JSON configs load once at session start (editing

  `.json` requires a restart). Referenced script files are read at execution time (editing

  `.ps1`/`.sh` takes effect on the next tool call, no restart) — this is why the exit-code

  fix was live-testable but the invocation-form fix was not.

## Fix Applied

- `security.json` / `project-hooks.json`: every `powershell`/`bash` field changed from a

  bare path to explicit invocation (`powershell -NoProfile -File "..."`, `bash "..."`).

- `check-secrets.ps1` / `.sh`: the deny path now writes `permissionDecision` JSON to stdout

  and `exit 0`. Genuine crashes (`$ErrorActionPreference="Stop"` throw / missing interpreter)

  still exit non-zero → fail-closed deny, so security is preserved.

- Re-verified end-to-end: secret write → clean DENY with reason; clean file → ALLOWED.

## Relationship to TM #105

TM #105 covers the *shell-internal* half: a `|| RESULT=""` fallback in `check-secrets.sh`

conflated "python3 crashed" with "python3 reported a deny" because both are non-zero exits.

That TM is framed on the premise **"non-zero exit = deny."** This TM refines that premise:

per the hooks reference, non-zero exit is the *fail-closed crash* channel (generic "hook

errored", reason discarded), and the intended *decision* channel is **exit 0 + stdout JSON**.

TM #105 is correct about the crash-vs-deny conflation; this TM adds the invocation trap

(Bug #1, entirely uncovered) and the exact stdout/exit-0 decision contract (Bug #2).

## Source

Incident: 2026-07-06, BOSRetail (downstream of New-Project-Template) — secrets-scan hook from

PR #578 proven to silently allow. Both root causes found and live-verified this session.

Reference: https://docs.github.com/en/copilot/reference/hooks-reference

## Related

- TM #105 — Fail-Open-on-Crash fix swallowed deliberate denies (exit-code conflation)

- `.github/hooks/scripts/check-secrets.ps1` / `.sh` — the fixed scanners

- `.github/hooks/security.json` — the fixed hook config
