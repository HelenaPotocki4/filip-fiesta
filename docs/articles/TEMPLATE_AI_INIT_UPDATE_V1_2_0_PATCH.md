# Template Patch — AI_INIT v1.2.0 + AI_UPDATE v1.2.0 — Windows StatusLine Guard

**Doc Type**: Knowledge
**Status**: Best Practice / Propagation Note
**Tags**: Template, Claude Code, AI_INIT, AI_UPDATE, Windows, StatusLine, Hooks, Settings JSON
**Date**: 2026-05-28
**Applies to**: `New-Project-Template` source — propagate to all projects derived from the template

---

## Purpose

This note documents the exact patch applied to `.claude/AI_INIT.md` (→ `v1.2.0`) and `.claude/AI_UPDATE.md` (→ `v1.2.0`) in the BE-terna Retail project, so the same change can be lifted into the template source without rediscovering the diff. The change adds a Windows-specific guard against silent statusline / hook failures caused by Git Bash command routing.

## Why this patch matters

Without the guard, every new project initialized from the template will encounter the same three stacked bugs when a user (or AI agent) configures a PowerShell-based statusline or hook on Windows:

1. `~` not expanded by `pwsh -File` → exit 64.
2. Git Bash strips `\` from paths → silent fail.
3. `[Console]::In.ReadToEnd()` returns empty when invoked through Git Bash's pipe → script emits nothing.

Each looks like the previous fix regressed. Diagnostic time per project: ~1–2 hours. With the guard in place, INIT warns up-front and UPDATE catches drift on every run.

Underlying pattern documentation: `CLAUDE_CODE_STATUSLINE_WINDOWS_PATTERN.md` (this same Agnostic Instructions folder). Copy that file into the template alongside the patch — it is the reference cited by both INIT and UPDATE.

---

## Patch 1 — `.claude/AI_INIT.md` → v1.2.0

### Header bump

Replace the `VERSION_TAG`, `LAST_UPDATED`, and Changelog header in the file's top block:

```diff
- > **VERSION_TAG:** `CLAUDE_INIT_v1.1.0`
- > **LAST_UPDATED:** `2026-05-27`
+ > **VERSION_TAG:** `CLAUDE_INIT_v1.2.0`
+ > **LAST_UPDATED:** `2026-05-28`
```

Prepend this row to the Changelog table:

```markdown
| v1.2.0 | 2026-05-28 | Added Windows callout in Step 3 for `statusLine.command` / `hooks.*.command` shape (forward slashes, `powershell` not `pwsh`, `$input \| Out-String` for PowerShell stdin). |
```

### Step 3 content addition

Append the following subsection at the end of **Step 3: Tune settings.json Allow List**, immediately before the `---` separator and `## Step 4: Configure Local Environment`:

````markdown
### ⚠️ Windows-only: command-string settings (statusLine, hooks)

If you (or a later session) ever add `statusLine.command` or any `hooks.*.command` entry that invokes a PowerShell script on Windows, the command **must** follow three rules — otherwise it fails silently with an empty status bar / non-firing hook:

| Rule | Why |
|------|-----|
| Use `powershell` — never `pwsh` | PS 7 (`pwsh`) is often not on Git Bash's PATH; PS 5.1 (`powershell`) always is. Claude Code routes command-string settings through Git Bash on Windows when Git Bash is installed. |
| Use **forward slashes** in script paths | Git Bash treats `\` as an escape character and strips them. `C:\Users\me\script.ps1` arrives mangled. Use `C:/Users/me/script.ps1`. |
| Read stdin via `$input \| Out-String` | `[Console]::In.ReadToEnd()` returns empty when the script is invoked through Git Bash's pipe (no console handle attached). |

Canonical shape:
```json
"statusLine": {
  "type": "command",
  "command": "powershell -NoProfile -File C:/Users/<USER>/.claude/statusline-command.ps1"
}
```

Full pattern doc with reference script: `.github/Agnostic Instructions/CLAUDE_CODE_STATUSLINE_WINDOWS_PATTERN.md`.
````

---

## Patch 2 — `.claude/AI_UPDATE.md` → v1.2.0

### Header bump

```diff
- > **VERSION_TAG:** `CLAUDE_UPDATE_v1.1.0`
- > **LAST_UPDATED:** `2026-05-27`
+ > **VERSION_TAG:** `CLAUDE_UPDATE_v1.2.0`
+ > **LAST_UPDATED:** `2026-05-28`
```

Prepend to Changelog:

```markdown
| v1.2.0 | 2026-05-28 | Added Step 6 check for `statusLine.command` shape on Windows (forward slashes, `powershell` not `pwsh`) — catches drift that causes silent status-bar failure. |
```

### Step 6 content addition

Append a fifth numbered item under **Step 6: Settings Deep Check** (after the existing item 4 "Env vars"):

````markdown
5. **Windows command-string shape** (when running on Windows and `statusLine` or `hooks.*` are configured): verify each `command` value satisfies all three rules below. Drift here causes silent status-bar failure / non-firing hooks with no visible error.

   | Check | Pass condition |
   |-------|----------------|
   | Shell binary | Uses `powershell` (not `pwsh`) — PS 7 often not on Git Bash's PATH |
   | Path separators | Forward slashes only — Git Bash strips `\` as escape chars |
   | PS-script stdin | Script reads via `$input \| Out-String`, not `[Console]::In.ReadToEnd()` |

   If any check fails: report the offending entry and propose the corrected command shape. Full reference: `.github/Agnostic Instructions/CLAUDE_CODE_STATUSLINE_WINDOWS_PATTERN.md`.
````

---

## Patch 3 — Template Changelog entry (recommended)

When you cut the next template release that includes these changes, append to `TEMPLATE_CHANGELOG.md`:

```markdown
## [X.Y.Z] - YYYY-MM-DD

### 🪟 Windows StatusLine / Hooks Guard

### Changed
- `.claude/AI_INIT.md` → `v1.2.0`: added Windows-specific callout to Step 3
- `.claude/AI_UPDATE.md` → `v1.2.0`: added Step 6 item 5 — verifies `statusLine.command` shape on Windows

### Added
- `.github/Agnostic Instructions/CLAUDE_CODE_STATUSLINE_WINDOWS_PATTERN.md` — full reference (the pattern doc INIT/UPDATE link to)

### Migration Checklist (vX.Y.Z)

> Used by `AI_UPDATE.md` Step 1.5 to verify that this version's changes are present.

**Files to verify:**
- [ ] `.claude/AI_INIT.md` has `VERSION_TAG: CLAUDE_INIT_v1.2.0` or later
- [ ] `.claude/AI_INIT.md` Step 3 contains "Windows-only: command-string settings"
- [ ] `.claude/AI_UPDATE.md` has `VERSION_TAG: CLAUDE_UPDATE_v1.2.0` or later
- [ ] `.claude/AI_UPDATE.md` Step 6 contains item 5 "Windows command-string shape"
- [ ] `.github/Agnostic Instructions/CLAUDE_CODE_STATUSLINE_WINDOWS_PATTERN.md` exists
```

Pick the next available semver bump (e.g., `2.6.0` if the previous template version was `2.5.x`).

---

## Verification after applying to template

In a fresh clone or new project derived from the patched template:

```bash
grep -c "v1.2.0" .claude/AI_INIT.md      # expect ≥ 2 (header + changelog row)
grep -c "v1.2.0" .claude/AI_UPDATE.md    # expect ≥ 2
grep -q "Windows-only: command-string settings" .claude/AI_INIT.md && echo OK
grep -q "Windows command-string shape" .claude/AI_UPDATE.md && echo OK
test -f ".github/Agnostic Instructions/CLAUDE_CODE_STATUSLINE_WINDOWS_PATTERN.md" && echo OK
```

All four checks should pass.

---

## Provenance

Patch derived in the BE-terna Retail project on 2026-05-28 after a multi-step diagnosis of why a Windows statusline configuration silently failed despite the user restarting Claude Code. The full incident is captured in `docs/teachable-moments/TM_56_CLAUDE_CODE_WINDOWS_STATUSLINE_CONCISE.md`.
