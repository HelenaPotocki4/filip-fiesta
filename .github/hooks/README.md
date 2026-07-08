# Copilot Hooks

This directory contains **Copilot agent hooks** — shell commands that execute at specific
lifecycle points during a Copilot CLI or Copilot cloud agent session.

**Official docs**: <https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-hooks>

---

## What Are Hooks?

Unlike agent skills (which Copilot *chooses* to use), hooks execute **deterministically** at
their configured lifecycle event — they cannot be skipped.

Use hooks to:
- **Block dangerous operations** (`preToolUse` — deny tool calls that match a policy)
- **Prevent credential leaks** (scan file writes for secret patterns)
- **Audit logging** (record session start/end, tools used)
- **Enforce coding standards** (run a linter after every file edit)

---

## File Structure

```
.github/hooks/
├── README.md                          ← This file
├── security.json                      ← preToolUse: scans writes for secrets/credentials
├── block-main-commits.json            ← preToolUse: denies git commit/push while on main
├── localization-guard.json.example    ← postToolUse EXAMPLE — inert until copied to .json
├── test-existence-check.json.example  ← postToolUse EXAMPLE — inert until copied to .json
└── scripts/
    ├── check-secrets.{sh,ps1}           ← security.json's implementation
    ├── block-main-commits.{sh,ps1}      ← block-main-commits.json's implementation
    ├── localization-guard.{sh,ps1}      ← localization-guard.json.example's implementation
    ├── test-existence-check.{sh,ps1}    ← test-existence-check.json.example's implementation
    └── block-push-to-main.py            ← standalone git pre-push hook (NOT a Copilot
                                            agent hook — see its own section below)
```

---

## Hooks in This Repository

### `security.json`

**Event**: `preToolUse`  
**Purpose**: Scans file content before it is written. If the content contains patterns that
resemble API keys, tokens, passwords, or private keys, the hook denies the write and reports
the reason to Copilot.

**Patterns detected**:
- AWS access keys (`AKIA...`)
- GitHub tokens (`ghp_`, `gho_`, `github_pat_`)
- Generic `password = ...` / `passwd = ...` assignments
- PEM private key headers
- Connection strings with embedded credentials (`scheme://user:pass@host`)

### `block-main-commits.json`

**Event**: `preToolUse`  
**Purpose**: Denies `git commit`/`git push` shell calls while the repo is checked out on
`main`, mirroring this template's own `.claude/rules/branch_before_edit.md` — but enforced
as a hard deny instead of rule text, since Copilot agent sessions have no equivalent gate
today. Generic: works in any repo, no project-specific paths.

### `localization-guard.json.example` / `test-existence-check.json.example` — EXAMPLE hooks

**Event**: `postToolUse` (both)  
**Purpose**: Illustrate two real hooks adapted from a concrete project — `localization-guard`
warns when a UI source file contains a hardcoded string literal not wrapped in `tr(...)`;
`test-existence-check` warns when a service module has no matching test file.

**These ship inert.** The `.json.example` extension means Copilot's hook loader will not
pick them up. Both scripts' path patterns (`src/gui/**/*.py`, `src/services/*.py`,
`tests/test_services/`) are hardcoded to the project they were adapted from — they will not
match anything in a fresh template checkout. To use them:

1. Copy the `.example` file to a real name, e.g. `cp localization-guard.json.example localization-guard.json`
2. Edit the corresponding script(s) in `scripts/` and change the path pattern(s) to match
   your own project's layout (each script has a header comment marking the exact lines to edit)
3. The hook activates the next time Copilot loads hooks from this directory

### `block-push-to-main.py` — standalone git hook, not a Copilot agent hook

This is a plain Python script meant to run as a **pre-commit framework** `pre-push` stage
hook (see [pre-commit.com](https://pre-commit.com)) — a different mechanism from the
`preToolUse`/`postToolUse` events above, which only fire inside a Copilot agent session.
It is **not wired up anywhere in this template** (no `.pre-commit-config.yaml` is shipped)
and it is **not** a helper script invoked by `block-main-commits.json` — the two overlap in
purpose (both block main-branch commits) but run through entirely separate mechanisms. If
you use the pre-commit framework in your own project, add it as a `local` hook with
`stages: [pre-push]`.

---

## Hook Configuration Format

```json
{
  "version": 1,
  "hooks": {
    "preToolUse": [
      {
        "type": "command",
        "bash": "bash \".github/hooks/scripts/my-hook.sh\"",
        "powershell": "powershell -NoProfile -File \".github/hooks/scripts/my-hook.ps1\"",
        "cwd": ".",
        "timeoutSec": 10
      }
    ]
  }
}
```

Include both `bash` (Linux/macOS) and `powershell` (Windows) to support all platforms.

**The `bash`/`powershell` fields are full command strings, not script paths.** A bare relative
path (e.g. `"powershell": ".github/hooks/scripts/my-hook.ps1"`) is a silent no-op under
PowerShell's `-Command` invocation — exit 0, no output, hook effectively never runs. Always use
explicit invocation as shown above. See TM #106
(`docs/articles/teachable-moments/TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md`) and
`docs/articles/agents/COPILOT_CLI_HOOKS_SCHEMA_AND_CONTRACT.md` for the full contract.

## Available Hook Events

| Event | When it fires |
|-------|--------------|
| `sessionStart` | New CLI session begins |
| `sessionEnd` | Session ends |
| `userPromptSubmitted` | User submits a prompt |
| `preToolUse` | Before any tool executes — **can deny** |
| `postToolUse` | After a tool completes |
| `agentStop` | Main agent finishes a turn |
| `errorOccurred` | Error during agent execution |

## Adding a New Hook

1. Create a `NAME.json` file in this directory
2. Create corresponding `scripts/NAME.sh` and `scripts/NAME.ps1` scripts
3. Make the bash script executable: `chmod +x .github/hooks/scripts/NAME.sh`
4. Test locally: `echo '{"toolName":"create","toolArgs":"{\"content\":\"test\"}"}' | .github/hooks/scripts/NAME.sh` (use `"create"` or `"edit"` — these are Copilot's actual write-tool names; `"write"` will not match any hook in this directory)

## Troubleshooting

| Symptom | Action |
|---------|--------|
| Hook not firing | Verify JSON has `"version": 1`; validate JSON with `jq . security.json` (replace `security.json` with your hook filename) |
| Script not found | Verify path is relative to repo root; check `cwd` setting |
| Permission denied | Run `chmod +x` on the bash script |
| Timeout | Increase `timeoutSec`; optimize the script |
