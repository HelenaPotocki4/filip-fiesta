# TM #108: Claude Code `UserPromptSubmit` Hooks — Relative Script Paths Are CWD-Dependent, Use `${CLAUDE_PROJECT_DIR}`

**Doc Type**: Teachable Moment
**Tags**: Claude Code, Hooks, UserPromptSubmit, PowerShell, CLAUDE_PROJECT_DIR, Working Directory
**Date Added**: 2026-07-06

______________________________________________________________________

## What Happened

Five personal `UserPromptSubmit` hooks in `.claude/settings.local.json`, each invoking a
PowerShell script with a relative path:

```json
"command": "powershell -NoProfile -File \".claude/hooks/inject-tool-map.ps1\""
```

These hooks had been firing successfully earlier in the same session (visible as
`UserPromptSubmit hook success` banners). Later in the *same* session, every one of them
started failing on every turn:

```text
UserPromptSubmit hook error
Failed with non-blocking status code: The argument '.claude/hooks/inject-tool-map.ps1' to
the -File parameter does not exist.
```

Running the exact same script directly via a shell tool, from the project root, succeeded with
exit code 0 — so the script content was never the problem.

## Root Cause

The hook subprocess's current working directory is **not guaranteed to be the project root**.
PowerShell resolves a relative `-File` path against whatever cwd the hook was actually spawned
with — which can differ from the directory the user launched `claude` from, or can be
inconsistent across different points in a session. A hook that works once and then fails later
in the same session is a symptom of exactly this: the path was never anchored to anything
guaranteed, it just happened to resolve some of the time.

## Fix

Claude Code sets an environment variable, `CLAUDE_PROJECT_DIR`, in every hook subprocess's
environment, specifically so hook commands don't have to guess at cwd. Anchor every relative
hook path to it:

```json
"command": "powershell -NoProfile -File \"${CLAUDE_PROJECT_DIR}/.claude/hooks/inject-tool-map.ps1\""
```

Do this for **every** hook command that references a repo-relative file path — not just the one
that happened to fail first. All five hooks in this session used the same relative-path pattern
and all five needed the same fix.

**Settings changes don't hot-reload.** After editing `.claude/settings.json` or
`.claude/settings.local.json`, the running `claude` session keeps using the config it started
with — the fix only takes effect after exiting and relaunching `claude`.

## Signals This Bug Is Present

- A hook that uses a bare relative path (no `${CLAUDE_PROJECT_DIR}` or absolute path) for a
  `-File`, script, or config argument.
- The hook worked earlier in the session (or in a prior session) and then started failing with
  a "path does not exist" error, with no change to the script file itself.
- Running the script manually from the project root succeeds — proving the script is fine and
  the invocation's cwd is the actual variable.

## Related

- `DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` — the broader pattern these hooks implement
  (fail-open, timeout-bounded subprocess hooks); this cwd issue is an orthogonal but easy-to-hit
  gotcha within that same pattern.
- Official docs: `https://code.claude.com/docs/en/hooks.md` — "Hook Subprocess Execution
  Environment" section documents `CLAUDE_PROJECT_DIR`.

## Source

Session 2026-07-06 — user reported `UserPromptSubmit hook error` for all 5 personal hooks
mid-session. Confirmed root cause and fix via the `claude-code-guide` agent against the official
hooks documentation; applied to all 5 commands in `.claude/settings.local.json`; verified fixed
after the user relaunched `claude` (no hook errors on the next turn).
