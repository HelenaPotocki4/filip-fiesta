# Deterministic Context Injection via UserPromptSubmit Hooks

**Doc Type**: Pattern

**Category**: Tools

**Tags**: UserPromptSubmit, Hooks, Claude Code, Fail-Open, Behavioral Enforcement, Opt-In, Context Injection, Live State

______________________________________________________________________

## When to Use

Apply this pattern when a rule's *text* has been revised multiple times without changing agent
behavior, and the missing ingredient is **presence at decision time** — not clearer wording.

This repo has two concrete instances:

- **Tool-routing map** (`docs/articles/tools/TOOL_ROUTING_MAP.md`) — six text-only revisions of
  `.claude/rules/task_assessment.md` (TM #73/#81/#87/#97/#103/#104) failed to make agents select
  specialized MCP tools over zero-friction built-ins. The fix was `.claude/hooks/inject-tool-map.ps1`,
  a `UserPromptSubmit` hook that force-injects a compact tool-routing block into context every turn.
- **Git-state banner** (`docs/articles/tools/GIT_STATE_BANNER.md`) — `.claude/rules/branch_before_edit.md`
  is this repo's most-violated rule (TM #78, plus a second incident after PR #378 where edits
  landed on `main` as "post-merge cleanup" with no branch re-check in between). The fix was
  `.claude/hooks/inject-git-state.ps1`, a `UserPromptSubmit` hook that force-injects a live
  branch/dirty/ahead banner when the state is noteworthy.

Use this pattern when:

- A rule depends on the agent *remembering* to check something (branch state, tool availability,
  environment state) before acting, and text-only reminders have already been tried and failed.
- The state to inject is cheap to compute fresh every turn (a local file read, a single bounded
  subprocess call) — not something requiring a network round-trip or expensive computation.
- You can tolerate "presence, not obedience" — see Honest Ceiling below — as the realistic ceiling
  of what this buys you.

Do **not** reach for this pattern first. It is the escalation after text-only rule revisions have
demonstrably failed, not a default authoring choice for every rule.

______________________________________________________________________

## The Pattern

### 1. A `UserPromptSubmit` hook force-injects context on every user message

Claude Code fires the `UserPromptSubmit` event once per user message, before the agent begins
acting on it. Whatever a registered hook writes to stdout is injected into the agent's context as
`additionalContext` for that turn — deterministically, without requiring the agent to fetch
anything or remember to check a rule file.

This is qualitatively different from static rule text in `.claude/rules/*.md`: rule text is
present at session start but competes for salience as the session grows, and depends on the agent
choosing to re-read it. A hook's output is re-delivered fresh, every single turn, regardless of
what else has happened in the session. This repo's own evidence for the distinction: six text-only
revisions of `task_assessment.md` did not change tool-selection behavior; one hook did.

### 2. Honest ceiling — this forces presence, not obedience

Injection guarantees the agent *sees* the state. It does not guarantee the agent *acts* on it. The
agent can read an injected banner naming a protected branch and still make an `Edit` call without
creating a feature branch first — nothing about `additionalContext` is a hard gate. Both shipped
hooks document this explicitly and identically: the tool-map hook's article calls it "forces
presence, not obedience... a hard gate is not achievable" and the git-state hook's article uses
the same phrase almost verbatim. State this ceiling in any article or spec that proposes this
pattern — do not oversell injection as enforcement.

### 3. Fail-open is mandatory, not a nice-to-have

A `UserPromptSubmit` hook that exits non-zero can block prompt submission entirely. Every code
path in the hook — success, "nothing noteworthy," and every error case (missing `.cwd`, malformed
stdin, missing file, malformed JSON, subprocess failure, unexpected exception) — must reach
`exit 0`. Both shipped hooks wrap their entire body in a `try { ... } catch { exit 0 }` and treat
that outer catch as the last line of defense, not the only line of defense: each individual
failure branch inside the `try` block also exits 0 explicitly, so the outer catch is a backstop,
not the primary mechanism.

### 4. Subprocess-spawning hooks need a hard timeout — `exit 0` alone does not protect you

If the hook only reads a local file (the tool-map hook reads `.claude/tool-map.local.json`),
`exit 0` on every path is sufficient — a file read cannot hang indefinitely.

If the hook spawns a subprocess (the git-state hook runs `git -C <cwd> --no-optional-locks status --porcelain=v2 --branch`), `exit 0` is not enough by itself: a **hung** subprocess (network-mounted
repo, misbehaving clean/smudge filter, FSMonitor/AV interception, a credential prompt waiting on
stdin) never returns control to the script, so the `exit 0` at the end of the script is never
reached — the hook blocks prompt submission indefinitely regardless of what the code says it will
eventually do.

The fix is a hard-bounded wait with a kill on timeout, using `System.Diagnostics.Process` directly
(not a pipeline cmdlet that can't cleanly bound wait time):

```powershell
$proc = [System.Diagnostics.Process]::Start($psi)
$outTask = $proc.StandardOutput.ReadToEndAsync()   # async drain avoids pipe-buffer deadlock
$null    = $proc.StandardError.ReadToEndAsync()

if (-not $proc.WaitForExit(2000)) {
    try { $proc.Kill() } catch { }
    exit 0                                          # git hung -> stay silent, never block
}
```

Note the async stream drain alongside the timeout: reading `StandardOutput` and `StandardError`
synchronously and sequentially risks a pipe-buffer deadlock on a large output (e.g. a very dirty
working tree) even before the timeout logic comes into play — both streams must be drained
concurrently while the timeout clock runs.

This is the single largest gotcha this pattern generalizes: a hook that "always exits 0" in its
own code can still stall the user's prompt indefinitely if it delegates to a subprocess and never
bounds how long it waits for that subprocess to return.

### 5. Injection budget — keep payloads compact, prefer silence over noise

`UserPromptSubmit` fires once per user message, and each firing's output persists in the
transcript. A long session accumulates one copy of the injected block per user message — this is
a real, if modest, context cost, not a free lunch.

Two different design choices manage this cost, matched to what each hook is injecting:

- **The tool-map hook always emits its routing block.** The content itself is the value being
  delivered every turn, capped at ~15-20 entries specifically so each copy stays cheap
  (`docs/articles/tools/TOOL_ROUTING_MAP.md` cites routing-quality research showing description-based
  routing degrades past ~20 tools and cliffs past ~40 — the cap is not arbitrary).
- **The git-state hook stays silent on a clean, in-sync feature branch.** Nothing needs flagging in
  the common case, so nothing is emitted — cost is paid only on turns where the state is actually
  worth surfacing (protected branch, dirty tree, unpushed commits, detached HEAD, no upstream).

Neither approach is universally "more correct" — pick silent-by-default when most turns have
nothing noteworthy to report, and always-emit when the injected content itself is the payload the
agent needs every turn.

### 6. Inject live state, recomputed every turn — never a cached snapshot

Both hooks recompute their state from scratch on every invocation: the git-state hook runs a fresh
`git status` every time rather than caching a branch name from an earlier turn; the tool-map hook
reads `.claude/tool-map.local.json` fresh off disk every time rather than embedding a value at hook
*registration* time. A cached snapshot looks exactly as authoritative as live state in the injected
text — an agent has no way to tell "this branch name was true 40 turns ago" from "this branch name
is true right now" — so a stale snapshot is actively worse than no injection at all: it produces
false confidence instead of an honest gap.

This is why the tool-map hook still has a staleness problem worth naming even though it reads
fresh from disk every turn: the *file* (`.claude/tool-map.local.json`) can itself go stale if the
available toolset changes and `/sync-tool-map` isn't re-run. The hook's live-read discipline
bounds the failure to "the file is out of date," which is visible and fixable (`/initialize`
surfaces it as a diagnostic), rather than "the hook is silently returning yesterday's answer,"
which is invisible.

______________________________________________________________________

## Example

Both shipped hooks follow the same skeleton — stdin parse → bounded work → build output only if
warranted → unconditional `exit 0`. Concrete Windows-specific rules baked into both (TM #39/#56):
invoke via `powershell -NoProfile -File`, not `-Command` (stdin only forwards correctly with
`-File`); use forward-slash paths; do not use `$USERPROFILE` for repo-tracked hook scripts.

There are two distinct "which directory" questions here, and they resolve differently
(TM #108, `TM_108_CLAUDE_CODE_HOOK_RELATIVE_PATH_CWD.md`):

1. **The `-File` argument's own path resolution**, done by PowerShell *before* the script starts
   running, against the hook subprocess's actual OS-level spawn cwd. This is **not** guaranteed
   to be the project root — a bare relative path here (`.claude/hooks/inject-x.ps1`) can silently
   fail with "the argument ... does not exist" depending on what cwd the subprocess happened to
   get. Anchor this with the `${CLAUDE_PROJECT_DIR}` environment variable, which Claude Code sets
   in every hook subprocess specifically to make this path reliable:
   `powershell -NoProfile -File "${CLAUDE_PROJECT_DIR}/.claude/hooks/inject-x.ps1"`.
1. **The stdin JSON payload's `.cwd` field**, read by the *already-running* script to locate other
   project-relative data files at runtime (e.g. the tool-map hook below builds `$mapPath` from
   `$payload.cwd`). This remains the correct source of truth for in-script path lookups — it is
   unrelated to and unaffected by issue #1 above, since by the time the script reads `$payload.cwd`
   it is already running successfully.

Do not use `$USERPROFILE` or any other fixed-path assumption for either case.

**Pure file-read hook** (`.claude/hooks/inject-tool-map.ps1` — no subprocess, no timeout needed):

```powershell
$stdinRaw = [Console]::In.ReadToEnd()
$payload  = $stdinRaw | ConvertFrom-Json -ErrorAction Stop
$cwd      = [string]$payload.cwd
$mapPath  = "$($cwd.TrimEnd('/','\'))/.claude/tool-map.local.json"

if (-not (Test-Path -LiteralPath $mapPath -PathType Leaf)) {
    Write-Output "Run /sync-tool-map to enable tool-routing guidance"
    exit 0
}
$map = Get-Content -LiteralPath $mapPath -Raw -Encoding UTF8 | ConvertFrom-Json
if ($map -and $map.text) { Write-Output $map.text } else { Write-Output "Run /sync-tool-map to enable tool-routing guidance" }
exit 0
```

**Subprocess-spawning hook** (`.claude/hooks/inject-git-state.ps1` — needs the hard timeout from
lesson 4):

```powershell
$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName  = 'git'
$psi.Arguments = "-C `"$cwd`" --no-optional-locks status --porcelain=v2 --branch"
$psi.RedirectStandardOutput = $true; $psi.RedirectStandardError = $true
$psi.UseShellExecute = $false; $psi.CreateNoWindow = $true

$proc = [System.Diagnostics.Process]::Start($psi)
$outTask = $proc.StandardOutput.ReadToEndAsync()
$null    = $proc.StandardError.ReadToEndAsync()

if (-not $proc.WaitForExit(2000)) { try { $proc.Kill() } catch { }; exit 0 }
$out = $outTask.Result
if ($proc.ExitCode -ne 0 -or -not $out) { exit 0 }   # non-repo / git error -> silent

# ... parse porcelain output, build banner only if noteworthy ...
if ($banner) { Write-Output $banner }
exit 0
```

Both scripts wrap their entire body in an outer `try { ... } catch { exit 0 }` as a backstop
against any unhandled exception — see lesson 3.

______________________________________________________________________

## Anti-Pattern

- **Relying on static rule-file text alone for behavior that must be deterministic.** Six
  revisions of `.claude/rules/task_assessment.md` and two documented `branch_before_edit.md`
  violations are this repo's own evidence that rule text competing for salience mid-session cannot
  reliably force a check the agent must remember to run. If a rule has been revised more than once
  for the same underlying miss, that is the signal to consider this pattern, not another wording
  pass.
- **A `UserPromptSubmit` hook that can exit non-zero.** Any code path that does not explicitly
  `exit 0` — an unguarded error, a missing catch block, a subprocess exit code passed straight
  through — risks blocking prompt submission for the user. This is not a graceful-degradation
  nice-to-have; it is the difference between an opt-in convenience feature and a hook that can
  break the product.
- **A hook that spawns a subprocess with no bounded timeout.** `exit 0` in the script's own code
  does not help if a hung child process never returns control to that code. Any hook that shells
  out (git, a CLI tool, a network client) needs an explicit `WaitForExit(<ms>)` plus a `Kill()` on
  timeout — not just a try/catch around the call.
- **A hook that injects a cached or stale snapshot instead of live state.** Embedding a value
  computed once (at registration time, at session start, or on a prior turn) and re-emitting it
  every turn produces text that looks exactly as authoritative as live state, with no signal to
  the agent that it might be wrong. This is worse than silence — a wrong "you are on branch X"
  banner can actively mislead a branch check rather than merely fail to help.

______________________________________________________________________

## Related Patterns

- `docs/articles/tools/GIT_STATE_BANNER.md` — the subprocess-spawning instance (timeout-bounded
  `git status`), enforcing `.claude/rules/branch_before_edit.md`.
- `docs/articles/tools/TOOL_ROUTING_MAP.md` — the pure-file-read instance (no timeout needed),
  enforcing `.claude/rules/task_assessment.md §Trigger 1`.
- `docs/specs/archive/GIT_STATE_INJECTION_HOOK_SPEC_IMPLEMENTED_2026-07-05.md` — full design
  rationale for the git-state hook, including the decision to keep it a separate script from the
  tool-map hook specifically so one hook's failure mode (a hung subprocess) can never block the
  other's (a pure file read).
- `docs/specs/archive/TOOL_ROUTING_MAP_CORE_SPEC_IMPLEMENTED_2026-07-05.md` — full design
  rationale for the tool-map hook, including the routing-cliff research behind the ~15-20-entry cap.
- `docs/articles/agents/AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md` — the broader layered
  enforcement decision framework (Layer A description-routing, Layer B salience placement, Layer C
  hooks) that this pattern's two instances both fill Layer C of; that article documents *when* to
  escalate to hooks, this article documents *how* to build one correctly once you do.
- `.claude/rules/branch_before_edit.md` / `.claude/rules/task_assessment.md` — the two rules each
  hook exists to enforce; neither rule's text was changed by adding its hook, per both specs'
  explicit scope notes.
