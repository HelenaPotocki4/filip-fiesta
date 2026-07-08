# Git-State Banner — Live Branch/Dirty/Ahead Injection (Opt-In)

**Doc Type**: Guide
**Tags**: UserPromptSubmit, Hooks, Fail-Open, Git, branch_before_edit, Opt-In
**Date Added**: 2026-07-05

______________________________________________________________________

## What this is

A fully local, per-user, opt-in mechanism that force-injects a one-line git-state banner into
Claude Code's context on every user-prompt submission — but only when something is noteworthy
(on a protected branch, dirty working tree, unpushed commits, detached HEAD, or no upstream). It
exists to counter `.claude/rules/branch_before_edit.md` — this repo's most-violated rule, by its
own Source section's record (TM #78, and a second incident on 2026-07-05 after merging PR #378
where edits landed on `main` as "post-merge cleanup" with no branch re-check in between). The
rule fires at the edit boundary but depends on the agent *remembering* to check the branch; this
hook makes the branch state unavoidable at the decision point instead.

**This is opt-in, not automatic.** An untouched checkout of this template ships none of this
active — the hook only runs if you register it yourself in your personal, gitignored
`.claude/settings.local.json` (Step 2 below). It is a sibling to the already-shipped
tool-routing-map hook (`docs/articles/tools/TOOL_ROUTING_MAP.md`) — both can be registered
together under one `UserPromptSubmit` group.

Full design rationale: `docs/specs/pending/GIT_STATE_INJECTION_HOOK_SPEC.md`.

______________________________________________________________________

## Honest ceiling — read this before enabling

- **Forces presence, not obedience.** The banner is reliably injected whenever the git state is
  noteworthy; nothing forces the agent to act on it. This raises the probability of a branch
  check happening before an edit — it is not a hard gate, and nothing describable in a banner
  line can be.
- **Silent when clean, so cost is only on flagged turns.** Unlike a hook that injects on every
  turn regardless of state, this hook emits nothing on a clean, in-sync feature branch. The
  context/transcript cost of this feature is paid only when there is actually something worth
  surfacing (protected branch, dirty tree, unpushed work, detached HEAD, or no upstream).
- **Per-user-message cadence, not per-tool-call.** `UserPromptSubmit` fires once per user
  message, not once per assistant/tool turn. A prompt that drives many tool calls gets the
  banner injected once, at the top of that turn.
- **Only as fresh as the last prompt.** The git state is captured at the moment the hook runs
  (start of that user turn) — if the tree changes mid-turn (an agent commits, then keeps
  editing), the banner doesn't update again until the next user message.

______________________________________________________________________

## Step 1 — What the hook does

`.claude/hooks/inject-git-state.ps1` (tracked in the repo, already built and tested) is
registered as a `UserPromptSubmit` hook. On every user prompt:

1. Reads the hook payload from stdin, extracts `.cwd`.
1. Runs **one** git call: `git -C <cwd> --no-optional-locks status --porcelain=v2 --branch`,
   bounded by a **hard ~2 second timeout**. `--no-optional-locks` avoids `index.lock`
   contention; the timeout exists because this hook — unlike the tool-map hook's pure file
   read — spawns a subprocess every turn, and an unbounded git call (network-mounted repo, bad
   clean/smudge filter, FSMonitor/AV interception, credential prompt) could otherwise block
   prompt submission indefinitely.
1. Parses branch name, upstream presence, ahead/behind counts, and dirty-file count from the
   porcelain v2 output.
1. Builds a banner **only if noteworthy**: protected branch (`main`/`master`), detached HEAD,
   dirty working tree, ahead of or behind upstream, or no upstream set. A clean, in-sync feature
   branch produces no output.
1. **Always exits 0** — on any error (missing `.cwd`, malformed stdin, git not on PATH, git
   timeout, non-zero git exit, non-repo), the hook emits **nothing** and exits 0. Unlike the
   tool-map hook there is no fallback line on failure — a broken or slow git read must be
   invisible, not noisy.

______________________________________________________________________

## Step 2 — Register the hook (opt-in, you do this yourself)

If you have **not** yet enabled the tool-routing-map hook, add this block to your personal
`.claude/settings.local.json` under `hooks`:

```json
"hooks": {
  "UserPromptSubmit": [
    {
      "hooks": [
        {
          "type": "command",
          "command": "powershell -NoProfile -File \"${CLAUDE_PROJECT_DIR}/.claude/hooks/inject-git-state.ps1\""
        }
      ]
    }
  ]
}
```

**If you already have the tool-routing-map hook registered**, add this as a **second entry** in
the same `UserPromptSubmit` array — do not replace the existing tool-map entry:

```json
"hooks": {
  "UserPromptSubmit": [
    {
      "hooks": [
        {
          "type": "command",
          "command": "powershell -NoProfile -File \"${CLAUDE_PROJECT_DIR}/.claude/hooks/inject-tool-map.ps1\""
        }
      ]
    },
    {
      "hooks": [
        {
          "type": "command",
          "command": "powershell -NoProfile -File \"${CLAUDE_PROJECT_DIR}/.claude/hooks/inject-git-state.ps1\""
        }
      ]
    }
  ]
}
```

Both hooks run independently on the same `UserPromptSubmit` event — their outputs are separate
`additionalContext` blocks, and a slow/hung git call in one cannot stall the other (this is the
reason they are separate scripts rather than one combined hook).

The command uses a **project-relative path** (`.claude/hooks/inject-git-state.ps1`), not
`$USERPROFILE` — Claude Code executes hook commands with the project root as the working
directory, and this script is tracked in the project's own `.claude/hooks/`, not your home
directory.

`.claude/settings.local.json` is gitignored and machine-specific — this registration step is
never shipped active by the template; you opt in per machine.

______________________________________________________________________

## Step 3 — Silent-when-clean + the `$AlwaysShowBranch` toggle

By design, the hook emits nothing when you're on a clean, in-sync feature branch — the common
case, where nothing needs flagging. Two top-of-file constants in
`.claude/hooks/inject-git-state.ps1` control this:

```powershell
$Protected       = @('main', 'master')   # one-line edit point for the protected-branch list
$AlwaysShowBranch = $false               # flip to $true for a neutral branch line even when clean
```

- **`$Protected`** — the hardcoded list of branch names treated as protected. Edit this single
  array if your project uses a different primary-branch name (e.g. `develop`, `trunk`). A
  config-file-based list was deliberately rejected — it would add per-turn file I/O to a hook
  whose whole design point is a single git call.
- **`$AlwaysShowBranch`** — set to `$true` if you want a neutral, non-warning line (`git-state: on '<branch>' — clean, in sync with <upstream>.`) injected even when nothing is noteworthy,
  instead of complete silence.

______________________________________________________________________

## Copilot parity — N/A

Copilot CLI has no `UserPromptSubmit`-equivalent auto-injection mechanism, so there is nothing
to mirror. This is a bare hook script, not a skill — `.claude/rules/skill_mirror_sync.md` scopes
mirror obligations to `.claude/skills/*` only, and does not apply here. Copilot users get none of
this feature; there is no manual-reference substitute the way there is for the tool-routing map,
since git branch state is trivially checked with `git status` directly.

______________________________________________________________________

**Related**: `docs/specs/pending/GIT_STATE_INJECTION_HOOK_SPEC.md` ·
`.claude/hooks/inject-git-state.ps1` · `docs/articles/tools/TOOL_ROUTING_MAP.md` ·
`.claude/rules/branch_before_edit.md`
