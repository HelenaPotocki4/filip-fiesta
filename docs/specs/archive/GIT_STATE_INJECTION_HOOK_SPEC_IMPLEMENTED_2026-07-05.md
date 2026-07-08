# FEATURE: Git-State Injection Hook — Live Branch/Dirty/Ahead Banner

**Status**: Implemented (2026-07-05) — merged in PR #387
**Branch**: `feature/git-state-injection-hook`
**Estimated effort**: ~2-3h
**Created**: 2026-07-05

> **Implementation note (2026-07-05)**: The hook script itself
> (`.claude/hooks/inject-git-state.ps1`) was built and tested prior to this spec being written;
> this document formalizes the already-implemented design for the record, alongside the setup
> doc, indexing, and changelog/version bookkeeping. The hook is **not** registered in this
> machine's `settings.local.json` — registration remains an explicit per-user opt-in step.

---

## Problem Statement

`.claude/rules/branch_before_edit.md` is this repo's most-violated rule. Its own Source section
records two incidents: TM #78 (June 2026) and a second violation on 2026-07-05, after merging
PR #378, where `git checkout main && git pull` ran correctly but two subsequent `Edit` calls
landed directly on `main` as "post-merge cleanup" with no branch re-check in between.

The rule fires at the edit boundary but depends entirely on the agent *remembering* to run
`git branch --show-current` before that first edit. A text-only rule cannot force that
recollection — the same category of failure that six revisions of `task_assessment.md`
(TM #73/#81/#87/#97/#103/#104) already document for tool-selection behavior.

## Design — Separate Opt-In Hook

`.claude/hooks/inject-git-state.ps1` (already built, do not modify) is a `UserPromptSubmit`
hook, sibling to `.claude/hooks/inject-tool-map.ps1` (v2.49.36), that injects live git state
into context on every user prompt — but only when something is noteworthy.

**Why a separate hook, not folded into the tool-map hook**: different cadence and failure mode.
The tool-map hook is a pure local file read (fast, can't hang). This hook spawns a `git`
subprocess every turn — a hung git (network-mounted repo, misbehaving clean/smudge filter,
FSMonitor/AV interception, credential prompt) must not be able to stall the tool-map injection
too. Isolating the two means one failing mode never blocks the other.

**Single git call**: `git -C <cwd> --no-optional-locks status --porcelain=v2 --branch` returns
branch name, upstream presence, ahead/behind counts, and dirty-file count in one invocation.
`--no-optional-locks` avoids `index.lock` contention (precedent:
`.claude/templates/statusline-command.ps1`).

**Hard ~2s subprocess timeout**: `--no-optional-locks` prevents lock contention but not a truly
*hung* git process. Because this hook runs a subprocess every prompt (unlike the tool-map
hook's pure file read), an unbounded call could block prompt submission indefinitely — the exact
failure `exit 0` exists to prevent, except `exit 0` can't help if git never returns control. The
hook uses `System.Diagnostics.Process` with `WaitForExit(2000)`; on timeout it kills the child
process, emits nothing, and exits 0.

**Silent when clean, on request**: the user's explicit choice. A clean, in-sync feature branch
produces no output at all — cost is paid only on turns where something is actually worth
flagging. A top-of-file `$AlwaysShowBranch = $false` toggle exists for anyone who wants a
neutral branch-name line on every turn instead.

**Protected list hardcoded**: `$Protected = @('main', 'master')` as a top-of-file constant. A
configurable/file-based list would add per-turn file I/O to a hook whose entire design goal is
one git call. The one-line edit point is documented in the setup guide.

**No `gh`/PR field, no network call**: a per-turn network round-trip is not acceptable cost for
this hook. Git-state only.

**Fail-open, unconditionally**: every non-noteworthy state and every error path (missing `.cwd`,
malformed stdin, git not on PATH, non-zero git exit, timeout, non-repo) emits **nothing** and
exits 0. This differs from the tool-map hook's skeleton, which writes a fallback line on a
missing map file — a broken git read must be invisible, not noisy.

## Banner Formats (Precedence Order)

1. **Detached HEAD**: `⚠ git-state: DETACHED HEAD at <oid8> — not on a branch; new commits can
   be lost. Protected check N/A.` (+ dirty-count clause if applicable)
2. **Protected branch** (always, even if clean): `⚠ git-state: on PROTECTED branch '<branch>' —
   per branch_before_edit, create a feature branch before your first Edit/Write.` (+ working-tree
   clause if dirty/ahead/behind)
3. **Feature branch, no upstream**: `⚠ git-state: '<branch>' — no upstream set (branch not
   pushed yet)` (+ dirty clause)
4. **Feature branch, upstream, noteworthy** (dirty>0 OR ahead>0 OR behind>0): `⚠ git-state: '<branch>' — `
   joined nonzero clauses (uncommitted files / unpushed commits ahead / commits behind). Behind-only
   (branch purely behind upstream — needs a pull) triggers on its own.
5. **Feature branch, clean, in sync**: emit nothing (default), or if `$AlwaysShowBranch`, a
   neutral no-`⚠` line naming the branch and upstream.
6. **Non-repo / git error / timeout**: emit nothing.

## Honest Ceiling

- **Presence, not obedience.** The banner is reliably injected when noteworthy; nothing forces
  the agent to act on it. Same limitation as the tool-routing-map hook (TOOL_ROUTING_MAP.md) and
  the same limitation every text-only revision of `branch_before_edit.md` already carries — this
  is a probability increase, not a hard gate.
- **Per-user-message cadence.** `UserPromptSubmit` fires once per user message. A prompt that
  drives many tool calls gets the banner injected once, at the top of that turn.
- **Silent-when-clean bounds the cost.** Because the hook emits nothing on a clean, in-sync
  feature branch, the context/transcript cost of this hook is paid only on turns where the
  git state is actually worth surfacing — unlike a hook that injects every turn regardless of
  state.
- **Opt-in only.** Ships inactive; a consumer must register it themselves in gitignored
  `.claude/settings.local.json`.

## Explicit Scope Notes

- **No Copilot mirror.** `.claude/rules/skill_mirror_sync.md` scopes mirror obligations to
  `.claude/skills/*` only — this is a bare hook, not a skill. Copilot CLI has no
  `UserPromptSubmit`-equivalent mechanism regardless.
- **No `.gitignore` change.** The hook generates no per-user file (unlike the tool-map hook's
  `.claude/tool-map.local.json`) — its only per-user artifact is the registration line inside
  already-gitignored `.claude/settings.local.json`.
- **No new skill.** Nothing about this feature needs a slash-command entry point; the hook is
  either registered or it isn't.

## Verification

**A — fail-open (always exit 0; error/non-noteworthy cases silent):** pipe payloads to
`powershell -NoProfile -File .claude/hooks/inject-git-state.ps1` and confirm `$LASTEXITCODE`==0
+ empty stdout for: non-repo `.cwd`, empty stdin, malformed JSON, `{"foo":1}` (no `.cwd`), and a
simulated slow/hung `git` on PATH (confirm the hook returns within ~2s, kills the child process,
and emits nothing).

**B — each git state** (point `.cwd` at throwaway clones/worktrees): clean feature branch in
sync → no output; `main`/`master` → protected banner (including when clean); dirty working tree
→ dirty-count banner; local commit not pushed → unpushed-ahead banner; new branch without `-u`
→ no-upstream banner; detached HEAD (`git checkout <sha>`) → detached banner; unborn branch
(fresh `git init`, no commits) → flows through the protected or no-upstream path without
crashing; `$AlwaysShowBranch=$true` → clean feature branch emits the neutral no-`⚠` line.

**C — live end-to-end**: register the hook as a second entry in the existing `UserPromptSubmit`
array in `.claude/settings.local.json` (alongside the tool-map hook, not replacing it); restart
Claude Code; confirm the protected banner appears on `main`, disappears on a clean feature
branch (while the tool-map line still injects, proving coexistence), and reappears after making
an edit.

## Critical Files

| File | Role |
|---|---|
| `.claude/hooks/inject-git-state.ps1` | The hook (already built, tracked, opt-in — not touched by this spec) |
| `docs/articles/tools/GIT_STATE_BANNER.md` | Setup doc (new, this spec) |
| `docs/specs/pending/INDEX.md` | Registration row (this spec) |
| `docs/articles/INDEX.md` | Indexing row + count bumps |
| `docs/CONTENT_MAP.md` | Indexing row |
| `TEMPLATE_CHANGELOG.md` + 4 version files | Per `changelog_version_update.md` |
| `.claude/rules/branch_before_edit.md` | The rule this hook serves as an enforcement mechanism for — not edited by this spec |
| `.claude/hooks/inject-tool-map.ps1` | Sibling hook — coexistence precedent, not edited |

## Out of Scope

- Any change to `.claude/hooks/inject-git-state.ps1` itself (already built and tested).
- Any change to `.claude/rules/branch_before_edit.md`'s rule text — this feature is framed as
  its enforcement mechanism, not a rewrite.
- A Copilot mirror, a `.gitignore` entry, or a new skill — see Explicit Scope Notes above.
- Auto-registering the hook in tracked `.claude/settings.json` — opt-in via gitignored
  `.claude/settings.local.json` is the deliberate, permanent design, not a placeholder.

## Implementation Checklist

- [x] `.claude/hooks/inject-git-state.ps1` built and tested (pre-existing at spec-write time)
- [x] `docs/specs/pending/GIT_STATE_INJECTION_HOOK_SPEC.md` written + registered in
      `docs/specs/pending/INDEX.md`
- [x] `docs/articles/tools/GIT_STATE_BANNER.md` written
- [x] `docs/articles/INDEX.md` + `docs/CONTENT_MAP.md` indexed
- [x] `TEMPLATE_CHANGELOG.md` entry + all 4 version files bumped
- [x] Step 3.6 (`.claude/AI_INIT.md`) and Step 4d (`docs/instructions/AI_INIT.md`) pointers
      generalized to cover both injection hooks
- [ ] Reviewer pass (executable hook touches = code PR), then PR — do not merge without explicit
      approval
- [ ] Local opt-in registration in `settings.local.json` + Verification C, run by the user
- [ ] On merge: move this spec to `docs/specs/archive/` with `_IMPLEMENTED_YYYY-MM-DD`, update
      `docs/specs/pending/INDEX.md`
