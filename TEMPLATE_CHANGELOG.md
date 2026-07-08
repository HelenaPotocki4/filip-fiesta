# Project Template Changelog

All notable changes to the project template will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [2.49.55] - 2026-07-07

### Fixed
- **3 below-quality-threshold KB articles fixed, all now score 100/A.** `TM_100_SKILL_REPORT_NOT_SUBSTITUTE_FOR_PENDING_WORK.md` and `TM_102_NEXT_STEPS_SINGLE_SOURCE_MISS.md` each carried a leftover stray `##`-styled metadata line (from an earlier restructuring pass) sitting *before* their real H1 title — triggering `missing_h1` + `empty_section` warnings; removed the leftover line so each file starts cleanly with its H1. `TM_109_AUTOREFORMAT_CORRUPTED_MARKDOWN_CAUGHT_BY_DIFF_REVIEW.md` was missing a `## Fix Applied` section (Teachable Moment template requires Problem/Fix/Source); added one describing the `git restore` action already referenced elsewhere in the article. No new rule/skill/agent file. Verify: `GET /quality-articles?below_threshold=true` on the Knowledge MCP server returns an empty list.

## [2.49.54] - 2026-07-07

### Fixed
- **`branch_before_edit.md` violated a 5th time — inside `/housekeeping` itself.** The routine's
  only branch check lived at Step 8 (commit time), but Steps 3a/4/5 (removing resolved notes,
  archiving session-log entries, bumping version files) all write files earlier — an edit went
  through on `main` mid-routine. Added an explicit branch-check line right after Step 1 in
  `.claude/skills/housekeeping/SKILL.md` and its Copilot mirror
  `.github/prompts/housekeeping.prompt.md`, naming the exact earlier steps it must precede.
  Logged as the 5th occurrence in `.claude/rules/branch_before_edit.md` + its Copilot mirror
  `.github/instructions/branch-before-edit.instructions.md`. No new rule/skill/agent file.

## [2.49.53] - 2026-07-07

### Added
- **TM #109** — new Teachable Moment (+ concise pair):
  `docs/articles/teachable-moments/TM_109_AUTOREFORMAT_CORRUPTED_MARKDOWN_CAUGHT_BY_DIFF_REVIEW.md`.
  Documents an incident from PR #407's follow-up: an unattended background process corrupted
  `TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md` (every line split into its own paragraph, mid-sentence
  `**bold**` escaped to `\*\*bold\*\*`) while several other recently-added articles were
  legitimately, harmlessly reformatted by the same kind of process. Still valid Markdown, still
  passed the quality gate — caught only by reading the diff content, not just the stat, before
  committing; restored via `git restore`.

## [2.49.52] - 2026-07-06

### Added
- **TM #106, #107, #108** — three new Teachable Moments (+ concise pairs): TM #106
  (`TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md`) documents two silent fail-open traps in Copilot CLI
  `preToolUse` hooks — a bare script path in the `bash`/`powershell` command field silently
  no-ops, and denying via `exit 1` discards the reason (the real contract is exit 0 + stdout
  JSON). TM #107 (`TM_107_AL_ASSERTERROR_ROLLS_BACK_UNCOMMITTED_SETUP.md`, renumbered from a
  #106 collision) documents `asserterror` rolling back all uncommitted writes, not just the
  failing call's own. TM #108 (`TM_108_CLAUDE_CODE_HOOK_RELATIVE_PATH_CWD.md`, renumbered from a
  #107 collision) documents that Claude Code hook `-File` paths must use `${CLAUDE_PROJECT_DIR}`
  since subprocess spawn cwd is not guaranteed to be project root.
- **`docs/articles/agents/COPILOT_CLI_HOOKS_SCHEMA_AND_CONTRACT.md`** — new reference article
  documenting the real Copilot CLI hooks schema and `preToolUse` decision contract (verified
  against a live session), superseding an earlier fictional `"event"/"run"` format.
- **`docs/articles/al/AL_TESTPAGE_MODALPAGEHANDLER_STANDARDDIALOG_PATTERN.md`** — new AL pattern
  for testing a page action's `StandardDialog` wiring via `TestPage` + `[ModalPageHandler]`.

### Fixed
- **This repo's own `.github/hooks/` configs were silently non-functional on Windows.** All 4
  hook JSON configs (`security.json`, `block-main-commits.json`,
  `localization-guard.json.example`, `test-existence-check.json.example`) plus the README example
  used a bare relative path in the `powershell` field, which is a silent no-op under PowerShell's
  `-Command` invocation (exit 0, fail-open — the secrets scanner and main-commit blocker never
  actually ran). Fixed to explicit `powershell -NoProfile -File "..."` / `bash "..."` invocation.
- **Deny mechanism corrected from `exit 1` to `exit 0` + stdout JSON** in
  `check-secrets.{ps1,sh}` and `block-main-commits.{ps1,sh}` — per a live-verified Copilot CLI
  session, non-zero exit (except 2) is the fail-closed *crash* channel that discards stdout;
  denying via `exit 1` silently threw away the human-readable reason text.
- **Claude Code hook invocation docs missing `${CLAUDE_PROJECT_DIR}`** — every tracked doc
  showing how to wire up personal `UserPromptSubmit` hooks
  (`GIT_STATE_BANNER.md`, `TOOL_ROUTING_MAP.md`, `HALT_STATE_AND_VERSION_DRIFT_BANNERS.md`,
  `KNOWLEDGE_MCP_HEALTH_CHECK.md`) used a bare relative `-File` path, which PowerShell resolves
  against the hook subprocess's actual spawn cwd — not guaranteed to be project root. Also
  corrected a false claim in `DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` asserting the
  opposite; split into the two distinct mechanisms (process spawn cwd for `-File` resolution vs.
  the stdin payload's `.cwd` field for in-script data lookups).
- Rejected a duplicate KB article (`TM_101_TOOL_FIT_ASSESSED_NOT_INVOKED.md`, a re-telling of the
  already-existing TM #103) and resolved a TM-number collision (two new articles both claimed
  `TM #106`) before integration.

## [2.49.51] - 2026-07-06

### Added
- **TM #105** — new Teachable Moment: `docs/articles/teachable-moments/TM_105_FAIL_OPEN_FIX_SWALLOWED_DELIBERATE_DENIES.md`
  (+ concise pair). Documents a real incident from the PR #404 review: a fix meant to make
  `check-secrets.sh` fail open on a missing `python3` also silently swallowed every genuine
  secret-detection deny, because the fallback keyed on exit code couldn't distinguish "crashed"
  from "deliberately denied." Indexed in `docs/articles/INDEX.md` (Other 53→54, Total 231→232)
  and cross-linked in `docs/CONTENT_MAP.md`.

### Fixed
- **`branch_before_edit.md` violated a 4th time — this one caught immediately and fixed inline**:
  `/shutdown`'s knowledge-capture step wrote the TM #105 files above directly on `main`, carrying
  forward a "main is clean" conclusion from the housekeeping pass run just before it. Added an
  explicit inline branch-check line to the exact step that writes files, in both
  `.claude/skills/shutdown/SKILL.md` and its Copilot mirror
  `.github/prompts/session-shutdown.prompt.md` — a rule-text-only fix had already failed 3 times
  for this category, so this time the fix targets the specific step boundary directly. Also
  backfilled `branch-before-edit.instructions.md`'s Source section, which was missing the 3rd
  occurrence entirely (only the Claude-side file had recorded it).

## [2.49.50] - 2026-07-06

### Added
- **Copilot hooks — 3 new `.github/hooks/scripts/` hooks**: `block-main-commits` (preToolUse,
  generic — denies `git commit`/`push` while checked out on `main`, mirroring
  `.claude/rules/branch_before_edit.md` as a hard Copilot-side deny instead of rule text) and
  two illustrative example hooks ported from a real project — `localization-guard` (postToolUse
  — warns on hardcoded UI string literals) and `test-existence-check` (postToolUse — warns when
  a service module has no matching test file). The two examples ship as
  `localization-guard.json.example` / `test-existence-check.json.example` (Copilot's hook
  loader ignores the `.example` extension) since their path patterns are hardcoded to the
  source project's layout — copy to `.json` and edit the path pattern(s) to activate.
  **Reminder**: these two ship inert; nothing wires them up automatically — see
  `.github/hooks/README.md` for the copy-and-adapt steps. Also adds
  `.github/hooks/scripts/block-push-to-main.py`, a standalone `pre-commit` framework
  `pre-push`-stage script (not a Copilot agent hook, not wired to anything in this repo —
  no `.pre-commit-config.yaml` is shipped).

### Fixed
- **`.github/hooks/scripts/check-secrets.{ps1,sh}` — 3 real bugs found adopting the hook into
  a downstream project**: (1) tool-name filter checked `("write","edit","create_file")` instead
  of Copilot's actual write-tool names `("edit","create")` — `create` (new files) never matched,
  so a brand-new file containing a secret was never scanned; (2) deny output used
  `{"decision","reason"}` instead of the `preToolUse` contract's
  `{"permissionDecision","permissionDecisionReason"}` — the block still fired (exit 1) but
  Copilot never saw why; (3) `check-secrets.sh` ran its entire toolName-check-and-scan under
  `set -euo pipefail` with no fallback — a missing `python3` made the command substitution
  fail, and `set -e` killed the script before any output, denying *every* tool call in the
  session rather than failing open like its sibling `.sh` hooks.
- **`localization-guard.ps1`/`test-existence-check.ps1` — `$repoRoot` resolved one directory
  level short of the actual repo root** (`Split-Path -Parent (Split-Path -Parent $PSScriptRoot)`
  from `.github/hooks/scripts/` lands on `.github/`, not the repo root), so both hooks would
  silently never find their target file even after path patterns are adapted. Replaced with
  `git -C $PSScriptRoot rev-parse --show-toplevel`, matching the already-correct bash version.
  `block-main-commits.ps1` had the same off-by-one but it happened not to matter there (git's
  own upward repo-discovery masked it) — normalized to the same fix for consistency.
- **Reviewer-caught regression in the check-secrets.sh fix above**: the fail-open fallback
  (`|| RESULT=""`) could not distinguish "python3 missing/crashed" from "python3 deliberately
  denied" (`sys.exit(1)`) — both are non-zero exit codes, so the fallback silently discarded
  every real deny too, empirically proven to allow a write containing `password=supersecret123`.
  Fixed by gating fail-open on `command -v python3` explicitly, and deciding allow/deny purely
  on `$RESULT`'s content rather than the subshell's exit code.
- **`block-main-commits.{ps1,sh}` denied via exit 0** (JSON reason printed, but the process
  still exited 0 = allow per `check-secrets`'s own documented contract), so the branch guard
  never actually blocked anything. Aligned to exit 1 on deny, matching `check-secrets`. Flagged
  as not independently verified against a live Copilot session — external docs were unreachable
  from this environment to confirm the exit-code contract; test before relying on this as the
  only guard.
- **`cwd`/path convention divergence**: the 3 new/example hook configs used
  `cwd: ".github/hooks"` + `"./scripts/x.sh"` while the pre-existing `security.json` and the
  README's own documented format use `cwd: "."` + a repo-root-relative path. Normalized all
  three to match the documented convention.
- **`check-secrets.ps1` reassigned the PowerShell automatic `$args` variable** — renamed to
  `$toolArgs`, matching the other scripts' naming.

## [2.49.49] - 2026-07-06

### Fixed
- **Knowledge MCP v3.4.2 — quality Scan tab Before/After was always empty/"new"**:
  `build_index()`'s watchdog re-index path deletes and re-inserts the `documents` row for
  any edited file (`documents.id` is `AUTOINCREMENT`), so `quality_score` reset to `NULL` on
  every edit — meaning any previously-scored, just-fixed document always showed up as "new"
  in the Scan All / Scan Below Threshold comparison. `build_index()` (`indexer.py`) now
  captures the old `quality_score` by filepath before deleting the stale row and restores it
  onto the freshly inserted one, mirroring the existing `doc_hits` filepath-relink idiom in
  the same function. Trade-off documented: the startup self-heal thread
  (`_quality_scan_unscored`) no longer catches edited docs on restart, since they're no
  longer `NULL` — a manual rescan click is now required, which is what makes the before/after
  diff meaningful in the first place. A sibling bug (`documents.verified_date` also missing
  from the re-index INSERT) was found but deliberately left out of scope — flagged as a
  follow-up candidate since carrying it forward across a genuine content edit is a product
  decision, not a clear-cut bug.

## [2.49.48] - 2026-07-06

### Fixed
- **KB article quality — 13 below-threshold articles fixed**: mdformat GFM pass on 12 articles
  (format_inconsistent); restructured TM #100/102/103/104's non-standard `---`-wrapped metadata
  header to the established H1-first/bold-metadata/hr convention (the old form parsed as a
  CommonMark Setext heading and mdformat was collapsing it into a single garbled line); added
  language tags to 3 unlabeled code fences (TM #99, TM #101, `TOOL_ROUTING_MAP.md`); renamed
  `CLAUDE_CODE_SESSION_RECOVERY_VIA_PLAN_FILES_AND_TRANSCRIPTS.md`'s `## Use Cases` section to
  `## When to Use` to satisfy the Pattern-article template check.
- **`format_checker.py` Doc Type label parser**: the `unknown_doc_type_label` regex captured a
  trailing markdown hard-break backslash (`**Doc Type**: Pattern\`) as part of the label,
  flagging valid labels as unknown. Now strips a trailing `\` before validating.

---

## [2.49.47] - 2026-07-06

### Added
- **Knowledge-MCP health check hook** (opt-in `UserPromptSubmit`):
  `.claude/hooks/inject-knowledge-mcp-health.ps1` reads the probe target(s) from `.mcp.json`
  (the same machine-local, gitignored registration Claude Code itself uses to reach MCP
  servers), selects every http-type entry whose name contains `knowledge`, and probes each
  server's `GET /about` endpoint with a hard 1-second timeout — warning if any is unreachable,
  silent when all are healthy (inverted silence policy vs. this repo's other hooks, since
  reachability is the payload). Reading the target from `.mcp.json` rather than a hardcoded
  `127.0.0.1:9130` correctly handles remote knowledge servers, multiple registered servers, and
  per-machine differences. Silent when no `.mcp.json` (or no knowledge http server) is present.
  New KB doc `docs/articles/tools/KNOWLEDGE_MCP_HEALTH_CHECK.md` (Best Practices 115→116, Total
  230→231).

## [2.49.46] - 2026-07-06

### Added
- **Paused-task banner + version-drift detector hooks** (opt-in `UserPromptSubmit`):
  `.claude/hooks/inject-paused-task-banner.ps1` warns when SESSION_LOG.md has an unresolved
  `⏸ PAUSED:` marker (per-task, last-marker-wins matching against the new `▶ RESUMED:`
  companion marker); `.claude/hooks/inject-version-drift-banner.ps1` warns when any of the 5
  files tracked by `changelog_version_update.md` disagree with `TEMPLATE_CHANGELOG.md`'s top
  entry. New KB doc `docs/articles/tools/HALT_STATE_AND_VERSION_DRIFT_BANNERS.md` (Best
  Practices 114→115, Total 229→230).

### Changed
- **`.claude/rules/compaction_stop.md`** (+ Copilot mirror `.github/instructions/
  paused-task-state.instructions.md`): documents the new `▶ RESUMED:` marker and its per-task,
  last-marker-wins semantics — the `⏸ PAUSED:` convention previously had no way to be marked
  resolved.
- **`.claude/skills/housekeeping/SKILL.md`** (+ Copilot mirror `.github/prompts/
  housekeeping.prompt.md`): the session-log archive guard now recognizes a later `▶ RESUMED:`
  line as clearance to archive a previously-paused session block.

## [2.49.45] - 2026-07-06

### Added
- **`DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md`** (`docs/articles/tools/`, Pattern):
  generalizes the two already-shipped `UserPromptSubmit` injection hooks
  (`inject-tool-map.ps1`, `inject-git-state.ps1`) into a reusable pattern — presence-not-obedience
  ceiling, mandatory fail-open, subprocess-timeout requirement (file-read hooks don't need it,
  subprocess-spawning hooks do), injection-budget guidance, and live-vs-cached-snapshot discipline.
  Written by the article-writer agent, audited at grade A by article-auditor, indexed in
  `docs/articles/INDEX.md` (Patterns 50→51, Total 228→229), and cross-linked in
  `docs/CONTENT_MAP.md`.

## [2.49.44] - 2026-07-06

### Changed
- **Reviewer agent model tier**: `.claude/agents/reviewer.md`'s `model:` changed from
  `sonnet` to `opus`, and `CLAUDE.md`'s Available Agents table updated to match. New
  "Model Tier for Independent Review Passes" section added to
  `.claude/rules/review_mode_selection.md` + its Copilot mirror
  (`.github/instructions/review-mode-selection.instructions.md`): independent review passes,
  especially of self-diagnostic work, run on a higher model tier than the work being reviewed
  to avoid a correlated blind spot. Scoped to agent-spawned reviews only.

## [2.49.43] - 2026-07-06

### Fixed
- **Knowledge MCP staging/base64 bugs (PR #378 follow-up)**: (1) the staging-destination
  folder picker's "Use this folder" button now disables (with a title tooltip) when the
  current path is empty/root, and `confirmFolderPick()` has a defense-in-depth check mirroring
  the server's `dest_rel` empty-check, so an invalid selection can no longer reach the server's
  400 in the first place — `knowledge-mcp-server/ui.html`; (2) `propose_article`'s base64
  decode now strips whitespace (`re.sub(r"\s+", "", content_base64)`) before
  `b64decode(..., validate=True)`, so wrapped/pretty-printed base64 from real MCP clients
  decodes correctly while genuinely invalid base64 is still rejected —
  `knowledge-mcp-server/server.py`.

## [2.49.42] - 2026-07-06

### Fixed
- **Knowledge References Audit CI gap**: 27 KB articles were not referenced in either
  `.github/copilot-instructions.md` or `docs/CONTENT_MAP.md` — 24 TMs (#04, #11, #13, #57,
  #81–#92, #97–#104) and 3 non-TM articles (`AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md`,
  `CLAUDE_CODE_SESSION_RECOVERY_VIA_PLAN_FILES_AND_TRANSCRIPTS.md`, `COMPACTION_STOP_SIGNAL_LOSS.md`).
  All added to `docs/CONTENT_MAP.md`'s appropriate sections; `validate-knowledge-references.py`
  now reports 0 missing (was 27). This also resolves the older, narrower "CONTENT_MAP.md TM
  table gap" pending note.
- **Watchdog re-index latency documentation**: "~2 seconds" was stale in 5 remaining locations
  (actual: 5s debounce + `build_index()` time) — fixed to "a few seconds" in
  `docs/manuals/KNOWLEDGE_MCP_SERVER_MANUAL.md` (§8, FAQ), `knowledge-mcp-server/README.md`, and
  `knowledge-mcp-server/OVERVIEW.md` (2 instances not previously flagged).
- **`docs/articles/INDEX.md` Statistics table drift**: recounted every category by actual row
  count (cross-verified against `validate-knowledge-references.py`'s independent 228-article
  count). Corrected: Best Practices 116→114, Other 37→53, Total 219→228.

## [2.49.41] - 2026-07-06

### Fixed
- **`.github/copilot-instructions.md` stale version footer**: `**Template Version**: 2.24.0` /
  `**Last Updated**: 2026-06-25` had drifted silently for months while the changelog moved past
  `2.49` — fixed to `2.49.41` / `2026-07-05`. `.claude/rules/changelog_version_update.md` and its
  Copilot mirror `.github/instructions/changelog-version-update.instructions.md` now track this
  footer as a 5th required file, so `check-instructions-date.py --pr-check` (previously silently
  failing on every changelog-touching PR — confirmed on #389, #385) stays current going forward.

## [2.49.40] - 2026-07-06

### Added
- **PENDING_NOTES entry**: `.github/copilot-instructions.md`'s `**Template Version**` footer
  (2.24.0) is badly stale against the actual template version (2.49.39) and isn't tracked by
  `changelog_version_update.md`'s four files — `check-instructions-date.py --pr-check` has been
  silently failing on every changelog-touching PR as a result (confirmed on #389, #385; not a
  blocking check). Not yet fixed, only captured for a future session.
- **`.claude/rules/branch_before_edit.md`**: logged a third recurrence of the same violation
  (Edit call on `main` with no branch re-check, sandwiched between a legitimate main-sync and a
  "just capture this note" action) — no rule-text change, the existing post-merge-cleanup
  trigger already covers it; recorded per `violation_response.md` as a signal worth tracking.

## [2.49.39] - 2026-07-05

### Changed
- **Knowledge MCP Server v3.4.1 — topic cards re-authored (tool-routing-map Stage A).** The 6
  default topic cards' `when_to_use`/`description` rewritten from passive descriptions to
  action-triggered phrasing ("BEFORE writing/implementing X, check here FIRST …") so the tool
  docstring names the moment of action; the Teachable Moments card leads. Added a clobber-safe
  one-shot migration (`_migrate_reauthor_default_cards_v1`) that refreshes existing DBs only where
  a card still holds the old shipped default, preserving user edits. First stage of the
  tool-routing-map feature (see plan) — the follow-on Core stage adds the local map + injection hook.

## [2.49.38] - 2026-07-05

### Added
- **TM concise-pair backfill**: 20 missing concise companions written to
  `docs/teachable-moments/` for full TM articles that had none — TM #57, #68, #70–#85, #97,
  #98. (The originating pending-note estimate of "24 missing" also listed TM #04/#11/#13;
  verified via `Glob` diff against the actual current file set, those 3 already had concise
  companions — the real gap was 20, not 24.) Each new file follows the established concise
  template (Doc Type/Tags/Date Added metadata, condensed What Happened/Root Cause/Fix-or-Rule,
  Links back to the full article) and was condensed directly from its full article with no
  invented facts. No full articles were modified; no `docs/articles/INDEX.md` change needed —
  concise files are companions to already-indexed full articles, not separately indexed.

## [2.49.37] - 2026-07-05

### Added
- **Git-state injection hook** (spec: `docs/specs/pending/GIT_STATE_INJECTION_HOOK_SPEC.md`,
  sibling to the tool-routing-map hook, v2.49.36):
  - `.claude/hooks/inject-git-state.ps1` — opt-in, fail-open `UserPromptSubmit` hook (tracked):
    runs one `git -C <cwd> --no-optional-locks status --porcelain=v2 --branch` call bounded by a
    hard ~2s subprocess timeout, and injects a one-line git-state banner **only when noteworthy**
    (protected branch `main`/`master`, dirty working tree, unpushed commits, detached HEAD, or no
    upstream). Silent on a clean, in-sync feature branch by default (`$AlwaysShowBranch` toggle
    for a neutral line even when clean). Every error/non-noteworthy path emits nothing and always
    exits 0 — a hung git subprocess cannot block prompt submission. Exists to counter
    `.claude/rules/branch_before_edit.md`, this repo's most-violated rule (TM #78 and the
    2026-07-05 post-PR-#378 incident, both recorded in that rule's Source section).
  - `docs/articles/tools/GIT_STATE_BANNER.md` — setup documentation: opt-in nature, exact
    `settings.local.json` `UserPromptSubmit` registration shown as a **sibling** entry alongside
    the existing tool-map hook (not a replacement), the `$Protected`/`$AlwaysShowBranch`
    edit points, and Honest Ceiling. Indexed in `docs/articles/INDEX.md` (Best Practices
    115→116, Total 218→219) and `docs/CONTENT_MAP.md`.
  - **Discoverability pointer extension (opt-in, no behavior change)**: generalized the existing
    tool-map pointer heading in `.claude/AI_INIT.md` (Step 3.6, now "Enable Per-User Injection
    Hooks") and `docs/instructions/AI_INIT.md` (Step 4d) to also mention the git-state banner —
    additive, no new checklist step or count.
  - **No new skill, no Copilot mirror** (bare hook — `.claude/rules/skill_mirror_sync.md` scopes
    mirror obligations to `.claude/skills/*` only; Copilot CLI has no `UserPromptSubmit`
    equivalent regardless), **no `.gitignore` change** (the hook generates no per-user file — its
    only per-user artifact is the registration line inside already-gitignored
    `.claude/settings.local.json`).

## [2.49.36] - 2026-07-05

### Added
- **Tool-routing map — Stage Core implementation** (spec: `docs/specs/archive/TOOL_ROUTING_MAP_CORE_SPEC_IMPLEMENTED_2026-07-05.md`):
  - `.claude/skills/sync-tool-map/SKILL.md` — enumeration/distill skill: lists available tools,
    curates ~15-20 worth routing among, distills each to an action-triggered one-line trigger
    phrase, writes `.claude/tool-map.local.json` with a hash-based cache-skip check.
  - `.claude/hooks/inject-tool-map.ps1` — fail-open `UserPromptSubmit` hook (tracked): reads the
    hook payload's `.cwd`, outputs the local map's `text` field or a one-line fallback message,
    always exits 0, no network call.
  - `.claude/tool-map.example.json` — curated baseline map (~18 entries) covering Knowledge MCP,
    Serena, sequential-thinking, AL Language Server/LSP, Agent/Workflow, and built-ins — a
    copyable starting point before ever running `/sync-tool-map`.
  - `.gitignore` entry for `.claude/tool-map.local.json` (per-user generated file).
  - `docs/articles/tools/TOOL_ROUTING_MAP.md` — setup documentation: opt-in nature, exact
    `settings.local.json` `UserPromptSubmit` JSON block, gitignored/machine-specific note,
    pointer to the example map, Honest Ceiling carried forward from the spec. Indexed in
    `docs/articles/INDEX.md` (Best Practices 114→115, Total 217→218) and `docs/CONTENT_MAP.md`.
  - Copilot mirror `.github/skills/sync-tool-map/SKILL.md` + `.github/skills/README.md` mapping
    row — explicit honesty note that Copilot has no `UserPromptSubmit`-equivalent auto-injection
    mechanism; the mirror only generates the map file, it does not auto-inject it.
  - Stage A (topic-card re-authoring) already shipped in PR #385; Stage Optional (server storage
    + Ollama dynamic slicing) remains documented-only in the spec, not built.
  - **`/initialize` staleness check** (follow-up within the same Stage Core unit): the
    session-startup skill now reports whether an existing `.claude/tool-map.local.json` is
    current or stale (diffing the map's stored `tool_names` against the session's live toolset)
    and prompts `Run /sync-tool-map` when stale — read-only, silent when no map exists, never
    writes or regenerates. To enable this within `/initialize`'s read-only `Read Glob Grep`
    contract (no `Bash`, so no hash recomputation), the map schema gains a `tool_names` field:
    the full sorted tool-name set in cleartext. Updated `sync-tool-map` skill + Copilot mirror,
    `.claude/tool-map.example.json`, `.github/prompts/session-startup.prompt.md`, and the
    `TOOL_ROUTING_MAP.md` guide. `.claude/skills/` count unchanged (12).
  - **Hash-recipe pin** (surfaced by in-session testing of `/sync-tool-map`): the Step-4 cache
    hash is now specified as an exact, reproducible recipe (dedup + sort + SHA-256 with each
    name newline-terminated, incl. trailing — `sort -u | sha256sum`) in both the skill and its
    Copilot mirror. Without pinning, two runs could hash the identical tool set to different
    digests (trailing-newline ambiguity), causing the cache check to never hit and the skill to
    re-distill needlessly — harmless (never a wrong map) but wasteful.
  - **Discoverability pointers in AI init/update (opt-in, no behavior change)**: added a short
    optional pointer to all four init/update docs so a consumer can find and enable the feature
    without it being forced. `.claude/AI_INIT.md` gains Step 3.6 (optional enable, points at
    `TOOL_ROUTING_MAP.md`); `.claude/AI_UPDATE.md` gains a post-update "re-run /sync-tool-map"
    reminder by the skills checklist; the generic `docs/instructions/AI_INIT.md` (Step 4d) and
    `docs/instructions/AI_UPDATE.md` (Step 5e) get the same pointers with an explicit honest
    caveat that the per-turn auto-injection is Claude Code-only (Copilot has no equivalent;
    map is manual-reference there). No doc instructs auto-enabling — setup stays opt-in.

## [2.49.35] - 2026-07-05

### Added
- **`docs/specs/pending/TOOL_ROUTING_MAP_CORE_SPEC.md`** — formalized the already-approved
  tool-routing-map Stage Core design (local `/sync-tool-map` enumeration skill + fail-open
  `UserPromptSubmit` injection hook + opt-in `settings.local.json` registration) into a durable
  spec, transcribed from a Plan Mode plan file that only existed in the user's local
  `~/.claude/plans/` directory. Registered in `docs/specs/pending/INDEX.md`.
- **KB article** — `CLAUDE_​CODE_​SESSION_​RECOVERY_​VIA_​PLAN_​FILES_​AND_​TRANSCRIPTS.md`
  (Pattern): how to recover full session/plan detail from `~/.claude/plans/*.md` and per-session
  `.jsonl` transcripts under `~/.claude/projects/` when `SESSION_LOG.md`'s summary isn't enough,
  and how to distinguish "not visible in this new conversation" from "actually lost" using git
  evidence (pushed commit + open PR). Indexed in `docs/articles/INDEX.md`.

## [2.49.34] - 2026-07-05

### Added
- **TM #104** (`TOOL_METADATA_CHECK_SKIPPED_PRIOR_KNOWLEDGE_SUBSTITUTED`) — same session as
  TM #103: the agent never called `ToolSearch` to load any Knowledge MCP tool's schema while
  researching and documenting those exact tools, because prior source-code knowledge silently
  substituted for the tool-selection check itself. Full article + concise pair added.

### Fixed
- **`task_assessment.md` + Copilot mirror** — added an explicit carve-out: already knowing what
  a tool would return is not a reason to skip checking whether calling it is the right move.
  Flagged honestly as an unverified revision — this rule has now been amended five times for
  variations of this failure category, and this instance recurred within the same session as
  the prior (TM #103) revision.

## [2.49.33] - 2026-07-05

### Added
- **Knowledge MCP Server v3.4.0 — Benefits tab** — new "Benefits" pill in the dashboard's Docs
  tab (`knowledge-mcp-server/BENEFITS.md`, served via a new `GET /benefits` route), showcasing
  the server's value split by audience (AI agents vs. humans/teams). Same pattern as the
  existing Overview/Readme/Manual/Changelog pills.

### Fixed
- **Knowledge MCP Server docs refresh** — `README.md`, `STANDALONE_SETUP.md`, and
  `docs/manuals/KNOWLEDGE_MCP_SERVER_MANUAL.md` were stale relative to the server's actual
  v3.3.0 tool/tab inventory (stuck citing 5–6 tools; missing `get_related_articles`, `add_note`,
  `get_recent_articles`, `propose_article`; no Staging tab documentation). Brought current with
  `OVERVIEW.md` (which was already accurate); added a new Manual section walking through the
  Staging admin-review workflow.

## [2.49.32] - 2026-07-05

### Added
- **TM #103** (`TOOL_FIT_JUDGED_BUT_NOT_INVOKED`) — ingested from an incident reported outside
  this repo: an agent correctly judged that `sequentialthinking` fit a multi-step reasoning
  task, but substituted its own internal extended thinking for the tool call, producing a
  one-sided conclusion that the tool's explicit, revisable structure would have caught. Full
  article + concise pair added.

### Fixed
- **`task_assessment.md` + Copilot mirror** — Trigger 1 step 4 now states explicitly that
  judging a tool fits is not the same as invoking it; the gate is satisfied only by the tool
  call itself.

## [2.49.31] - 2026-07-05

### Added
- **3 new Teachable Moments ingested into the KB** — the user dropped 4 draft article files
  into the repo for review; processed via `article-auditor` + manual fixes:
  - **TM #100** (`SKILL_REPORT_NOT_SUBSTITUTE_FOR_PENDING_WORK`) — already correctly placed but
    unindexed and missing its concise pair; both fixed. Its own claimed rule fix had never
    actually been applied — applied for real in this release (see Fixed, below).
  - **TM #101** (`CONFIRM_USER_STATEMENT_CONTRADICTED_BY_TOOL`) — renumbered from a draft that
    reused the already-taken TM #87 (a real, unrelated article exists at that number in this
    repo). Never confirm a user's factual claim when tool output in the same response
    contradicts it.
  - **TM #102** (`NEXT_STEPS_SINGLE_SOURCE_MISS`) — renumbered from a draft that reused the
    already-taken TM #89. "What's next?" answered from `INDEX.md` alone missed a user task that
    only existed in `SESSION_LOG.md`.
  - Each gets a full article (`docs/articles/teachable-moments/`) and a concise pair
    (`docs/teachable-moments/`), plus an `INDEX.md` row.
- **`.github/instructions/list-pending-work.instructions.md`** — new file. `list_pending_work.md`
  never had a Copilot mirror despite being a session-critical rule; created now, self-contained,
  folding in both fixes below.

### Fixed
- **A 4th draft (`SKILL_EMPTY_ALLOWED_TOOLS_PREVENTS_LOADING`) was discarded, not published** —
  its lesson (an empty `allowed-tools:` YAML key silently prevents Copilot CLI from loading a
  skill) is already covered verbatim by `.claude/rules/skill_mirror_sync.md`'s existing
  frontmatter sanity check. Confirmed no live bug in this repo (`.claude/skills/clarify/SKILL.md`
  already omits the field correctly). No new article, no rule change.
- **`.claude/rules/list_pending_work.md`** (+ new mirror) — two gaps closed in one pass:
  (1) TM #100's fix, never actually applied until now: a skill's own completion report does not
  substitute for this rule's check, even when the skill has its own report step; (2) TM #102's
  fix: added `docs/specs/pending/INDEX.md` as a 5th source, plus a verification note — cross-check
  `SESSION_LOG.md` (low-trust, agent-written) against `git log --oneline -10` and files on disk
  (high-trust) before presenting the merged pending-work list.
- **`.claude/rules/no_fabrication.md`** (+ mirror) — TM #101's fix: added a "Confirming a user's
  claim" section — never confirm a user's factual claim when tool output already in the same
  response contradicts it; surface the contradiction instead of agreeing by default.
- **`docs/instructions/AI_UPDATE.md`** — Step 5f checklist count `.github/instructions/` files
  38 → 39 (the new `list-pending-work.instructions.md` above).

## [2.49.30] - 2026-07-05

### Fixed
- **`branch_before_edit.md`** (+ Copilot mirror) — self-detected violation: after merging PR #378 and switching back to `main`, two `Edit` calls updated `knowledge-mcp-server/OVERVIEW.md` directly on `main` as "post-merge cleanup," with no branch re-check in between. Added an explicit post-merge-cleanup trigger scenario: switching back to `main` after a legitimate merge does not exempt the edits that follow — the gate must still fire at the first post-merge `Edit`/`Write` call.
- **`knowledge-mcp-server/OVERVIEW.md`** — the MCP Tools table and Dashboard tab table were stale after PR #378 (v3.3.0): added `propose_article` to the tools table, and the **Staging** tab (admin) to the dashboard table.

## [2.49.29] - 2026-07-04

### Added
- **`knowledge-mcp-server` — propose-article staging workflow (v3.3.0)** — new `propose_article(filename, content_base64)` MCP tool, callable by anyone with MCP access (no admin auth), `.md`-only. Writes into a new admin-configurable `staging_folder` setting that must sit outside all configured scan paths (`_scan_path_covers()` guard, shared with the confirm-destination check) — so proposed articles are never indexed or searchable until reviewed. New admin-gated dashboard **Staging** tab lists proposed drafts with a live quality-grade preview (reusing `format_checker.check_article`/`compute_score`/`score_to_grade` directly — no DB writes, no `doc_id` needed), lets an admin edit the raw content in place, and a **Confirm → Move to KB…** action physically moves the file into a real, scan-path-covered destination (picker dynamically filtered to only valid destinations, respecting each scan-path entry's `recursive` flag) and triggers an immediate reindex.
- **`indexer.py`** — new `_read_tags_from_content()` helper (mirrors the existing `_read_doc_type_from_content()`), used by the Staging tab's quality preview to parse `**Tags**:` directly from not-yet-indexed content.
- **`.claude/AI_INIT.md` / `docs/instructions/AI_INIT.md`** — `§Knowledge MCP Server Endpoints` (and the Claude-Code-specific `## MCPs Configured in This Template`) now describe `propose_article` as an available capability, so an agent running a fresh init (in this repo or a downstream one) learns about it.
- **`.claude/AI_UPDATE.md` / `docs/instructions/AI_UPDATE.md`** — this entry's changelog row carries a `Verify: ...` checklist (`pyproject.toml` version `3.3.0`, `propose_article` in the MCP tool list, Staging Folder field in Settings) so an agent updating an *existing* downstream repo can confirm the capability actually landed.

### Fixed (during hands-on testing)
- Staging-folder validation originally rejected any path under `docs/`/`.github/` outright — corrected to validate against actual scan-path coverage instead (a folder under `docs/` that isn't itself a scan path, e.g. `docs/staging`, is legitimately safe to use).
- Staging quality preview omitted `index_md_content` when calling `check_article()`, silently disabling the ERROR-severity `not_in_index` check — extracted a shared `_read_index_md_content()` helper (now used by both the preview and the real `_check_and_save_quality`) so this can't drift apart again.
- The destination folder picker's `browseTo()` used a plain `fetch()` (no auth header) for the new admin-gated `/staging/destinations` route — switched to `adminFetch()`.
- Destination picker originally listed every real subdirectory under `docs/`/`.github/`, including ones that would always be rejected at confirm time — now filtered live by the same scan-path-coverage check the confirm step enforces.

### Fixed (code review pass, before opening the PR)
- **`GET /staging/folder`** had no session-token check (every sibling `/staging/*` route did) — added, and the client's `loadStagingFolder()` switched from plain `fetch()` to `adminFetch()`.
- **TOCTOU race in `/staging/confirm`** — the 409 collision check and the actual `shutil.move` ran as two separate steps, letting two concurrent confirms both pass the check before either move completed. Now serialized under a dedicated `_staging_confirm_lock`.
- **`_scan_path_covers()` didn't account for `excluded_dirs`/`skip_filenames`** — a destination folder inside a recursive scan path but named e.g. `archive`, or a filename like `index.md`, would move successfully and report `indexed: true` while never actually becoming searchable (the real indexer walk skips both). Directory-level exclusion folded into `_scan_path_covers`; filename-level exclusion checked separately in `/staging/confirm`, where the filename is known.
- **`/staging/destinations` and `/staging/confirm` enforced different rules** — the picker only checked scan-path coverage; confirm also required the destination be inside a hardcoded pair of "watched roots" (`docs/`/`.github/`, mirroring the watchdog's own literal setup). An admin-added scan path outside those roots would appear pickable, then always fail at confirm. Resolved by dropping the hardcoded watched-root concept entirely — `_scan_path_covers()` (the live, DB-backed `scan_paths` config) is now the single source of truth for both the picker's listing and confirm's validation; `_watched_roots()`/`_is_under_watched_root()` removed as dead code.
- **`propose_article`** decoded the full base64 payload before checking size — since this tool has no admin auth, an unbounded decode let any caller force a large allocation ahead of rejection. Now rejected by encoded length first.

### Fixed (final pre-merge review)
- **`staging_folder` had no repo-containment check** — `Path(REPO_ROOT) / folder` silently discards `REPO_ROOT` when `folder` is itself an absolute path (e.g. a pasted `C:\Temp\evil`, which has no leading slash for the existing `.strip("/\\")` guard to catch). `_scan_path_covers()` correctly reports such a path as "not covered," which the validation otherwise treats as valid — so an admin typo/paste could point the staging folder anywhere on disk, and since `propose_article` deliberately has no admin auth, that turned into an arbitrary-file-write primitive for any MCP caller. Added a repo-containment check (`is_relative_to(REPO_ROOT)`) at both save time (`/staging/folder` POST) and inside `propose_article`'s defensive re-check.
- **`_scan_path_covers()`'s docstring** now explicitly documents the accepted tradeoff from the watched-root simplification: a scan-path entry an admin configures outside `docs/`/`.github/` is indexed once at confirm time but won't auto-reindex on later hand-edits, since the file-watcher never fires there — same exposure class `/organize/move-to-folders` has always had.

### Migration Checklist (v2.49.29)
- [ ] No new `.claude/`/`.github/` rule, skill, or agent file was added — this is an in-place `knowledge-mcp-server` capability addition. Downstream repos pick it up automatically: bump `knowledge-mcp-server` to v3.3.0, restart the server, and confirm `propose_article` appears in the MCP tool list (this is exactly the `Verify: ...` checklist already carried in this version's `AI_UPDATE.md` changelog rows — nothing extra to do here).

## [2.49.28] - 2026-07-04

### Fixed
- **`docs/instructions/AI_UPDATE.md`** — the Execution Checklist (top-of-file progress tracker) still carried the pre-v2.49.27 counts that the v2.49.27 pass corrected only in the section bodies: Step 5e "6 directories" → 11, Step 5f "27 files total" → 38. Both re-verified against live repo state (11 `.claude/skills/*/SKILL.md`, 38 `.github/instructions/*.instructions.md`). Completes the v2.49.27 claim, which had missed these two checklist occurrences. The other three version files (`.claude/AI_INIT.md`, `.claude/AI_UPDATE.md`, `docs/instructions/AI_INIT.md`) were checked for the same drift, found clean, and bumped as reviewed-only.

## [2.49.27] - 2026-07-04

### Fixed
- **`.claude/AI_UPDATE.md`** — Structure Verification section had drifted badly: "Rules (expect 15)" → 27 (12 missing rule filenames added, no-globs comment list expanded from 11 to 23 names); "Skills (expect 6)" → 11 (5 missing skill directories added); `article-auditor.md`/`article-writer.md` effort claims corrected `medium`→`high`; AL MCP detection block claim corrected from "Step 2" to "Step 4"; `mcp_tools.md` Available MCPs row-count claim fixed to 5 (post-v2.49.26 knowledge-routing consolidation, which merged first — the collapsed `knowledge` row is already reflected here); stale "ToolSearch load line" claims (2 items) reconciled with the already-correct v2.15.0 removal note; "§3a/§3b/§3c short stub" claim scoped to §3b/§3c only (§3a is ~17-18 lines); superseded per-tool "AL bullet" claims for developer/reviewer agents cross-referenced to the already-correct v2.15.0 single-discovery-paragraph description
- **`docs/instructions/AI_UPDATE.md`** — same class of staleness, independently hardcoded: §5a "standard agent set" table missing 3 of 9 actual `.github/agents/` files (`article-auditor-agent.md`, `article-writer-agent.md`, `researcher-agent.md`); §5e "expect 6" skills → 11; Step 5f "27" instruction files → 38 (11 extra files not in any prior named batch, listed)
- All findings independently re-verified against live repo state (file counts, named-list diffs, frontmatter values) before being fixed — see verification notes in this PR

## [2.49.26] - 2026-07-04

### Changed
- **`CLAUDE.md`, `.claude/rules/mcp_tools.md`, `.github/instructions/mcp-servers-policy.instructions.md`, `.claude/AI_INIT.md`** — the duplicated `knowledge-local`/`knowledge` dual-server "prefer/fallback" routing framing (4 files) collapsed to one generic capability-level Knowledge MCP line/row each (no hostnames, no preference language); this was inert text (exactly one knowledge server is ever registered per machine in this repo, so there was never a live routing choice to make — TM #81's naming-in-rules concern does not apply to a one-time deployment fact)
- **`docs/instructions/AI_INIT.md`** — new `§Knowledge MCP Server Endpoints` reference section added (after Step 4e) holding the concrete endpoint/port facts previously scattered across the 4 files above; phrased conditionally re: `knowledge-local` since it is an optional per-developer addition, not a default `.mcp.json` entry
- **`docs/articles/agents/AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md`** — Layer B's "Known trade-off" note marked resolved; B1/B2 descriptions updated to describe the new capability-line + single-endpoints-doc shape
- **`docs/patterns/FASTMCP_REMOTE_ACCESS_WINDOWS_PATTERN.md`**, **`docs/specs/archive/KNOWLEDGE_MCP_V140_SPEC_IMPLEMENTED_2026-06-04.md`** — added a note marking the `betzagbcdev04` hostname as an illustrative example, not a live current endpoint

### Resolved
- `docs/notes/PENDING_NOTES.md` 2026-07-02 entry (routing config duplication) — resolved; `.claude/AI_INIT.md`/`.claude/AI_UPDATE.md` deletion remains separate future work, out of scope here

### Migration Checklist (v2.49.26)

- [ ] **Recommendation — confirm with the user before applying.** `knowledge-local`/`knowledge`
  MCP routing text was collapsed from a two-server "prefer/fallback" table to one
  capability-level line/row in `CLAUDE.md`, `.claude/rules/mcp_tools.md`,
  `.github/instructions/mcp-servers-policy.instructions.md`, and `.claude/AI_INIT.md`, with
  concrete endpoints moved to `docs/instructions/AI_INIT.md §Knowledge MCP Server Endpoints`.
  This assumes the project registers exactly one knowledge MCP server per machine (never two
  competing live instances). **Ask the user**: does their project match that assumption? If
  yes, apply this item. If their project genuinely runs two competing servers, or they prefer
  explicit named dual-server text, skip this item and keep their existing rows as-is.
- [ ] `docs/instructions/AI_INIT.md` — contains `§Knowledge MCP Server Endpoints` section after Step 4e

## [2.49.25] - 2026-07-04

### Fixed
- **`.claude/AI_INIT.md`** — remaining stale counts in the Step 5 verify-structure checklist and the initialization summary template: skills "6 directories"/"expect 6 SKILL.md files" → 11 (actual); summary line "9 agents, 15 rules, 6 skills" → "9 agents, 27 rules, 11 skills". Checked `docs/instructions/AI_INIT.md` and `.github/copilot-instructions.md` for an equivalent checklist — neither has one, so no Copilot-side mirror update applies here.

## [2.49.24] - 2026-07-04

### Added
- **`skill_mirror_sync.md`** — new rule: any `.claude/skills/*/SKILL.md` add/edit must check and update its Copilot equivalent (`.github/skills/` or `.github/prompts/`) plus the mapping table, in the same commit; rule count 26→27
- **`skill-mirror-sync.instructions.md`** — self-contained Copilot mirror

### Fixed
- **`.claude/AI_INIT.md`** — stale rules-count checklist (Step 5) updated: 24 files/"expect 25" → 27 files/"expect 27"

## [2.49.23] - 2026-07-04

### Fixed
- **`.claude/skills/clarify/SKILL.md`** — removed a dangling empty `allowed-tools:` key (every other Claude skill has an actual tool list; this was the only one with a null value, which broke Copilot's frontmatter parsing)
- **`.github/skills/clarify/SKILL.md`** — added the missing Copilot mirror; `/clarify` had no Copilot equivalent at all despite `focus-mode.instructions.md` already instructing Copilot to invoke it
- **`.github/skills/README.md`** — added `clarify` to the directory tree and the Claude↔Copilot mapping table

## [2.49.22] - 2026-07-04

### Added
- **`.github/prompts/session-startup.prompt.md`** — new Step 4: reads `docs/notes/PENDING_NOTES.md` and surfaces unresolved entries in the session briefing (additive mirror of `/initialize`'s pending-notes step; existing `initialize/SESSION_MEMORY.md` flow untouched)
- **`.github/prompts/session-shutdown.prompt.md`** — new Step 0a: light housekeeping check (session log count, worktree list, stale notes) that recommends the `Housekeeping` routine when due, without running it (additive mirror of `/shutdown`'s light housekeeping check)

## [2.49.21] - 2026-07-04

### Fixed
- **`.claude/skills/initialize/SKILL.md`** — pending-notes example list only named 2 of 6 `/note` label tags; wording made generic (pointer to `/note` skill for the full vocabulary), matching the already-generic `[resolved]` matching rule

## [2.49.20] - 2026-07-04

### Fixed
- **`.github/prompts/housekeeping.prompt.md`** — Copilot mirror was missing the Step 3a stale-notes audit added to `.claude/skills/housekeeping/SKILL.md` in v2.49.17/19; both `/note` implementations (Claude and Copilot) write to the same shared `docs/notes/PENDING_NOTES.md`, so the Copilot housekeeping routine would have never audited stale notes without this fix

## [2.49.19] - 2026-07-04

### Fixed
- **`.claude/skills/initialize/SKILL.md`** — fixed two stale internal step cross-references (both pointed at the old step 5/7 after the pending-notes step was inserted; report step is actually 6)
- **`.claude/skills/housekeeping/SKILL.md`** and **`.claude/skills/shutdown/SKILL.md`** — stale-notes staleness check broadened from `[deferred]`/`[discuss]` only to "any tag other than `[resolved]`", matching the actual `/note` label vocabulary (`discuss`/`research`/`idea`/`bug`/`reminder`/`pending`) — previously 5 of 6 labels were silently never flagged as stale; shutdown now points to housekeeping's Step 3a as the single source of truth for the 30-day threshold instead of duplicating it

## [2.49.18] - 2026-07-04

### Fixed
- **Markdown lint formatting** — `AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md`, `AL_BCPT_PERFORMANCE_TOOLKIT_GUIDE.md`, `AL_PERFORMANCE_BULK_INSERT_OPTIMIZATION.md`, `TM_99_REVIEW_FINDINGS_CAPTURE.md` — ordered-list numbering style, table column alignment, blank lines around lists; no content changes

## [2.49.17] - 2026-07-04

### Changed
- **`.claude/skills/housekeeping/SKILL.md`** — new Step 3a: stale notes audit for `docs/notes/PENDING_NOTES.md` (removes `[resolved]` entries, flags `[deferred]`/`[discuss]` entries older than 30 days); report template gets a **Notes** field
- **`.claude/skills/shutdown/SKILL.md`** — new step 2: light housekeeping check (session log count, worktree list, stale notes signals) that recommends `/housekeeping` in the final summary when due, without running it
- **`CLAUDE.md`** — `/housekeeping` skill description updated to mention stale notes

## [2.49.16] - 2026-07-04

### Changed
- **`.claude/skills/initialize/SKILL.md`** — session init now also reads `docs/notes/PENDING_NOTES.md` and surfaces unresolved entries in the baseline report

## [2.49.15] - 2026-07-02

### Added
- **`AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md`** — new Pattern article: decision framework for MCP behavioral enforcement (Layer A description gate, Layer B salience placement, Layer C hooks sketch); synthesizes TMs #73/75/79/81

## [2.49.14] - 2026-07-02

### Added
- **`no_fabrication.md`** — new cardinal rule: no file path, function name, endpoint, or package name cited without verification; prevents agent hallucination incidents
- **`no-fabrication.instructions.md`** — self-contained Copilot mirror with enforcement steps
- **`AI_INIT.md` + `AI_UPDATE.md`** — "No Fabrication" guardrail row added to both Claude Code and docs/instructions copies
- **`copilot-instructions.md §3a`** — Serena active-project verification pointer added (closes §3a gap where Copilot agents could skip `get_current_config`)

## [2.49.13] - 2026-07-02

### Fixed
- **`mcp_tools.md`** — §Fallback renamed to "Knowledge MCP offline"; knowledge row: "same content" → full content-type list
- **`AI_INIT.md`** — `sequentialthinking` → `sequential-thinking` in pre-flight table; `serena-new-project-template` → `serena-<project-name>`; tree count `(15 files)` → `(24 files)`
- **`copilot-instructions.md §3a`** — removed inline server names/port (now a clean pointer only)
- **`mcp-servers-policy.instructions.md`** — Serena active-project verification note added to item 2; KB offline fallback section added

## [2.49.12] - 2026-07-02

### Fixed
- **`mcp_tools.md`** — knowledge-local row restored content-type hints (patterns, workarounds, TMs, HOW_TO); knowledge row fallback wording "off-machine" → "when knowledge-local is unavailable"
- **`AI_INIT.md`** — Serena key corrected (`serena` → `serena-new-project-template`); fallback wording fixed; duplicate guardrail count removed; routing pointer added to mcp_tools.md
- **`mcp-servers-policy.instructions.md`** — `(when available)` restored to priority item 1; port `:9130` added; Note on Claude Code no longer references `.claude/rules/` (inaccessible to Copilot); false "same priority order" claim removed
- **`CLAUDE.md`** — duplicate "Max 3 KB lookups" removed; fallback wording fixed
- **`copilot-instructions.md §3a`** — port `:9130` added; inline two-server details replaced with single pointer to `mcp-servers-policy.instructions.md`

## [2.49.11] - 2026-07-02

### Changed
- **MCP routing table** (`mcp_tools.md`) — added `knowledge-local`, `serena`; scoped AL MCPs as "AL/BC projects only"
- **CLAUDE.md** — inline knowledge-MCP operational note (local vs. remote, 3-lookup guardrail)
- **AI_INIT.md** — MCP awareness section added; stale rules count fixed (15 → 24)
- **mcp-servers-policy.instructions.md** — knowledge-local vs. knowledge distinction added
- **copilot-instructions.md §3a** — two-server note added

## [2.49.10] - 2026-07-02

### Added
- **`review_findings_capture.md`** (`.claude/rules/`) — new rule: after any review, every finding not fixed in the current session must be captured to `docs/notes/PENDING_NOTES.md` before moving on; no finding is silently dropped
- **`review-findings-capture.instructions.md`** (`.github/instructions/`) — Copilot mirror of the above rule
- **`TM_99_REVIEW_FINDINGS_CAPTURE.md`** + concise pair — teachable moment documenting the incident (PR #369 second review pass, two deferred findings not captured)

## [2.49.9] - 2026-07-02

### Fixed
- **`docs/articles/teachable-moments/TM_98_WRONG_ARG_HIDDEN_BY_BARE_EXCEPT.md`** — replaced YAML frontmatter (`---` fences) with inline header fields (`**Doc Type**`, `**Tags**`, `**Date Added**`); added `______________________________________________________________________` section separators to match TM template

---

## [2.49.8] - 2026-07-02

### Added
- **`docs/articles/al/AL_BCPT_PERFORMANCE_TOOLKIT_GUIDE.md`** — new KB article: BC Performance Toolkit (BCPT) — scenario codeunit authoring (Normal/Test subtypes, parameterized tests), suite configuration, three run methods (BC UI / VS Code / AL-Go), result analysis, telemetry integration
- **`docs/articles/al/AL_PERFORMANCE_BULK_INSERT_OPTIMIZATION.md`** — new KB article: SQL bulk insert optimization — flush triggers, bypass conditions (BLOB/AutoIncrement/INSERT return value), hoisted-counter pattern with `NextEntryNo` local variable

### Changed
- **`docs/articles/al/AL_CODEUNIT_RUN_AND_COMMIT_BEHAVIOR.md`** — bulk insert subsection (~120 lines) trimmed to a 2-sentence summary pointing to the dedicated article
- **`docs/articles/INDEX.md`** — 2 new Patterns rows; stats header corrected (210→214, date updated to 2026-07-02)

---

## [2.49.7] - 2026-06-30

### Changed
- **`.claude/skills/housekeeping/SKILL.md`** — new Step 4: session log compaction; keeps 5 most recent sessions, archives the rest to `docs/session-archive/YYYY/SESSION_YYYY_MM_MON.md`; steps 4–8 renumbered to 5–9; report block gains Session log line
- **`.github/prompts/housekeeping.prompt.md`** — mirrored the same Step 4 addition; steps renumbered to match

---

## [2.49.6] - 2026-06-29

### Added
- **`docs/articles/teachable-moments/TM_98_WRONG_ARG_HIDDEN_BY_BARE_EXCEPT.md`** — TM #98: wrong-arg TypeError silently swallowed by bare `except Exception` in worker loop; changed counter always 0; reviewer workflow caught it; `finally` ordering bug companion

---

## [2.49.5] - 2026-06-29

### Fixed
- **`server.py`** — replaced 9 bare `except: pass` blocks with `_logger.debug/info/warning` calls; migration-guard `pass` blocks (ALTER TABLE) intentionally preserved
- **`indexer.py`** — replaced 2 silent `except sqlite3.OperationalError: pass` blocks with `print("[WARN] ...")` (consistent with indexer.py's print-based output style)

---

## [2.49.4] - 2026-06-29

### Fixed
- **`server.py`** — `_QUALITY_THRESHOLD` undefined variable in `_route_smart_reformat_all` and `_smart_reformat_all_worker`; `NameError` was caught by `except Exception` and returned as "DB not ready" (503). Replaced with DB read: `SELECT value FROM meta WHERE key='quality_threshold'`. Also switched both `_conn()` calls to `load_vec=False` (no vector search needed for count/select queries).
- **`server.py`** — `document_quality` table did not exist; both SQL queries rewritten to use `documents.quality_score` column directly.
- **`server.py`** — `_check_and_save_quality(row["id"], reformatted)` wrong-argument call (function takes one `dict`); fixed to fetch full document row from DB after content update and call with `dict(full_row)`. Without this fix the changed counter was always 0 and quality scores were never recalculated after batch reformat.
- **`server.py`** — `finally` block in `_smart_reformat_all_worker` zeroed `total` before setting `RUNNING = False`; completion poll always saw `total=0` and showed "no articles below threshold." Fixed: only `current` is reset in `finally`; `total` and `changed` are preserved for the completion poll and reset at the start of the next run.
- **`server.py`** — added mdformat import guard in `_route_smart_reformat_all` before starting the thread; previously the route returned 202 and the worker then failed silently with `ImportError`.
- **`server.py`** — added `changed` key to `_SMART_REFORMAT_PROGRESS` and return it from `/smart-reformat-status`; route resets it to 0 before each run.
- **`server.py`** — bare `except Exception` had no logging; fixed with `_logger.error(..., exc_info=True)` and actual exception text surfaced in JSON response.
- **`ui.html`** — moved operation status message (`autoFormatAllMsg`) out of the horizontal flex toolbar into its own block-level `<div>` below; it no longer appears inline to the right of buttons.
- **`ui.html`** — Smart Reformat All completion message now reports real changed/total counts from `/smart-reformat-status`.
- **`ui.html`** — added `setOpMsg` helper with optional copy button for error messages; all status text now routes through it.
- **`ui.html`** — `navigator.clipboard.writeText()` in copy button now guarded with availability check and `.catch()` fallback with user-visible failure label.
- **`ui.html`** — `initAdmin()` non-200/401 responses from `/auth/validate` now surface a hint message in the lock panel so the user is not silently stuck.
- **`pyproject.toml`** — `mdformat>=0.7` and `mdformat-gfm>=0.3` promoted from `[format]` optional extra to base `dependencies` so they install on every pip path. `[format]` extra kept as no-op shim for backward compatibility.
- **`install.ps1` / `start.ps1`** — install target changed from `[format,upload]` to `[upload]` (format no longer an extra).
- **`services.ps1`** — added pip install step in `Start-Both` before `Start-Service KnowledgeMCP`; service restart now installs missing dependencies. Exit code checked with warning on failure.

---

## [2.49.3] - 2026-06-29

### Fixed
- **`server.py`** — added `GET /auth/validate` endpoint that checks `X-Settings-Token` and returns 200/401; fixes `initAdmin()` wrongly concluding a stale token was valid
- **`ui.html`** — `initAdmin()` now validates the cached localStorage token against `/auth/validate` instead of `GET /scan-paths` (which is public and always returns 200); stale tokens are purged from localStorage on 401 so the lock form shows immediately on the next page load

---

## [2.49.2] - 2026-06-28

### Fixed
- **`server.py`** — hardcoded `P@ssw0rd` default replaced with `os.environ.get("KNOWLEDGE_MCP_DEFAULT_PASSWORD", "P@ssw0rd")` fallback; no behavior change for existing installs
- **`server.py`** — `_search_count` race condition fixed: added `_stats_lock = threading.Lock()` and wrapped all reads/writes/resets (4 sites)
- **`indexer.py`** — `_SKIP_FILENAMES` behavioral bug: removed 3-item private set (missing `copilot-instructions.md`); replaced usage at `iter_docs()` with `DEFAULT_SKIP_FILENAMES` (4-item, correct)
- **`knowledge-mcp-server/.env.example`** — new file documenting `KNOWLEDGE_MCP_DEFAULT_PASSWORD` override

---

## [2.49.1] - 2026-06-28

### Fixed
- **`logging_config.py`** — removed broken `from src.config import BASE_DIR` import (module doesn't exist); replaced with `Path(__file__).resolve().parents[3] / "logs"` fallback
- **`verify_workflow_names.py`** — guarded `import yaml` with `try/except ImportError` + helpful install message
- **`build_distribution.py`** — same PyYAML guard added
- **`convert-manual-to-docx.py`** — added type hints to all four functions (`check_dependencies`, `convert_md_to_docx`, `translate_manual`, `main`)

---

## [2.49.0] - 2026-06-28

### Added
- **`docs/notes/AGENT_USAGE_ANALYSIS_2026_06_28.md`** — Copilot session analysis: reviewer as primary quality gate, background mode pattern, grade accuracy, pre-task MCP gate compliance gaps, knowledge extraction gap
- **`docs/notes/NO_SOCIAL_REASSURANCES_CODING_TOOL.md`** — rule article: no false forward-looking commitments ("It won't happen again", "I'll remember") under criticism
- **`docs/notes/TASK_COMPLETE_DOES_NOT_BYPASS_PR_MERGE_APPROVAL.md`** — rule article: task_complete pressure does not authorize a merge; correct end state is PR URL reported

### Changed
- **`no_apology.md` + Copilot mirror** — added 5 false-guarantee phrases to "Phrases to avoid"; added "No false guarantees" section: forward-looking behavioral commitments are inaccurate — if you cannot back it with a tool call, do not say it
- **`pr_merge_approval.md` + Copilot mirror** — added "Task-completion pressure does not authorize a merge" section; added "Accountability artifacts" section: write rule-violation post-mortems inline, do not delegate
- **`CLAUDE.md`** — added "Agent Trigger Conditions" section: fires-when policy per agent; Plan agent vs. plan mode routing rule
- **`task_assessment.md` + Copilot mirror** — added Plan agent vs. plan mode disambiguation table
- **`.github/agents/reviewer-agent.md`** — added "How to Write a High-Quality Review Prompt" section: always list all touched files; Round 2 must include Round 1 findings verbatim

---

## [2.48.0] - 2026-06-28

### Added
- **`focus_mode.md`** — rule for mid-task interruption handling: side thoughts auto-noted, correction signals surfaced, `/clarify` as explicit safe word
- **`.claude/skills/clarify/SKILL.md`** — `/clarify` skill: force-stop safe word; Claude drops current task at next response boundary and engages fully
- **`.github/instructions/focus-mode.instructions.md`** — Copilot mirror of focus mode rule

---

## [2.47.3] - 2026-06-28

### Added
- **`TM_97_SESSION_SUMMARY_DOES_NOT_BYPASS_MCP_GATE.md`** — teachable moment: resuming a task from a session summary does not bypass the pre-task MCP scan gate; includes violation example, correct flow, and use-case table

### Changed
- **`task_assessment.md`** + **`pre-task-assessment.instructions.md`** — explicit sentence: tasks from SESSION_LOG/session summary/compaction note are not trivial; gate fires regardless

---

## [2.47.2] - 2026-06-28

### Added
- **`docs/teachable-moments/TM_04_SESSION_LOG_CONCISE.md`** — concise pair for TM #04 (session log reading failure); completes the TM #04/#11/#13 concise pair set

---

## [2.47.1] - 2026-06-28

### Added
- **`AL_APPLICATION_AREA_PROPERTY.md`** — reference and usage guide for the AL `ApplicationArea` property: standard values, inheritance rules (BC 2022 wave 2), `UsageCategory` relationship, runtime session check, common mistakes
- **`AL_PATTERN_APPLICATION_AREA_EXTENSION.md`** — pattern for registering custom application areas: four-object sequence (table extension, install codeunit, event subscribers, control tagging), experience tier events reference, Advanced area enable pattern, validation strategy
- **`docs/articles/INDEX.md`** — 206 → 208 total; Patterns 45 → 46; Best Practices 113 → 114

---

## [2.47.0] - 2026-06-28

### Added
- **`.github/skills/note/`** — GitHub Copilot equivalent of Claude `/note` skill
- **`.github/skills/discussion/`** — GitHub Copilot equivalent of Claude `/discussion` skill
- **`.github/skills/pre-commit/`** — GitHub Copilot equivalent of Claude `/pre-commit` skill
- **`.github/skills/process-article/`** — GitHub Copilot equivalent of Claude `/process-article` skill
- **`.claude/skills/debug-workflow-failures/`** — Claude equivalent of GitHub `debug-workflow-failures` skill

### Changed
- **`.github/skills/README.md`** — updated directory tree (3 → 7 skills) + Claude Code equivalents mapping table + adaptation rules
- **`.github/prompts/housekeeping.prompt.md`** — Step 6 now includes squash-merge detection (gh CLI loop, matching Claude skill)

---

## [2.46.0] - 2026-06-28

### Added
- **TM #93** — Combined Branch Not Pulled from Main After Merge: companion rule `combined_branch_workflow.md` + Copilot mirror
- **TM #94** — Agent Reads Wrong Files During Review (Context Drift): ground-truth diff check added to `review_mode_selection.md` + Copilot mirror
- **TM #95** — Apology Phrases Slip Through Explicit Rules: three-layer fix (phrase expansion, positive obligation, self-detection) applied to `no_apology.md` + Copilot mirror
- **TM #96** — Check Codebase Before AL Pattern Implementation: companion rule `check_codebase_before_al_pattern.md` + Copilot mirror; ported from BE-terna-Retail session

---

## [2.45.0] - 2026-06-28

### Added
- **9 AL design pattern articles** (`AL_PATTERN_API_REGISTER_FIELDSET.md`, `AL_PATTERN_COMMAND_QUEUE.md`, `AL_PATTERN_DELEGATE_API_OPERATION.md`, `AL_PATTERN_ERROR_HANDLING.md`, `AL_PATTERN_EVENT_BRIDGE.md`, `AL_PATTERN_FACADE.md`, `AL_PATTERN_GENERIC_METHOD.md`, `AL_PATTERN_NO_SERIES.md`, `AL_PATTERN_TEMPLATE_METHOD.md`) — sourced from alguidelines.dev; Gang-of-Four patterns adapted for AL/BC with modern and legacy code examples, when-to-use guidance, and cross-links; doc_type: Pattern

### Fixed
- **`docs/articles/INDEX.md`** — Patterns count 36→45, Total 197→206; 9 new pattern rows added
- **`docs/CONTENT_MAP.md`** — removed phantom row for `AL_ALGUIDELINES_DESIGN_PATTERNS.md` (never existed); replaced stale `AL_ERROR_COLLECTION_PATTERN.md` cross-ref with `AL_PATTERN_ERROR_HANDLING.md`; added 9 new pattern entries to AL section
- **`AL_ACTIONABLE_ERRORS_FIXIT_SHOWIT.md`, `AL_ERROR_MESSAGE_VOICE_GUIDELINES.md`, `AL_CLEAN_CODE_CHECKLIST.md`** — fixed 3 stale cross-references to non-existent `AL_ERROR_COLLECTION_PATTERN.md`

---

## [2.44.6] - 2026-06-28

### Fixed
- **`AL_LANGUAGE_SERVER_MCP.md`** — replaced BE-terna-specific paths/names with generic placeholders in 8 code examples; added `(or: al launchlspserver)` note to Three Surfaces table Row 3; clarified `al_getpackagedependencies` table cell wording
- **`AL_LSP_MCP_SERVER.md`** — file lock warning now names both MCP processes; non-functional tool warnings added to `al_lsp_type_hierarchy` and `al_lsp_inlay_hints`; circular troubleshooting fix replaced with concrete advice; removed `(§3b)` unexplained cross-reference
- **`AL_MCP_LSP_IMPLEMENTATION_GUIDE.md`** — removed wrong TM #64 footer reference (TM #64 is PowerShell, not AL); renamed history section to reader-facing title; removed stale past-tense status statement
- **`SESSION_LOG.md`** — stale `⏸ PAUSED` marker (2026-06-14) replaced with `✅ COMPLETED` after confirming all 5 documentation tasks were implemented in subsequent sessions

---

## [2.44.5] - 2026-06-28

### Fixed
- **TM #04, #11, #13** — added missing `## Source` section; scores now 100
- **`AL_LSP_MCP_SERVER.md`** — `## Troubleshooting` split into two `##` sections (Startup and Configuration / Navigation and Features) to resolve `chunk_too_large` (3922 chars → two sections each under 2500)

---

## [2.44.4] - 2026-06-28

### Fixed
- **TM #04, #11, #13** — added missing `**Doc Type**: Teachable Moment` metadata header + Tags + Date Added + separator; TM_04 unlabeled code block tagged `text`; all three registered in `docs/articles/INDEX.md` (194→197)
- **`AL_LSP_MCP_SERVER.md`** — Doc Type corrected: "How-To Guide" → "Dev Tools & MCP"; 9 unlabeled code blocks tagged (`json`, `text`, `python`)
- **`GITHUB_COPILOT_INSTRUCTIONS_FOLDER.md`** — artifact `## doc_type: Guide language: general` section removed from before H1
- **`AL_BC_DOCKER_PUBLISH_GUIDE.md`** — Doc Type corrected: "How-To Guide" → "AL Language"; 3 unlabeled code blocks tagged `python`
- **TM #86, #89** — error message code blocks tagged `text`

---

## [2.44.3] - 2026-06-28

### Fixed
- **TM #86** — broken cross-reference path corrected: `docs/articles/tools/` → `docs/articles/al/` for `AL_BC_DOCKER_PUBLISH_GUIDE.md`
- **`BC_TEST_ISOLATION_PER_METHOD_ROLLBACK_PATTERNS.md`** — Pattern 4 added (No. Series seeding-gap / ambient state masking); overview count updated "three" → "four"; Tags updated to include `No. Series`, `seeding gap`, `ambient state`

---

## [2.44.2] - 2026-06-28

### Fixed
- **TM #90/#91/#92** — added missing `**Doc Type**: Teachable Moment` body line and `## Source` section to all three; TM_91 Fix section generalized (removed project-specific path)
- **TM #86** — project-specific identifiers and hardcoded credential replaced with placeholders; numbered list fixed (1/1/1/1 → 1/2/3/4); `## Related` merged into `## Source`; `## Links` section added
- **TM #87** — `## The Fix` heading normalized to `## Fix`; `## Links` section added
- **TM #88** — thin `## What Happened` expanded; project-specific AL code generalized with substitution comment; Source codeunit reference generalized
- **TM #89** — project-specific AL identifiers in Fix and Inventory Audit sections generalized
- **TM_86 concise pair** — created (was missing)
- **TM_87 concise pair** — created (was missing)
- **TM_88–92 concise pairs** — added missing `**Doc Type**` metadata headers; TM_88/89/91 project-specific content generalized

---

## [2.44.1] - 2026-06-28

### Fixed
- **`changelog_version_update.md`** — added Copilot mirror (`.github/instructions/changelog-version-update.instructions.md`); pointer line added to source rule

---

## [2.44.0] - 2026-06-27

### Added
- **TM #88/#89 concise pairs** — `TM_88_ISINITIALIZED_ROLLBACK_DETECTION_CONCISE.md` and `TM_89_TEST_SETUP_NO_SERIES_GAPS_CONCISE.md`; cross-links added to full articles
- **`changelog_version_update.md` rule** — every PR must include a TEMPLATE_CHANGELOG entry + all four version file bumps in the same commit

### Changed
- **`manual-writer-agent.md`** — Quality Checklist now requires Administrator Setup section for features with configuration gates (TM #91 implementation)

### Fixed
- **4 duplicate `_1` concise files deleted** — `TM_01`, `TM_18`, `TM_19`, `TM_25` exact duplicates removed from `docs/teachable-moments/`
- **3 `_FULL` articles moved** — `TM_04`, `TM_11`, `TM_13` full articles relocated from `docs/teachable-moments/` to `docs/articles/teachable-moments/` and renamed (dropped `_FULL` suffix); concise pairs updated with proper `## Links` sections

---

## [2.43.0] - 2026-06-27

### Added
- **TM #92** — Article intake must be a structured skill, not ad-hoc steps; full article + concise pair + `/process-article` skill
- **`/process-article` skill** — audit → fix → implement → cross-link → index → commit in one pass; auto-detects new articles from `git status`
- **`list_pending_work.md` rule** — after completing a unit of work, list pending items from session context instead of asking "what's next?"
- **TM_90/91/92 concise pairs** — `docs/teachable-moments/` concise versions with correct cross-links to full articles

---

## [2.42.0] - 2026-06-27

### Added
- **TM #90** — `git branch -r --merged main` silently misses squash/rebase-merged branches; supplement with `gh pr list --state merged` + `git ls-remote` check
- **TM #91** — Feature manuals must cover administrator setup, not just end-user workflows
- **`/housekeeping` skill Step 6** — squash/rebase-merge branch detection supplement (requires `jq`)

---

## [2.41.0] - 2026-06-27

### Fixed
- **`knowledge-mcp-server` v3.2.0 post-merge fixes:**
  - Zero-result table buttons (Try / Copy / Dismiss) were broken by `JSON.stringify` in double-quoted onclick HTML attributes; replaced with `data-*` / `this.dataset.*` pattern
  - HTTP 500 on `/analytics` — SQL alias mismatch in `tool_stats` queries + wrong column name `created_at` (should be `date_added`) in dead zone query
  - SQL injection in `/quality-articles` `?issue_code=` filter — parameterized with `?` placeholder
  - `/analytics/coverage-gaps` now respects `?days=N` date filter consistent with all other analytics panels

### Added
- **Quality tab issue code filter** — dropdown populated from new `GET /quality-issue-codes` endpoint; stacks with existing Below / All / Unscanned status filter

---

## [2.40.0] - 2026-06-27

### Added
- **`knowledge-mcp-server` v3.2.0** — Analytics tab overhaul:
  - Per-tool hit/miss tracking (`tool_name` column on `doc_hits` + `failed_queries`); By Tool breakdown table
  - Coverage gap clustering via `GET /analytics/coverage-gaps` (keyword-grouped zero-result queries, top-10 with ≥3 hits; Create Article shortcut)
  - Dead Zone articles section (articles with zero all-time hits via LEFT JOIN null)
  - Chunk context expansion stat card (hit rate tracking via `meta` table + `_increment_meta` helper)
  - Date range filter with pill buttons (7d / 14d / 30d / All) applied to all time-series queries
  - Collapsible sections (8 headers; `localStorage`-persisted per section)
  - CSV export (`GET /analytics/export?section=hits|misses|expansions`; no auth required)
  - Suggest Tags button in Quality tab for `missing_tags` issues (reuses existing `/doc-suggest-tags` endpoint)
- **Fixed Try / Copy / Dismiss buttons** in Analytics failed queries:
  - `tryFailedQuery` — adds accent outline flash on search input after switching tabs
  - `copyQueryAsTitle` — `navigator.clipboard` + `textarea`/`execCommand` fallback; ✓/✗ feedback; no tab-switch side effect
  - `dismissFailedQuery` — switched to `adminFetch`; CSS fade-out transition on success
- **`/note` skill** — `.claude/skills/note/SKILL.md`; quick-capture slash command that appends a labelled note to `docs/notes/PENDING_NOTES.md` without interrupting the current session
- **`.mcp.json` guard** — `AI_INIT.md` and `AI_UPDATE.md` updated: agents must NOT auto-modify `.mcp.json` (project-scoped, checked in); explicit user confirmation required
- `CLAUDE.md` — `/note [text]` skill entry; `docs/notes/PENDING_NOTES.md` key file location

### Migration Checklist (v2.40.0)

- [ ] `knowledge-mcp-server/pyproject.toml` version is `3.2.0`
- [ ] `knowledge-mcp-server/CHANGELOG.md` has `[3.2.0]` entry
- [ ] `knowledge-mcp-server/OVERVIEW.md` Analytics row updated with new features
- [ ] `.claude/skills/note/SKILL.md` exists
- [ ] `CLAUDE.md` Available Skills table includes `/note [text]`
- [ ] `AI_INIT.md` (both copies) has `.mcp.json` guard note
- [ ] `AI_UPDATE.md` (both copies) has `.mcp.json` guard in guardrails table
- [ ] All 4 version files incremented (CLAUDE_INIT v1.2.32→v1.2.33, CLAUDE_UPDATE v1.2.33→v1.2.34, AI_INIT v2.1.25→v2.1.26, AI_UPDATE v2.2.28→v2.2.29)

---

## [2.39.0] - 2026-06-27

### Added
- **`/housekeeping` skill** — new `.claude/skills/housekeeping/SKILL.md` with 8-step repo health check: git state, uncommitted change classification, pending spec audit, version file sync check, worktree cleanup, stale remote branch report, commit/push, and summary report
- **Copilot mirror** — `.github/prompts/housekeeping.prompt.md` (self-contained, `mode: agent`)
- `CLAUDE.md §Available Skills` — `/housekeeping` entry added

### Migration Checklist (v2.39.0)

- [ ] `.claude/skills/housekeeping/SKILL.md` exists with 8-step routine
- [ ] `.github/prompts/housekeeping.prompt.md` exists with `mode: agent` frontmatter
- [ ] `CLAUDE.md` Available Skills table includes `/housekeeping`
- [ ] All 4 version files incremented (CLAUDE_INIT v1.2.31→v1.2.32, CLAUDE_UPDATE v1.2.32→v1.2.33, AI_INIT v2.1.24→v2.1.25, AI_UPDATE v2.2.27→v2.2.28)

---

## [2.38.0] - 2026-06-27

### Added
- **`knowledge-mcp-server` v3.1.0** — 3 new MCP tools:
  - `get_related_articles(filepath_or_title)` — finds up to 5 related articles via `doc_similarities`; falls back to FTS5 + semantic keyword search when no similarity pairs exist
  - `add_note(title, content, doc_type, tags)` — indexes agent-written content directly into the KB without opening the dashboard; validates `doc_type` label, guards filename collisions, runs quality check
  - `get_recent_articles(limit)` — returns N most recently added articles ordered by `date_added DESC` (limit 1–50)
- **`knowledge-mcp-server` v3.1.0** — contextual chunk expansion in `search_knowledge`: appends adjacent chunks (ordinal±1) from the top-ranked result as a "Context" section
- **`knowledge-mcp-server` v3.1.0** — per-document dedup in `search_knowledge` MCP tool: over-fetches 50 RRF candidates then deduplicates by filepath (was already done in REST `/search` endpoint but missing from MCP tool)
- `docs/specs/archive/KNOWLEDGE_MCP_V310_NEW_TOOLS_SPEC_IMPLEMENTED_2026-06-27.md` — archived spec

### Changed
- **`knowledge-mcp-server` v3.1.0** — all 9 built-in tool descriptions updated with "Not for:" routing hints in both `_BUILTIN_TOOL_DEFAULTS` (Settings UI) and function docstrings (MCP manifest)
- **`knowledge-mcp-server` v3.1.0** — `_fts_search` and `_semantic_search` SELECTs now include `c.ordinal` (prerequisite for contextual expansion)
- **`knowledge-mcp-server` v3.1.0** — `ui.html` quick-start verify list updated: removed hardcoded "5 built-in MCP tools" count; added 3 new tools to verify list
- `docs/specs/pending/INDEX.md` — v3.1.0 spec removed from High Priority; added to Recently Completed

### Migration Checklist (v2.38.0)

- [ ] `knowledge-mcp-server/pyproject.toml` version is `3.1.0`
- [ ] `knowledge-mcp-server/CHANGELOG.md` has `[3.1.0]` entry
- [ ] `search_knowledge` MCP tool returns "Context (adjacent sections...)" section for top result
- [ ] `get_related_articles`, `add_note`, `get_recent_articles` appear in MCP tool list
- [ ] All 4 version files incremented (CLAUDE_INIT v1.2.30→v1.2.31, CLAUDE_UPDATE v1.2.31→v1.2.32, AI_INIT v2.1.23→v2.1.24, AI_UPDATE v2.2.26→v2.2.27)

---

## [2.37.0] - 2026-06-27

### Added
- `docs/articles/al/BC_TEST_ISOLATION_PER_METHOD_ROLLBACK_PATTERNS.md` — Patterns article: three failure modes from per-method DB rollback in AL test codeunits (IsInitialized flag, SingleInstance library state, item journal blank Gen. Bus. Posting Group), with combined Initialize() template
- `docs/articles/teachable-moments/TM_88_ISINITIALIZED_ROLLBACK_DETECTION.md` — TM #88: IsInitialized stays true after per-method DB rollback; sentinel record check pattern
- `docs/articles/teachable-moments/TM_89_TEST_SETUP_NO_SERIES_GAPS.md` — TM #89: "Only the Nth test fails" — Quote Nos. empty because all No. Series fields must be seeded; ambient state masking pattern

### Migration Checklist (v2.37.0)

- [ ] `docs/articles/al/BC_TEST_ISOLATION_PER_METHOD_ROLLBACK_PATTERNS.md` exists with `**Doc Type**: AL Language`
- [ ] `docs/articles/teachable-moments/TM_88_ISINITIALIZED_ROLLBACK_DETECTION.md` exists
- [ ] `docs/articles/teachable-moments/TM_89_TEST_SETUP_NO_SERIES_GAPS.md` exists
- [ ] `docs/articles/INDEX.md`: Total=193, Last Updated v2.37.0
- [ ] All 4 version files incremented (CLAUDE_INIT v1.2.29→v1.2.30, CLAUDE_UPDATE v1.2.30→v1.2.31, AI_INIT v2.1.22→v2.1.23, AI_UPDATE v2.2.25→v2.2.26)

---

## [2.36.0] - 2026-06-27

### Added
- `docs/articles/teachable-moments/TM_87_KB_LOOKUP_COMPLEMENTS_CODE_NAVIGATION.md` — TM #87: KB lookup and code navigation tools are complementary, not competing; both apply to implementation/design tasks

### Fixed
- `.claude/rules/task_assessment.md`: addendum added — for implementation/design tasks, both KB lookup and code navigation tool categories apply simultaneously; running one does not substitute for the other
- `.github/instructions/pre-task-assessment.instructions.md`: same addendum in Copilot mirror (self-contained, no cross-references)

### Migration Checklist (v2.36.0)

- [ ] `docs/articles/teachable-moments/TM_87_KB_LOOKUP_COMPLEMENTS_CODE_NAVIGATION.md` exists
- [ ] `.claude/rules/task_assessment.md` contains "**For implementation and design tasks**" addendum
- [ ] `.github/instructions/pre-task-assessment.instructions.md` contains same addendum
- [ ] `docs/articles/INDEX.md`: Total=190, Last Updated v2.36.0
- [ ] All 4 version files incremented (CLAUDE_INIT v1.2.28→v1.2.29, CLAUDE_UPDATE v1.2.29→v1.2.30, AI_INIT v2.1.21→v2.1.22, AI_UPDATE v2.2.24→v2.2.25)

---

## [2.35.0] - 2026-06-27

### Fixed
- `review_mode_selection.md` + Copilot mirror: added **Implicit vs Explicit** section — implicit review requests ("run a reviewer", "review the changes") route by PR content; only the literal `/review` command invokes the bundled skill (workflow pipeline). Removed incorrect claim that the `/review` skill is "inline-only".
- `CLAUDE.md`: `/review` skill description corrected to match the rule.

### Migration Checklist (v2.35.0)

- [ ] `review_mode_selection.md` contains `## Implicit vs Explicit Review Requests` section
- [ ] Decision table row 1 reads "Implicit request — pure-doc PR"
- [ ] Copilot mirror (`.github/instructions/review-mode-selection.instructions.md`) matches
- [ ] `CLAUDE.md` `/review` row no longer says "always runs the workflow pipeline"
- [ ] All 4 version files incremented (CLAUDE_INIT v1.2.27→v1.2.28, CLAUDE_UPDATE v1.2.28→v1.2.29, AI_INIT v2.1.20→v2.1.21, AI_UPDATE v2.2.23→v2.2.24)

---

## [2.34.0] - 2026-06-27

### Added
- `docs/articles/teachable-moments/TM_86_BC_DUPLICATE_PACKAGEID_UNPUBLISH_PATTERN.md` — TM #86: BC "Duplicate Package ID" — Unpublish via Docker Before Republishing; documents that `packageId` is derived from the public symbol signature only (not IL code), so same-version republishes after body-only fixes require Unpublish-NAVApp + Uninstall-NAVApp via Docker before re-publishing

### Fixed
- Article format: added `**Doc Type**`, `**Tags**`, `**Date Added**`, and separator block; corrected TM number from #80 (taken) to #86; removed broken cross-reference to non-existent TM file; updated H1 title to standard em-dash format

### Migration Checklist (v2.34.0)

- [ ] `docs/articles/teachable-moments/TM_86_BC_DUPLICATE_PACKAGEID_UNPUBLISH_PATTERN.md` exists with `**Doc Type**: Teachable Moment`
- [ ] `docs/articles/INDEX.md`: Other=30, Total=189, Last Updated v2.34.0
- [ ] All 4 version files incremented (CLAUDE_INIT v1.2.26→v1.2.27, CLAUDE_UPDATE v1.2.27→v1.2.28, AI_INIT v2.1.19→v2.1.20, AI_UPDATE v2.2.22→v2.2.23)

---

## [2.33.0] - 2026-06-26

### Added
- `SESSION_LOG.md`: session entry for PR #320 (v2.32.0 — maintenance pass)

### Fixed
- `docs/specs/pending/INDEX.md`: Last Updated corrected from v2.31.0 → v2.33.0

### Migration Checklist (v2.33.0)

- [ ] `SESSION_LOG.md` top entry is `## Session 2026-06-26 UTC (v2.32.0 — maintenance pass)`
- [ ] `docs/specs/pending/INDEX.md`: Last Updated shows `v2.33.0`
- [ ] All 4 version files incremented (CLAUDE_INIT v1.2.25→v1.2.26, CLAUDE_UPDATE v1.2.26→v1.2.27, AI_INIT v2.1.18→v2.1.19, AI_UPDATE v2.2.21→v2.2.22)

---

## [2.32.0] - 2026-06-26

### Added

- `SESSION_LOG.md` — 4 missing session entries added for PRs #315 (v2.27.0), #317 (v2.29.0), #318 (v2.30.0), and #319 (v2.31.0); each entry includes work completed, files modified, and version bump details
- `docs/articles/teachable-moments/TM_85_STALE_PLAN_REEXECUTION_RISK.md` — TM #85: Stale Plan File Re-execution Risk After CLI Crash; documents the behavioral gap where a plan for completed work re-surfaces after a CLI crash with no "done" marker; fix: cross-reference git log against plan file before acting

### Fixed

- `docs/specs/pending/INDEX.md` — Last Updated date corrected from v2.30.0 to v2.31.0 (two new articles shipped in PR #319 but the date was not updated)

### Migration Checklist (v2.32.0)

- [ ] `docs/articles/teachable-moments/TM_85_STALE_PLAN_REEXECUTION_RISK.md` exists with `**Doc Type**: Teachable Moment`
- [ ] `docs/articles/INDEX.md`: Other=29, Total=188
- [ ] `SESSION_LOG.md` has entries for PRs #315, #317, #318, #319 with version bumps included
- [ ] `docs/specs/pending/INDEX.md`: Last Updated shows `v2.31.0`
- [ ] All 4 version files incremented (CLAUDE_INIT v1.2.24→v1.2.25, CLAUDE_UPDATE v1.2.25→v1.2.26, AI_INIT v2.1.17→v2.1.18, AI_UPDATE v2.2.20→v2.2.21)

---

## [2.31.0] - 2026-06-26

### Added

- `docs/articles/tools/AL_LSP_MCP_SERVER.md` — complete reference for the AL LSP MCP bridge: 11-tool ToolSearch load line, tool comparison table vs `al-language-server`, environment variables, common workflows, troubleshooting table, architecture diagram; fills the reference already cited in `.claude/rules/mcp_tools.md`
- `docs/articles/al/AL_BC_DOCKER_PUBLISH_GUIDE.md` — how-to guide for publishing AL apps to a BC Docker container via `al publishapp` CLI; documents `--tenant default` requirement, `al_publish` MCP limitation, connectivity diagnostics, and `launch.json` reference

### Fixed

- `docs/articles/teachable-moments/TM_83_TECH_SPECIFIC_EXCEPTIONS_DEDICATED_RULE_FILE.md` — table column alignment and numbered list formatting

### Migration Checklist (v2.31.0)

- [ ] `docs/articles/tools/AL_LSP_MCP_SERVER.md` exists with `**Doc Type**: How-To Guide`, Tags, 70-underscore separators, and ToolSearch load line
- [ ] `docs/articles/al/AL_BC_DOCKER_PUBLISH_GUIDE.md` exists with `**Doc Type**: How-To Guide`, Tags, 70-underscore separators
- [ ] `docs/articles/INDEX.md` Best Practices count is 113, Total is 187
- [ ] No root-level `AL_LSP_MCP_SERVER.md` or `AL_BC_DOCKER_PUBLISH_GUIDE.md` committed (stale copies discarded)

---

## [2.30.0] - 2026-06-26

### Added

- `docs/articles/teachable-moments/TM_84_REVIEW_MODE_SELECTION.md` — TM #84: review mode selection incident; documents when to use workflow review vs. inline review vs. quick check
- `.claude/rules/review_mode_selection.md` — rule: mode definitions (workflow/inline/quick check), decision table, pure-doc definition (`.json`, `.yml`, `.yaml`, `.toml`), ambiguous-case protocol
- `.github/instructions/review-mode-selection.instructions.md` — self-contained Copilot mirror with `applyTo: "**"`; full decision table and pure-doc definition inlined
- `CLAUDE.md` §Available Skills — one-line pointer to `.claude/rules/review_mode_selection.md` under `/review`
- `.github/copilot-instructions.md` — guardrail #23 pointing to `review-mode-selection.instructions.md`

### Migration Checklist (v2.30.0)

- [ ] `docs/articles/teachable-moments/TM_84_REVIEW_MODE_SELECTION.md` exists with `**Doc Type**: Teachable Moment`
- [ ] `.claude/rules/review_mode_selection.md` exists with mode definitions block, decision table, and pure-doc definition (including `.yaml`, `.toml`)
- [ ] `.github/instructions/review-mode-selection.instructions.md` exists with `applyTo: "**"` and is self-contained (no `.claude/rules/` references)
- [ ] `docs/articles/INDEX.md` Other count is 28, Total is 185
- [ ] `docs/specs/pending/INDEX.md` review mode selection row removed; High Priority table has placeholder row
- [ ] `CLAUDE.md` `/review` row in Available Skills contains one-line pointer to `.claude/rules/review_mode_selection.md`
- [ ] `.github/copilot-instructions.md` guardrail #23 entry present after #22

---

## [2.29.0] - 2026-06-26

### Fixed

- `docs/articles/teachable-moments/TM_57_AL_MCP_CANONICAL_COMPILE_INVOCATION.md` — `parameters` wrapper count corrected from Four to Five; `al_inspectpage` added to the list. Root Cause section strengthened with silent-failure explanation. Project-specific path placeholder neutralised (`Be-Terna Retail` → `YourProject`).
- `docs/articles/INDEX.md` — TM #57 row added (Other 26→27, Total 183→184).
- Legacy `docs/teachable-moments/TM_57_AL_MCP_CANONICAL_COMPILE_INVOCATION_CONCISE.md` retired — Grade D (missing metadata, dead `docs/knowledge/knowledge/` paths, self-referential entry); superseded by the indexed article above.

### Migration Checklist (v2.29.0)

- [ ] `docs/articles/teachable-moments/TM_57_AL_MCP_CANONICAL_COMPILE_INVOCATION.md` exists with `**Doc Type**: Teachable Moment` metadata and five tools in the wrapper list
- [ ] `docs/articles/INDEX.md` Other count is 27, Total is 184
- [ ] `docs/teachable-moments/TM_57_AL_MCP_CANONICAL_COMPILE_INVOCATION_CONCISE.md` does NOT exist (retired)

---

## [2.28.0] - 2026-06-26

### Added

- `docs/articles/teachable-moments/TM_83_TECH_SPECIFIC_EXCEPTIONS_DEDICATED_RULE_FILE.md` — TM #83: tech-specific exceptions belong in dedicated rule files; documents 3-round sync failure incident from PR #312 and the dedicated-file-pair pattern that resolved it
- `.claude/rules/dedicated_rule_vs_amend.md` — rule: when to create a dedicated rule file vs. amend an existing one (three-condition decision: tech-specific + non-trivial + mirror obligation)
- `.github/instructions/dedicated-rule-vs-amend.instructions.md` — self-contained Copilot mirror of the above rule

### Migration Checklist (v2.28.0)

- [ ] `docs/articles/teachable-moments/TM_83_TECH_SPECIFIC_EXCEPTIONS_DEDICATED_RULE_FILE.md` exists
- [ ] `.claude/rules/dedicated_rule_vs_amend.md` exists with the three-condition decision table
- [ ] `.github/instructions/dedicated-rule-vs-amend.instructions.md` exists with `applyTo: "**"` and is self-contained (no `.claude/rules/` references)
- [ ] `docs/articles/INDEX.md` count is 183, Other is 26

---

## [2.27.0] - 2026-06-26

### Fixed

- Dead version gate: `docs/instructions/AI_INIT.md` §Version Verification and 10 other files referenced `.github/AI_INIT.md` / `.github/AI_UPDATE.md` — paths that don't exist. All functional references corrected to `docs/instructions/AI_INIT.md` and `docs/instructions/AI_UPDATE.md`. Shutdown skill version-bump list and session-shutdown Copilot prompt gate exception rule also fixed.

---

## [2.26.0] - 2026-06-26

### Added

- `.claude/rules/al_bc_serena.md` — dedicated rule for AL/Business Central tasks: use Serena MCP for all symbol work (not Explore agents or Grep); fires in all agent contexts without exception; Step 0 mandates active-project verification before any symbol operation
- `.github/instructions/al-bc-serena.instructions.md` — self-contained Copilot mirror; Step 0 inlined as 3-step procedure (no cross-ref to `.claude/rules/` which Copilot agents cannot read)

### Changed

- `docs/patterns/SERENA_VS_EXPLORE_INVESTIGATION_PATTERN.md` — one pointer line added after Rule of Thumb blockquote: AL/BC exception with links to both rule files

### Fixed

- `knowledge-mcp-server/start.ps1` and `install.ps1` — pip install extras: changed `pip install -e $dir` to `pip install -e "$dir[format,upload]"` so that mdformat and upload dependencies install correctly (PR #311)

### Migration Checklist (v2.26.0)

- [ ] `.claude/rules/al_bc_serena.md` exists
- [ ] `.github/instructions/al-bc-serena.instructions.md` exists and Step 0 is inlined (no `.claude/rules/` cross-ref)
- [ ] `docs/patterns/SERENA_VS_EXPLORE_INVESTIGATION_PATTERN.md` has AL/BC exception pointer line after Rule of Thumb
- **Known residual**: line 85 of `SERENA_VS_EXPLORE_INVESTIGATION_PATTERN.md` still mentions "explore agent" as an AL fallback in the anti-pattern section — intentionally not changed; `al_bc_serena.md` overrides it

---

## [2.25.0] - 2026-06-25

### Added

- `.claude/rules/cross_repo_guard.md` — new rule (user-authored): when a task prompt contains an absolute path outside the session's git root, STOP before planning and ask which repo is the target. Two-confirmation requirement for git operations outside CWD.
- `.github/instructions/cross-repo-guard.instructions.md` — Copilot mirror of the above (guardrail #22)
- `docs/articles/teachable-moments/TM_82_CROSS_REPO_TASK_GUARD.md` — incident analysis: cross-repo path ambiguity; both guide and target patterns look lexically identical; only confirmation resolves it

### Changed

- `CLAUDE.md` — Cross-Repo Guard section added to Core Conventions (same pattern as Branch Before Edit and Violation Response)
- `.github/copilot-instructions.md` — guardrail #22 registered; escape-hatch clause ("user fully specified with exact code") removed from §2 inline exception list (sync with `task_assessment.md`)
- `.github/instructions/pre-task-assessment.instructions.md` — escape-hatch clause removed (sync fix from v2.24.0)

### Migration Checklist (v2.25.0)

- [ ] `.claude/rules/cross_repo_guard.md` exists
- [ ] `.github/instructions/cross-repo-guard.instructions.md` exists
- [ ] `CLAUDE.md` has a `### Cross-Repo Guard` section under Core Conventions
- [ ] `copilot-instructions.md` lists guardrail #22 pointing to `cross-repo-guard.instructions.md`
- [ ] Neither `pre-task-assessment.instructions.md` nor `copilot-instructions.md` contains the phrase "fully specified with exact code"

---

## [2.24.0] - 2026-06-25

### Context

The MCP-first behavioral rule had been documented and restructured three times (TM #73, #75, #79) without sticking. Root cause analysis in a user discussion session revealed that all three fixes assumed better-placed text instructions would change behavior. They didn't — because the failure was behavioral inertia: inline tools (Grep, Read, Glob) have zero friction, and specialized tools (Serena, search_knowledge, sequentialthinking) require a conscious choice that never got made.

The user identified the fix: MCP tools have description metadata. If you read the description of available tools at task start, the descriptions themselves tell you when to use each one. No rule that names specific tools is needed — the descriptions ARE the routing table. This approach is also tool-agnostic: new MCPs added to the project automatically route correctly via their descriptions.

### Changed

- `.claude/rules/task_assessment.md` — Trigger 1 rewritten: tool-agnostic check (scan descriptions, try matching tool first); trivial exception narrowed to single-line/typo changes and one-sentence factual answers only
- `.claude/rules/mcp_tools.md` — Removed `§KB-First Response Loop` (6-step named-tool loop); retained `§KB Lookup Guardrail` (max 3 lookups/response), `§Serena — Active Project` check, and `§Fallback`
- `CLAUDE.md` — `## Default Work Mode` simplified to one sentence + enforcement gate reference; `## Knowledge-First Response Protocol (SOP)` section removed; orphaned meta-rule removed
- `.github/copilot-instructions.md` — `§3a` KB-First loop replaced with agnostic scan-descriptions rule; `§2` delegation statement simplified; dead anchor to `mcp_tools.md §KB-First Response Loop` fixed
- `.github/instructions/pre-task-assessment.instructions.md` — Trigger 1 mirrored to match agnostic approach
- `.claude/AI_INIT.md` / `.claude/AI_UPDATE.md` — Prominent behavioral-change callout added; verification steps updated; v1.2.17 / v1.2.18

### Added

- `docs/articles/teachable-moments/TM_81_MCP_TOOL_DESCRIPTION_ROUTING.md` — Full KB article documenting the behavioral inertia diagnosis, why three previous fixes failed, and the description-based routing approach
- `docs/articles/INDEX.md` — TM #81 registered; total 180→181

### Updated (cross-references cleaned up)

- `docs/articles/al/AL_CODE_REVIEW_7_ANGLE_METHODOLOGY.md` — dead link to `mcp_tools.md §KB-First Response Loop` replaced with `task_assessment.md`
- `docs/articles/teachable-moments/TM_73_*.md` — Superseded-by TM #81 note added
- `docs/articles/teachable-moments/TM_74_*.md` — Superseded-by TM #81 note added

### Migration Checklist (v2.24.0)

- [ ] `CLAUDE.md` — `## Default Work Mode` is one sentence + enforcement gate reference (no multi-step loop)
- [ ] `CLAUDE.md` — `## Knowledge-First Response Protocol` section does NOT exist
- [ ] `.claude/rules/mcp_tools.md` — does NOT contain `§KB-First Response Loop`; DOES contain `§KB Lookup Guardrail`
- [ ] `.claude/rules/task_assessment.md` — Trigger 1 is the tool-agnostic 4-step check (scan → read descriptions → try → sequentialthinking for complex)
- [ ] `.github/instructions/pre-task-assessment.instructions.md` — Trigger 1 uses agnostic language (no specific tool names)

---

## [2.23.0] - 2026-06-25

### Added
- `knowledge-mcp-server`: Configurable similarity thresholds — `sim_similar` (default 0.85) and `sim_likely_duplicate` (default 0.92) stored in meta table, editable via Settings UI sliders; `GET/POST /similarity-config` routes
- `knowledge-mcp-server`: Rescan progress bar — `_SIM_SCAN_PROGRESS` dict + `progress_callback` + UI polling via `setInterval(3000)`; eliminates blind 10 s timeout
- `knowledge-mcp-server`: Similar Articles and Skipped Files sections moved from Documents tab to Quality tab
- `knowledge-mcp-server`: `DELETE /similarities/{id}/delete-one` now removes file from disk via REPO_ROOT-anchored path resolution; returns `file_deleted` bool; 503 on DB lock
- `knowledge-mcp-server`: `POST /similarities/dismiss-all` — dismiss all undismissed pairs in one call
- `knowledge-mcp-server`: `POST /quality-check-one/{doc_id}` — re-run quality check for a single article; Scan button added to each quality article row
- `knowledge-mcp-server`: Article `date_added` shown in similarity pairs table with "newer" indicator

### Updated
- `docs/articles/INDEX.md` — removed 6 outdated/consolidated articles; total 187→180 (also corrected pre-existing off-by-one)

### Removed
- `docs/articles/SESSION_LOG_MANAGEMENT.md` — superseded by session archive pattern
- `docs/articles/csharp/CSHARP_MODERN_FEATURES_GUIDE.md` — quality score insufficient; outdated content
- `docs/articles/csharp/CSHARP_OOP_GUIDE.md` — quality score insufficient; outdated content
- `docs/articles/csharp/CSHARP_STRING_HANDLING_GUIDE.md` — deleted via UI as part of feature testing
- `docs/articles/tools/AL_LSP_MCP_SERVER.md` — superseded by `AL_MCP_LSP_IMPLEMENTATION_GUIDE.md`
- `docs/articles/tools/SERENA_SETUP.md` — superseded by `SERENA_MCP_COPILOT_CLI_SETUP.md`

---

## [2.22.0] - 2026-06-24

### Added
- `.claude/rules/task_assessment.md` — Pre-Task Assessment Gate: two-trigger enforcement gate (pre-task check + mid-task escalation) for MCP-first and agent-delegation defaults
- `.github/instructions/pre-task-assessment.instructions.md` — Copilot-side always-loaded enforcement gate (guardrail #23)
- `.github/instructions/task-start-docs-scan.instructions.md` — Guardrail #17: scan pending specs, session log, and KB before starting
- `.github/instructions/content-map-guardrail.instructions.md` — Guardrail #18: use CONTENT_MAP.md for KB navigation
- `.github/instructions/sequential-thinking-guardrail.instructions.md` — Guardrail #19: use sequential thinking before multi-step work
- `.github/instructions/mcp-servers-policy.instructions.md` — Guardrail #20: MCP/language-server-first policy for Copilot
- `.github/instructions/stop-protocol.instructions.md` — Guardrail #21: stop on error, state root cause
  <!-- guardrail #22 (no-apology) already exists as `.github/instructions/no-apology.instructions.md` from PR #303 — not added here -->
- `docs/articles/teachable-moments/TM_79_PRE_TASK_ASSESSMENT_GATE.md` — New KB article (renumbered from draft TM #65)
- `docs/articles/teachable-moments/TM_80_GUARDRAIL_EXTRACTION_TO_INSTRUCTIONS_FILES.md` — New KB article (renumbered from draft TM #76)

### Updated
- `CLAUDE.md` — Default Work Mode: enforcement gate reference added
- `.claude/rules/plan_quality_gate.md` — Relationship to Task Assessment section added
- `docs/articles/INDEX.md` — TM #79 and TM #80 registered; total 185→187
- `docs/CONTENT_MAP.md` — TM #79 and TM #80 entries added
- `docs/instructions/AI_UPDATE.md` — Step 5f `.github/instructions/` count fixed (27 total = 4 pre-existing + 17 from v2.21.0 + 6 new in v2.22.0); added Step 5g: verify `.claude/rules/task_assessment.md` exists

### Migration Checklist (v2.22.0)

- [ ] `.claude/rules/task_assessment.md` — file exists
- [ ] `.github/instructions/pre-task-assessment.instructions.md` — file exists
- [ ] `.github/instructions/task-start-docs-scan.instructions.md` — file exists
- [ ] `.github/instructions/content-map-guardrail.instructions.md` — file exists
- [ ] `.github/instructions/sequential-thinking-guardrail.instructions.md` — file exists
- [ ] `.github/instructions/mcp-servers-policy.instructions.md` — file exists
- [ ] `.github/instructions/stop-protocol.instructions.md` — file exists
- [ ] `.github/instructions/` total count is 27
- [ ] `CLAUDE.md` Default Work Mode contains "Enforcement gate" reference
- [ ] `docs/articles/INDEX.md` total count is 187

---

## [2.21.0] - 2026-06-24

### Added
- `.github/instructions/agent-handoff.instructions.md` — Copilot mirror of agent_handoff.md: stop-and-wait hand-off pattern
- `.github/instructions/branch-before-edit.instructions.md` — Copilot mirror of branch_before_edit.md: branch gate before any file edit
- `.github/instructions/discussion-first.instructions.md` — Copilot mirror of discussion_first.md: discuss problem with user before planning or coding
- `.github/instructions/documentation.instructions.md` — Copilot mirror of documentation.md: doc file location rules and quality standards (`applyTo: "**"`)
- `.github/instructions/no-apology.instructions.md` — Copilot mirror of no_apology.md: technical root-cause response, no expressions of regret
- `.github/instructions/plan-quality-gate.instructions.md` — Copilot mirror of plan_quality_gate.md: 80/20 planning rule, B-grade gate before implementation
- `.github/instructions/pr-merge-approval.instructions.md` — Copilot mirror of pr_merge_approval.md: never merge PR without explicit user instruction
- `.github/instructions/security.instructions.md` — Copilot mirror of security.md: pre-commit checks, security requirements, code quality (`applyTo: "**"`)
- `.github/instructions/specification.instructions.md` — Copilot mirror of specification.md: spec file creation rules (`applyTo: "**"`)
- `.github/instructions/testing-standards.instructions.md` — Copilot mirror of testing.md: general testing standards, AAA pattern, test naming (`applyTo: "**"`)
- `.github/instructions/tool-retry.instructions.md` — Copilot mirror of tool_retry.md: max 2 attempts per tool+query combination
- `.github/instructions/violation-response.instructions.md` — Copilot mirror of violation_response.md: stop, root-cause analysis, fix before resuming
- `.github/instructions/complete-lifecycle.instructions.md` — do not stop halfway: full lifecycle is implement → test → document → update indexes (`applyTo: "**"`)
- `.github/instructions/paused-task-state.instructions.md` — write paused tasks to SESSION_LOG.md before context reset; treat all next-steps as unconfirmed after reset (`applyTo: "**"`)
- `.github/instructions/state-persistence.instructions.md` — save execution checkpoints at meaningful milestones for multi-step tasks (`applyTo: "**"`)
- `.github/instructions/uncertainty-handling.instructions.md` — stop and surface 2–3 options with costs when multiple approaches exist; wait for confirmation (`applyTo: "**"`)
- `.github/instructions/verification-first.instructions.md` — never assert file content, git state, or command output without checking; zero hallucination on state (`applyTo: "**"`)

### Updated
- `.github/copilot-instructions.md` — Reliability Guardrails Snapshot section (items 0–20) replaced with pointer to `.github/instructions/` files
- `docs/instructions/AI_UPDATE.md` — v2.2.10: Step 5f added to verify `.github/instructions/` contains 21 files total

### Migration Checklist (v2.21.0)

- [ ] `.github/instructions/agent-handoff.instructions.md` — file exists
- [ ] `.github/instructions/branch-before-edit.instructions.md` — file exists
- [ ] `.github/instructions/discussion-first.instructions.md` — file exists
- [ ] `.github/instructions/documentation.instructions.md` — file exists
- [ ] `.github/instructions/no-apology.instructions.md` — file exists
- [ ] `.github/instructions/plan-quality-gate.instructions.md` — file exists
- [ ] `.github/instructions/pr-merge-approval.instructions.md` — file exists
- [ ] `.github/instructions/security.instructions.md` — file exists
- [ ] `.github/instructions/specification.instructions.md` — file exists
- [ ] `.github/instructions/testing-standards.instructions.md` — file exists
- [ ] `.github/instructions/tool-retry.instructions.md` — file exists
- [ ] `.github/instructions/violation-response.instructions.md` — file exists
- [ ] `.github/instructions/complete-lifecycle.instructions.md` — file exists
- [ ] `.github/instructions/paused-task-state.instructions.md` — file exists
- [ ] `.github/instructions/state-persistence.instructions.md` — file exists
- [ ] `.github/instructions/uncertainty-handling.instructions.md` — file exists
- [ ] `.github/instructions/verification-first.instructions.md` — file exists
- [ ] `.github/instructions/` total count is 21
- [ ] Reliability Guardrails Snapshot section removed from `.github/copilot-instructions.md`
- [ ] `## Behavioral Rules` section added to `.github/copilot-instructions.md` (pointer to `.github/instructions/` files)

---

## [2.20.0] - 2026-06-24

### Added
- **`.claude/rules/branch_before_edit.md`** — new always-on rule: before any `Edit` or `Write`
  call, verify the current branch is not `main`. If it is, create a branch first. This gates
  at the actual edit boundary, not at session start — closing the gap where init-time branch
  suggestions don't fire when tasks start mid-conversation.
- **`.claude/rules/violation_response.md`** — new always-on rule: when a rule violation is
  identified, stop the current task, perform root cause analysis (which rule, when the gate
  should have fired, why it didn't, what closes the gap), write the fix to disk, then resume.
  Acknowledging and continuing is not a valid response.
- **TM #78** (`docs/articles/teachable-moments/TM_78_BRANCH_BEFORE_EDIT_VIOLATION.md`) —
  documents the incident, root cause (init-time check vs edit-boundary check), and the
  anchor-to-action pattern shared with `agent_handoff.md`.

### Updated
- **`.claude/AI_UPDATE.md`** — v1.2.15: rules checklist corrected from 9→14 (was missing
  `discussion_first`, `plan_quality_gate`, `pr_merge_approval`, and the two new rules); skills
  checklist updated 5→6 to include `discussion/SKILL.md`.
- **`.claude/AI_INIT.md`** — skills count 5→6; rules count 12→14.
- **`docs/instructions/AI_UPDATE.md`** — v2.2.9: new Step 5e verifies `.claude/skills/`
  contains all 6 standard skills.
- **`docs/articles/INDEX.md`** — TM #78 added, total 183→184.

### Migration Checklist (v2.20.0)

- [ ] `.claude/rules/branch_before_edit.md` — file exists
- [ ] `.claude/rules/violation_response.md` — file exists
- [ ] `.claude/skills/discussion/SKILL.md` — file exists (6th standard skill)
- [ ] `.claude/AI_UPDATE.md` and `.claude/AI_INIT.md` — rule count is 14 and skill count is 6 in all instruction files (covers stale counts in both)

---

## [2.19.0] - 2026-06-23

### Added
- **`.claude/rules/pr_merge_approval.md`** — new behavioral rule: never merge a PR without
  explicit user instruction. After `gh pr create`, stop and report the PR URL; only run
  `gh pr merge` when the user explicitly says "merge" / "ok merge". Each PR requires its
  own instruction — prior approval does not carry forward.

### Updated
- **`.github/copilot-instructions.md`** — PR merge approval rule added as item 18 in the
  Reliability Guardrails Snapshot section.
- **`.claude/rules/mcp_tools.md`** — new `## Serena — Active Project` section: verify active
  project with `get_current_config` before using Serena tools; call `activate_project` if
  mismatched; rule against hardcoding machine-specific `mcp__serena-<name>__*` prefixes.
- **`.claude/AI_INIT.md`** — v1.2.13; rule count corrected 11 → 12 (was stale at 9).
- **`.claude/AI_UPDATE.md`** — v1.2.14.
- **`docs/instructions/AI_INIT.md`** — v2.1.7; **`docs/instructions/AI_UPDATE.md`** — v2.2.8.

---

## [2.18.0] - 2026-06-16

### Added
- **Default Work Mode** — new session-anchored behavioral gate in `CLAUDE.md`: MCP tools first,
  agents second, inline manual work (Grep, Read, Glob, direct code) last resort.
  Closes the gap where the KB-first loop and delegation rules existed but had no general trigger,
  causing the assistant to default to inline work instead of reaching for tools or agents.

### Updated
- **`CLAUDE.md`** — new `## Default Work Mode` section (three-tier hierarchy); KB-SOP step 4
  scoped to implementation tasks with default-first delegate framing.
- **`.claude/rules/mcp_tools.md`** — preamble added to KB-First Response Loop; step 5 updated
  from conditional-delegate to default-first-delegate framing.
- **`.github/copilot-instructions.md`** — Agent Coordination section reframed from opt-in
  delegation to default-first (do-it-yourself is the exception); §3a step 4 updated to match.

---

## [2.17.4] - 2026-06-16

### Changed
- **`knowledge-mcp-server` v3.0.2** — Partial re-index on `INDEX.md` change: only re-queues
  files whose metadata (title, tags, category, date_added) actually differs from the newly parsed
  row, instead of unconditionally re-indexing every covered file. DB query narrowed to
  `INDEX.md`-managed files only. (PR #291)

---

## [2.17.3] - 2026-06-16

### Added
- **`knowledge-mcp-server` v3.0.1** — Embed Index tab: new dashboard tab showing per-doc embedding
  status with filter pills (All / Done / Pending / In Progress / Failed), per-row status badges,
  error text on failed rows, and a per-row Process button. Retry endpoints:
  `POST /embed/retry-failed`, `POST /embed/retry-all`, `POST /embed/retry/{doc_id}`.
  Embed Failures badge on Overview tab links directly to Index tab. (PR #289)

### Fixed
- XSS guard on `statusBadge` fallback value.
- TOCTOU race on single-doc retry (`AND status!='running'` in UPDATE).

---

## [2.17.2] - 2026-06-16

### Added
- **`knowledge-mcp-server` v3.0.0 (breaking)** — BGE-M3 dense+sparse upgrade: `BGEM3FlagModel`
  (FlagEmbedding) replaces `TextEmbedding` (fastembed); sparse retrieval adds a third RRF leg
  alongside FTS5 and dense vector. `chunks_sparse_index` table with FK `ON DELETE CASCADE`.
  Auto-install deps on startup for Windows Service restarts.

### Fixed
- Windows Service cp1252 encoding crash — stdout/stderr reconfigured to UTF-8 with replace
  fallback; Unicode arrow replaced with ASCII in log output. (PR #288)

---

## [2.17.1] - 2026-06-16

### Fixed
- **`knowledge-mcp-server` v2.5.2** — Preserve analytics across re-index: `doc_hits.doc_id`
  had `ON DELETE CASCADE` on `documents(id)`, wiping all analytics whenever INDEX.md changes
  caused articles to be deleted and re-inserted with new IDs. Fix: nullify `doc_id` before
  DELETE, add `filepath` column to `doc_hits` for re-linking, re-link orphaned rows after
  upserts. Startup migration adds column and runs backfill. (PR #287)

---

## [2.17.0] - 2026-06-16

### Added
- **KB-First Response Loop** — mandatory behavioral SOP across all AI instruction files.
  `search_knowledge` is always the first action; training data / web search are fallback only
  when KB returns nothing or a doubtful result. `sequentialthinking` follows for complex
  questions; each sub-question inside sequential repeats the KB lookup. Agent delegation added
  as step 5 for parallelism or specialist tasks. Max-3-lookup guardrail prevents infinite loops.

### Updated
- **`.claude/rules/mcp_tools.md`** — replaced "Search before you think" rule with full
  6-step KB-First Response Loop (canonical definition). Offline guardrail preserved in §Fallback.
- **`CLAUDE.md`** — new `## Knowledge-First Response Protocol (SOP)` section inserted before
  Core Conventions for session-start visibility; meta-rule updated to permit behavioral SOP
  exceptions.
- **`.github/copilot-instructions.md §3a`** — rule block replaced with summary stub + pointer
  to `mcp_tools.md` canonical.
- **`.claude/AI_UPDATE.md`** — v1.2.12; **`.claude/AI_INIT.md`** — v1.2.11.
- **`docs/instructions/AI_UPDATE.md`** — v2.2.6; **`docs/instructions/AI_INIT.md`** — v2.1.5.

---

## [2.16.3] - 2026-06-16

### Fixed
- **`knowledge-mcp-server` v2.5.1** — Reindex progress bar in Settings tab: after
  `saveIndexConfig()` triggers a background re-index, a progress bar appears below the save
  button driven by the existing `_statsTimer` (1500 ms cycle). Progress clears to
  "Re-index complete" when `index.building` drops to false. (PR #285)

---

## [2.16.2] - 2026-06-16

### Added
- **`knowledge-mcp-server` v2.5.0** — Staleness improvements: configurable staleness period
  (`staleness_days` in `meta` table, default 180); distinct badge states (orange **Stale** vs
  purple **Unverified**); Documents tab verified filter bar (All / Verified / Stale / Unverified);
  `POST /verify-all` endpoint; migration backfill so existing articles start as verified. (PR #284)

---

## [2.16.1] - 2026-06-16

### Added
- **`knowledge-mcp-server` v2.4.0** — `get_answer` MCP tool: hybrid search (top 3 results)
  synthesized via Ollama; returns answer + source citations; falls back to raw excerpts when
  Ollama is offline. Article staleness tracking: `verified_date` column on `documents`,
  `POST /doc/{doc_id}/verify`, stale badge on article cards. Search gap Create Article shortcut:
  Copy button on failed query rows in Analytics tab navigates to Upload tab. (PR #283)

---

## [2.16.0] - 2026-06-15

### Added
- **`docs/articles/al/AL_INTERFACE_ENUM_POLYMORPHISM_PATTERN.md`** — Comprehensive guide to AL interfaces: declaration syntax, `implements` keyword, enum + `Implementation =` binding (strategy pattern), full end-to-end example, BC24+ interface extension (`extends`) and type testing (`is`/`as` operators), BC26/runtime 15.0 `List of [Interface ...]` and `Dictionary of [Interface]`, AS0066 published interface restrictions, design guidelines.
- **`docs/articles/al/AL_SYSTEM_DEFINED_VARIABLES.md`** — Reference for all 6 AL system-defined variables: `Rec`, `xRec`, `CurrPage`, `CurrReport`, `RequestOptionsPage`, `CurrFieldNo`; includes `xRec` modification warning (shared state with `Rec`), `CurrPage.Update()` behavior, `CurrFieldNo = 0` diagnostic pattern, and common gotchas.

### Updated
- **`docs/articles/al/AL_LANGUAGE_FUNDAMENTALS.md`** — Added 3 gotchas: `case`/`Code` data type case-sensitivity, `break` statement vs `Break()` method distinction (loop-only vs loop+trigger), `continue` naming conflict with in-scope `Continue` procedure (BC 2025 wave 1+).
- **`docs/articles/INDEX.md`** — 173 → 175 articles; added entries for both new AL articles.

---

## [2.15.3] - 2026-06-15

### fix - Article quality post-audit: 31 articles fixed, 1 deleted

### Fixed
- **`docs/articles/MCP_SERVERS_REGISTRY.md`** — replaced personal Active Servers table (hardcoded ports, BE-Terna Retail project names) with `{{placeholder}}` template rows; added template note callout.
- **`docs/articles/MANDATORY_READ_BEFORE_STARTING.md`** — replaced hardcoded `:9121` Serena port (4 occurrences) with `{{SERENA_PORT}}`; replaced absolute AL compiler path with `{{AL_COMPILER_PATH}}`.
- **`docs/articles/SERENA_MULTI_INSTANCE_MAP.md`** — complete rewrite replacing all machine-specific content (8 server rows, user-specific paths, project names) with `{{placeholder}}` values.
- **`docs/articles/LOGGING_QUICK_REFERENCE.md`** — replaced project-specific `from src.utils.logging_config` import path with `{{your_package}}` placeholder.
- **`docs/articles/KNOWLEDGE_AUDIT_CYCLICAL_REVIEW.md`** — replaced specific Serena tool call with generic `mcp__{{serena-key}}__list_memories` pattern.
- **`docs/articles/agents/EXAMPLE_KNOWLEDGE_EXTRACTION_CONVERSATION.md`** — replaced project-specific name and path references with `{{YOUR_PROJECT}}` and `{{ai-instructions-dir}}` placeholders; added C#/.NET worked example.
- **`docs/articles/OLLAMA_WINDOWS_SERVICE_CENTRALIZED_MODELS.md`** — fixed `missing_h1`: H1 moved to line 1; raw YAML blob replaced with proper `**Tags**:` and `**Date Added**:` metadata.
- **`docs/articles/tools/AL_LSP_MCP_SERVER.md`** and **`docs/articles/tools/KNOWLEDGE_MCP_SERVER.md`** — `**Doc Type**: How-To Guide` → `**Doc Type**: Guide` (invalid label; `How-To Guide` not in `_LABEL_TO_DOCTYPE`).
- **`docs/articles/teachable-moments/TM_68_KNOWLEDGE_MCP_UPLOAD_IS_DB_ONLY.md`** — renamed `## The Rule` → `## Solution: Inject into raw_text, Not a File`; added `## Source`; expanded thin Why section.
- **`docs/articles/teachable-moments/TM_70_AGENT_TOOLS_LIST_MUST_MATCH_INSTRUCTIONS.md`** — renamed `## The two-layer agent model` → `## Root Cause: Two-Layer Agent Model`.
- **`docs/articles/teachable-moments/TM_71_AL_TEST_RESULTS_PARSE_XML_NOT_STREAMING_LOG.md`** — renamed `## Rule` → `## Fix: Parse the XUnit XML, Not the Streaming Log`; added `## Source`.
- **`docs/articles/agents/BGE_M3_MULTI_RETRIEVAL_PATTERN.md`** and **`BGE_V15_ASYMMETRIC_RETRIEVAL_PATTERN.md`** — H1 moved to line 1; metadata block placed after H1; H2 renamed to satisfy `pattern_no_when_to_use` check.
- **`docs/articles/agents/COPILOT_INTEGRATION_GUIDE.md`** — added historical note: `@workspace` workflow is the original approach (Feb 2026); article-auditor/article-writer is the current method.
- **`docs/articles/agents/DELEGATION_VERIFICATION_PATTERNS.md`** — removed superseded notice; replaced with `**See also**: COORDINATOR_AGENT_PATTERNS_COMPREHENSIVE.md`.
- **12 tools articles** — added missing `**Tags**:` metadata line to each.
- **2 root articles** (`TEMPLATE_AI_INIT_UPDATE_V1_2_0_PATCH.md`, `TEMPLATE_SCRIPT_PATH_RESOLUTION_BUG_FIX.md`) — added missing `**Doc Type**: Knowledge`.

### Removed
- **`docs/articles/VERIFICATION_CHECKLIST.md`** — deleted (task-specific AL checklist, not a reusable template article); row removed from `docs/articles/INDEX.md`.

### Migration Checklist (for AI_UPDATE.md Step 2)
- [ ] `docs/articles/VERIFICATION_CHECKLIST.md` — file does NOT exist (deleted)
- [ ] `docs/articles/tools/AL_LSP_MCP_SERVER.md` — `**Doc Type**: Guide` (not `How-To Guide`)
- [ ] `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` — `**Doc Type**: Guide` (not `How-To Guide`)
- [ ] `docs/articles/MCP_SERVERS_REGISTRY.md` — contains `{{this-repo-key}}` placeholder (not a hardcoded server list)
- [ ] `docs/articles/MANDATORY_READ_BEFORE_STARTING.md` — contains `{{SERENA_PORT}}` (not hardcoded `9121`)

---

## [2.15.2] - 2026-06-15

### feat - Article quality tooling: recheck_all.py + article-auditor + article-writer agents

### Added
- **`knowledge-mcp-server/recheck_all.py`** — offline batch re-scorer: reads all articles from the DB, runs `format_checker.py` against each, updates `quality_score` and `format_issues` columns in-place. Used to refresh DB scores after bulk article edits without re-uploading.
- **`.claude/agents/article-auditor.md`** — content-level auditor agent: reviews a single article or directory for thin sections, doc_type compliance failures, missing template sections, and duplicate coverage. Read-only.
- **`.claude/agents/article-writer.md`** — article creation agent: creates a new KB article from a topic + doc_type, routes to the correct subdirectory, enforces template structure, checks for duplicates first.

### Fixed
- **`knowledge-mcp-server/format_checker.py`** — `_check_structural` code-fence detection gap: edge cases involving horizontal rules (`---`) adjacent to code blocks were miscounted as unlabeled fences.

### Migration Checklist (for AI_UPDATE.md Step 2)
- [ ] `knowledge-mcp-server/recheck_all.py` — file exists
- [ ] `.claude/agents/article-auditor.md` — file exists
- [ ] `.claude/agents/article-writer.md` — file exists

---

## [2.15.1] - 2026-06-14

### refactor - KB articles moved from knowledge/ flat layout to docs/articles/ subdirs + AL dev agent rules

### Changed
- **`docs/articles/INDEX.md`** — 280→147 total (131 dangling rows removed; files that were listed in INDEX but never existed as source files were cleaned up). All 147 remaining links resolve to real files on disk.
- **`docs/articles/tools/KNOWLEDGE_MCP_SERVER.md`** — merged Startup Protocol health check + Server Operation Scripts section + `config.json` block from the now-deleted `docs/knowledge/knowledge/KNOWLEDGE_MCP_SERVER.md` companion card. Removed stale cross-reference to `knowledge/` path.
- **`.github/agents/developer-agent.md`** — AL workflow updated: compile step now explicitly requires ALCops with `ruleset.json`; `al_run_tests` required after every AL change.

### Added
- **`docs/articles/al/`** — new subdir with 38 AL language articles (moved from `docs/knowledge/knowledge/`)
- **`docs/articles/agents/`** — new subdir with 10 agent architecture articles
- **`docs/articles/csharp/`** — new subdir with 20 C# articles
- **`docs/articles/maui/`** — new subdir with 9 .NET MAUI articles
- **`docs/articles/tools/`** — 11 additional files moved in (Serena, Ollama, Copilot, VS Code tools)
- **`docs/articles/` root** — ~51 files moved in (Python guides, patterns, workarounds, misc)

### Removed
- **`docs/knowledge/knowledge/`** — 155 files moved out; 7 stale/duplicate files deleted (`CODE_INDEX_MCP_SERVER_1.md`, `PLAYWRIGHT_MCP_SERVER_1.md`, `SEQUENTIAL_THINKING_MCP_SERVER_1.md`, `Quality spec.md`, `Implement Centralized Local AI.md`, `_SPEC_TEMPLATE.md`, `AL_LANGUAGE_SERVER_MCP.md`, `AL_LSP_MCP_SERVER.md`, `KNOWLEDGE_MCP_SERVER.md`). 26 internal meta-files retained (TEST_SCENARIO_*, CONTENT_MAP.md, etc.).

### Migration Checklist (for AI_UPDATE.md Step 2)
- [ ] `docs/articles/al/` — directory exists with ≥38 `.md` files
- [ ] `docs/articles/csharp/` — directory exists with 20 `.md` files
- [ ] `docs/articles/maui/` — directory exists with 9 `.md` files
- [ ] `docs/articles/agents/` — directory exists with ≥10 `.md` files
- [ ] `docs/articles/INDEX.md` — total count is 147
- [ ] `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` — contains `## Server Operation Scripts` section with `config.json` block
- [ ] `.github/agents/developer-agent.md` — AL workflow line references ALCops + `ruleset.json` + `al_run_tests`
- [ ] `docs/knowledge/knowledge/` — contains only internal meta-files (no AL_*, CSHARP_*, MAUI_*, PYTHON_*, etc.)

---

## [2.15.0] - 2026-06-14

### refactor - KB-driven MCP tool discovery (minimize instruction bloat)

### Changed
- **`.claude/rules/mcp_tools.md`** — stripped from 77 lines to ~40 lines. Removed all three ToolSearch load command blocks, the detailed tool-selection flowchart, and the "Do NOT use" section. Replaced with a minimal Available MCPs table (name + purpose) and a single discovery rule: call `search_knowledge("mcp name")` to get the ToolSearch load line and routing guidance from the KB article.
- **`.github/copilot-instructions.md`** §3a/§3b/§3c — collapsed from ~145 lines of detailed MCP guidance to ~15 lines of short stubs. Each section now points to its KB article and shows the `search_knowledge` call to retrieve it.
- **`.github/agents/developer-agent.md`** — replaced 4-bullet detailed MCP section with a single discovery paragraph.
- **`.github/agents/reviewer-agent.md`** — same.
- **`docs/knowledge/knowledge/KNOWLEDGE_MCP_SERVER.md`** — added ToolSearch load line (5 tools) so the companion card is self-sufficient for schema loading.

### Added
- **`docs/articles/tools/KNOWLEDGE_MCP_SERVER.md`** — created the missing KB article (referenced from 6 files but absent). Contains: ToolSearch load line, tool selection table, query examples, fallback path, and `.mcp.json` registration. Enables the self-referential offline fallback: agents can read this article directly to get the Knowledge MCP's own ToolSearch line even when the server is down.

### Migration Checklist (for AI_UPDATE.md Step 2)
- [ ] `.claude/rules/mcp_tools.md` — does NOT contain ToolSearch load command blocks; contains Available MCPs table with 5 rows + discovery rule
- [ ] `.github/copilot-instructions.md` §3a — collapsed to stub (~8 lines), points to `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md`
- [ ] `.github/copilot-instructions.md` §3b — collapsed to stub (~5 lines), points to `docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md`
- [ ] `.github/copilot-instructions.md` §3c — collapsed to stub (~5 lines), points to `docs/articles/tools/AL_LSP_MCP_SERVER.md`
- [ ] `.github/agents/developer-agent.md` — MCP section is a single discovery paragraph (not per-tool bullets)
- [ ] `.github/agents/reviewer-agent.md` — same
- [ ] `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` — file exists with ToolSearch load line in `## Session startup` section

---

## [2.14.1] - 2026-06-14

### docs - Post-test doc fixes + missing AL LSP MCP rules entry

### Fixed
- **`.claude/rules/mcp_tools.md`** — added missing AL LSP MCP entry: ToolSearch load line, table row, and usage guide link. Without this entry, Claude Code sessions had no rules guidance for loading AL LSP schemas.
- **`TEMPLATE_CHANGELOG.md`** (v2.14.0 entry) — INDEX.md count corrected from 278→279 to 278→280; TM #70 (`TM_70_AGENT_TOOLS_LIST_MUST_MATCH_INSTRUCTIONS.md`) was added in v2.14.0 but not counted.
- **`docs/articles/tools/AL_LSP_MCP_SERVER.md`** — added two troubleshooting rows: (1) `al_lsp_completion` returns empty post-start due to background symbol indexing (~30–60 s); (2) `al_lsp_type_hierarchy` / `al_lsp_inlay_hints` always empty because AL LSP reports `typeHierarchyProvider: false` / `inlayHintProvider: false`.
- **`.github/copilot-instructions.md`** §3c — added capability notes for `al_lsp_completion` timing and disabled providers.
- **`.github/agents/developer-agent.md`** — added AL LSP MCP bullet to MCP section.

### Migration Checklist (for AI_UPDATE.md Step 2)
- [ ] `.claude/rules/mcp_tools.md` — has `al-lsp` row in Available MCPs table and ToolSearch load line for AL LSP MCP
- [ ] `docs/articles/INDEX.md` — total count is 280
- [ ] `docs/articles/tools/AL_LSP_MCP_SERVER.md` — troubleshooting table has rows for completion timing and disabled providers
- [ ] `.github/copilot-instructions.md` §3c — has capability notes block after the §3b/§3c comparison table
- [ ] `.github/agents/developer-agent.md` — MCP section has AL LSP MCP bullet

---

## [2.14.0] - 2026-06-14

### feat - AL LSP MCP Server (al launchlspserver MCP bridge) + agent tool fixes

### Added
- **`al-lsp-mcp-server/server.py`** — Python MCP bridge (STDIO transport, FastMCP) that spawns `al launchlspserver` as a child subprocess and translates MCP tool calls into LSP 3.17 JSON-RPC. Exposes 11 MCP tools: `al_lsp_definition`, `al_lsp_references`, `al_lsp_hover`, `al_lsp_completion`, `al_lsp_document_symbols`, `al_lsp_workspace_symbols`, `al_lsp_rename`, `al_lsp_type_hierarchy`, `al_lsp_inlay_hints`, `al_lsp_status`, `al_lsp_restart`.
- **`al-lsp-mcp-server/pyproject.toml`** — package metadata (`mcp[cli]>=1.6.0` dependency, `al-lsp-mcp` entry-point script, requires Python 3.10+).
- **`al-lsp-mcp-server/install.ps1`** — one-time installer: creates `.venv`, installs dependencies, verifies FastMCP import, checks `al` in PATH.
- **`al-lsp-mcp-server/start.ps1`** — informational script explaining the STDIO transport requires no manual start.
- **`docs/articles/tools/AL_LSP_MCP_SERVER.md`** — comprehensive KB article: architecture, comparison table vs `al-language-server` MCP, prerequisites, one-time setup, env vars, session startup, 11-tool reference with parameters, 5 common workflows, what the server is not for, troubleshooting table.
- **`docs/knowledge/knowledge/AL_LSP_MCP_SERVER.md`** — shorter KB companion article: tool comparison table, key invocations (copy-paste JSON), parameter notes, setup snippet, pitfalls table.

### Changed
- **`.gitignore`** — added `al-lsp-mcp-server/.venv/` exclusion.
- **`.claude/agents/spec-writer.md`** — added `Bash` to tools list: spec-writer agent instructions include git branch creation, commit, and push but the tool was missing; agents without Bash cannot run git.
- **`.claude/agents/localization.md`** — added `Bash` to tools list (same reason: git workflow requires Bash).
- **`.claude/agents/manual-writer.md`** — added `Bash` to tools list (same reason).
- **`docs/articles/INDEX.md`** — 278→280, Best Practices 153→154, new AL LSP MCP article + TM #70 added.
- **`docs/CONTENT_MAP.md`** — added AL LSP MCP Server entry after AL Language Server MCP.

### Migration Checklist (for AI_UPDATE.md Step 2)
- [ ] `al-lsp-mcp-server/` directory exists with `server.py`, `pyproject.toml`, `install.ps1`, `start.ps1`
- [ ] `.gitignore` contains `al-lsp-mcp-server/.venv/`
- [ ] `.claude/agents/spec-writer.md` — `tools:` list includes `Bash`
- [ ] `.claude/agents/localization.md` — `tools:` list includes `Bash`
- [ ] `.claude/agents/manual-writer.md` — `tools:` list includes `Bash`
- [ ] `docs/articles/tools/AL_LSP_MCP_SERVER.md` — new KB article present
- [ ] `docs/articles/INDEX.md` — total count is 280
- [ ] `docs/CONTENT_MAP.md` — AL LSP MCP Server entry present in Tools section
- [ ] `.claude/AI_INIT.md` — Step 4 contains AL LSP MCP detection block (checks for `al-lsp-mcp-server/` directory)
- [ ] `.github/copilot-instructions.md` — contains `### 3c. AL LSP MCP Server` section

---

## [2.13.0] - 2026-06-14

### docs - AL Language Server MCP — agent wiring, setup guide, init detection

### Fixed
- **`docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md`** — `al_inspectpage` correctly added to the 5-tool `parameters` wrapper list (prose said 4; code examples were already correct); `⚠️ Uses parameters wrapper` heading marker added; article header and Three Surfaces table updated to use `al` as the binary name (`altool` MS-docs alias annotated); companion TM reference corrected; `docs/articles/INDEX.md` and `docs/CONTENT_MAP.md` Last Updated dates corrected.
- **`docs/knowledge/knowledge/AL_LANGUAGE_SERVER_MCP.md`** — `parameters` wrapper prose updated to include `al_inspectpage`.

### Added
- **`docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md`** — new `## Setup & Registration` section: prerequisites (AL Language extension ≥ 17.0), exact `.mcp.json` entry (`"command": "al"`), `al` vs `altool` naming explained, verification steps, no-background-process note.
- **`.github/copilot-instructions.md`** — new §3b: AL Language Server MCP tool-selection table by task, which agents use which tools, mandatory `al_addproject` prerequisite, `parameters` wrapper callout (5 tools including `al_inspectpage`), CI/CD vs in-session split.

### Changed
- **`.claude/AI_INIT.md`** — AL MCP detection added to Step 2: auto-detects AL projects via `.al` files or `app.json` `dependencies` array; opt-in offer with exact `.mcp.json` entry; opt-out writes `CLAUDE.local.md` note; follows same pattern as Knowledge MCP.
- **`.github/agents/developer-agent.md`** — AL MCP bullet (`al_compile` / `al_getdiagnostics` / `al_symbolsearch` / `al_inspectpage`) + step 3 in recommended order.
- **`.github/agents/reviewer-agent.md`** — AL MCP bullet (`al_getdiagnostics` / `al_symbolsearch`) + step 3 in recommended order.
- **`.github/agents/localization-agent.md`** — AL MCP bullet (`al_searchtranslations` / `al_writetranslation`) + previously missing Knowledge MCP bullet added.
- **`.github/agents/spec-writer-agent.md`** — AL MCP bullet (`al_symbolsearch` / `al_getpackagedependencies`) + step 3 in recommended order.

### Migration Checklist (for AI_UPDATE.md Step 2)
- [ ] `.github/copilot-instructions.md` — contains `### 3b. AL Language Server MCP` section after §3a
- [ ] `.github/agents/developer-agent.md` — MCP section has AL Language Server MCP bullet
- [ ] `.github/agents/reviewer-agent.md` — MCP section has AL Language Server MCP bullet
- [ ] `.github/agents/localization-agent.md` — MCP section has both Knowledge MCP bullet AND AL Language Server MCP bullet
- [ ] `.github/agents/spec-writer-agent.md` — MCP section has AL Language Server MCP bullet
- [ ] `.claude/AI_INIT.md` — Step 2 contains AL MCP detection block (checks for `.al` files or `app.json` dependencies)

---

## [2.12.0] - 2026-06-14

### docs - AL Language Server MCP — 15-tool deep-dive reference + TM #57 rewrite

### Added
- **`docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md`** *(new directory `tools/`)* — comprehensive reference for all 15 AL Language Server MCP tools (9 official Microsoft + 6 extended), covering: mandatory `al_addproject` session init, the `parameters` wrapper pattern, per-tool parameter tables, real examples from live BE-terna Retail testing, 5 common workflows (quick check, pre-commit CodeCop gate, symbol discovery, CI/CD, build-and-deploy), and 3-MCP stack guidance.
- **`docs/knowledge/knowledge/AL_LANGUAGE_SERVER_MCP.md`** — shorter workflow-focused companion article indexed by Knowledge MCP; covers quick-reference tool table, 4 workflows with copy-paste JSON invocations, and a pitfalls table.

### Changed
- **`docs/teachable-moments/TM_57_AL_MCP_CANONICAL_COMPILE_INVOCATION_CONCISE.md`** — full rewrite: corrected prefix (`mcp__al__*` → `mcp__al-language-server__*`), fixed `al_compile` parameter shape (all arguments inside `options` object; `projectPath` and `ruleSetPath` do not exist), fixed `al_getdiagnostics` params (`severity`→`severities` array, `filterByErrorCodes`→`areas`), added mandatory `al_addproject` session-init step, added `parameters` wrapper pattern section.
- **`.claude/rules/mcp_tools.md`** — added `al-language-server` row to Available MCPs table (15 tools listed), added full ToolSearch load line for all 15 `mcp__al-language-server__*` tools, updated full-usage-guide reference to include `AL_LANGUAGE_SERVER_MCP.md`.
- **`docs/articles/INDEX.md`** — 276→277 articles, Best Practices 152→153, new article entry.
- **`docs/CONTENT_MAP.md`** — AL MCP entry added to Tools section.

---

## [2.11.0] - 2026-06-05

### feat - knowledge-mcp-server v1.9.0 — Centralized AI Stack (Ollama + KnowledgeMCP as Windows Services)

### Added
- **`deploy_ollama_service.ps1`** — one-shot Admin script: provisions `OllamaService` via NSSM with `AppEnvironmentExtra "OLLAMA_MODELS=C:\OllamaCentralModels"`, offers model migration from user profile, tray-first kill order, 30s readiness poll. Step 8 auto-registers KnowledgeMCP via `setup_wizard.py --service` when `.env` exists.
- **`remove_ollama_service.ps1`** — removes OllamaService (stop + NSSM remove), clears `DependOnService` on KnowledgeMCP, prompts before deleting model directory.
- **`services.ps1`** — unified `start`/`stop`/`restart`/`status` for both services. `start` polls Ollama API before starting KnowledgeMCP. `-ShowLog` tails `logs/service.log` live. `start`/`stop`/`restart` auto-elevate; `status` runs without elevation.
- **`setup_wizard.py --service`** — non-interactive (re)install of KnowledgeMCP Windows Service from existing `.env` + `config.json`.
- **`NO_MATCH_FOUND` stop-signal** — `search_knowledge()` and topic-card search return a structured stop instruction when no documents are found, replacing messages that encouraged LLM retry loops.
- **KB article** `OLLAMA_WINDOWS_SERVICE_CENTRALIZED_MODELS.md` — architecture overview, 3-step setup, 4 critical gotchas (AppEnvironmentExtra vs AppEnvironment, tray-first kill order, DependOnService semantics, GPU under SYSTEM on Windows 11 WDDM 2.x).

### Changed
- `setup_wizard.py` `_install_service()` — auto-detects OllamaService and sets `DependOnService` so KnowledgeMCP starts after Ollama at boot.
- `install.ps1`, `start.ps1` — reference `deploy_ollama_service.ps1` for production service deployment.
- `PATTERN_NSSM_WINDOWS_SERVICE_FOR_MCP_SERVERS.md` — added `AppEnvironmentExtra` injection section.
- Manual updated: `--service` flag, `remove_ollama_service.ps1` step, service-mode callout, Direct/Service startup mode split.

---

## [2.10.5] - 2026-06-05

### feat - knowledge-mcp-server v1.8.0 — Editor & Quality of Life

### Added
- **Smart Reformat** — per-article Ollama-powered structural linter: mdformat pre-clean → H1/H2 split → Ollama per section → stitch → mdformat final pass; preview modal before apply
- **Smart Reformat All** — batch reformat for all below-threshold articles with progress tracking
- **Save diff approval** — diff preview modal before saving article edits; accept/discard flow
- **Article history** — per-article edit history stored in `article_history` table; history modal with restore
- **Progress bars** — scan, reformat, and batch operation progress shown in UI
- **Batch result summaries** — summary panel after batch Smart Reformat All completes
- **Line numbers** — line number gutter in Full Editor textarea
- **Quality tab redesign** — score cards, score bars, group headers, context text column (`format_issues.context_text`)
- **Session auth for Settings** — SHA-256 password gate on Settings tab; in-memory 8-hour token; protected endpoints require `X-Settings-Token`
- **KB articles**: `LLM_SMART_REFORMAT_PIPELINE_PATTERN.md`, `FASTMCP_DASHBOARD_SESSION_AUTH_PATTERN.md`
- **Teachable moments**: TM #65 (FastMCP new-route check existing patterns)

### Fixed
- Ghost article appearing in list after inline edit
- Ollama toggle labels incorrect state
- Smart Reformat Apply always returned "content too short" — `closeFormatPreview()` cleared globals before fetch used them; fix: capture locals before close

---

## [2.10.4] - 2026-06-03

### patch - Rules: compaction STOP signal loss — paused tasks must be written to disk before /compact

### Added
- `.claude/rules/compaction_stop.md` — write paused tasks to SESSION_LOG.md before /compact; treat post-compaction next_steps as unconfirmed
- Reliability Guardrails item 17 in `.github/copilot-instructions.md` — same rule for Copilot agents
- Pre-compact paused-task step (step 4) in `.claude/skills/shutdown/SKILL.md`
- Paused-task check (step 2) + Paused Tasks field in baseline report in `.claude/skills/initialize/SKILL.md`
- `COMPACTION_STOP_SIGNAL_LOSS.md` added to `docs/articles/INDEX.md`

---

## [2.10.3] - 2026-06-03

### patch - Rules: no-apology — technical root-cause explanations only, no regret language

### Added
- `.claude/rules/no_apology.md` — Claude Code rule: when something fails deliver root-cause + fix, not "sorry" / "unfortunately" / regret language
- Reliability Guardrails item 16 in `.github/copilot-instructions.md` — same rule for all Copilot agents

---

## [2.10.2] - 2026-06-03

### patch - Rules: tool retry limit — max 2 attempts per tool+query, no silent loops

### Added
- `.claude/rules/tool_retry.md` — Claude Code rule: max 2 attempts per tool+query combination; on second failure switch tools, mark "not found", or surface the gap
- Reliability Guardrails item 15 in `.github/copilot-instructions.md` — same rule for Copilot agents with reference to `docs/articles/TOOL_RETRY_LOOP_EXIT_PATTERN.md`

---

## [2.10.1] - 2026-06-02

### patch - Knowledge base: 4 TMs + 2 pattern articles from v1.4.0 session (244 → 250 total)

### Added
- `docs/articles/TM_32_MERGE_WITHOUT_PERMISSION.md` — Never merge a PR without explicit user approval; prior "if it passes, merge" permission does not carry over to follow-up PRs
- `docs/articles/TM_33_POWERSHELL_PID_AUTOMATIC_VARIABLE.md` — `$PID` is a read-only PowerShell automatic variable; use `$procId` or similar in loops
- `docs/articles/TM_34_JSON_STRINGIFY_IN_ONCLICK_ATTRIBUTE.md` — `JSON.stringify(str)` produces double-quoted output that breaks double-quoted HTML `onclick` attributes; use `'${t}'` single-quote interpolation for known-safe identifiers
- `docs/articles/TM_35_SERVER_RESTART_OLD_PROCESS_TRAP.md` — Port-detection guard in `start.ps1` blocks restart; code fixes never take effect without explicit `-Restart`; always document a restart path
- `docs/articles/TOKEN_VALIDATION_REQUIRES_AUTHENTICATED_ENDPOINT.md` — Token validation logic must probe an endpoint that enforces `_check_session_token`; calling an unauthenticated endpoint (like `/scan-paths`) always returns 200 regardless of token validity
- `docs/articles/SET_NOT_READY_BEFORE_DESTRUCTIVE_OPERATION.md` — Guard flags must be flipped to "not ready" before the destructive operation begins, not after; setting them after creates a concurrency window where callers see a broken state

---

## [2.10.0] - 2026-05-31

### feat - .NET MAUI Knowledge Base Foundation — 10 new articles, new `docs/articles/maui/` section (222 → 232 total)

### Added
- `docs/articles/maui/MAUI_APP_ARCHITECTURE_GUIDE.md` — single-project multi-targeting, `MauiProgram.cs` builder pattern, DI setup, app lifecycle hooks, `Platforms/` folder structure
- `docs/articles/maui/MAUI_XAML_DATA_BINDING_GUIDE.md` — XAML syntax, binding modes, `x:DataType` compiled bindings (not `{x:Bind}`), `BindingContext`, `IValueConverter`, `INotifyPropertyChanged`, `MultiBinding`
- `docs/articles/maui/MAUI_MVVM_COMMUNITY_TOOLKIT_GUIDE.md` — `CommunityToolkit.Mvvm` source generators: `ObservableObject`, `[ObservableProperty]`, `[RelayCommand]`, `AsyncRelayCommand`, DI-injected ViewModels
- `docs/articles/maui/MAUI_SHELL_NAVIGATION_GUIDE.md` — `Shell.Current.GoToAsync()`, route registration, absolute/relative routes, `[QueryProperty]`, TabBar, Flyout, modal pages
- `docs/articles/maui/MAUI_CONTROLS_LAYOUTS_GUIDE.md` — `CollectionView`, `CarouselView`, `Grid`, `VerticalStackLayout`, `HorizontalStackLayout`, `FlexLayout`, `Border`, core input controls
- `docs/articles/maui/MAUI_STYLES_RESOURCES_GUIDE.md` — `ResourceDictionary`, implicit/explicit styles, `AppThemeBinding`, merged dictionaries, `BasedOn`, `ControlTemplate`
- `docs/articles/maui/MAUI_PLATFORM_INTEGRATION_GUIDE.md` — partial classes, `#if` platform guards, `Platforms/` convention, .NET MAUI Essentials, Permissions, `MainThread`
- `docs/articles/maui/MAUI_DATA_STORAGE_GUIDE.md` — `sqlite-net-pcl`/`SQLiteAsyncConnection`, `Preferences`, `SecureStorage`, `FileSystem`, `IPreferences` abstraction
- `docs/articles/maui/MAUI_PERFORMANCE_GUIDE.md` — compiled bindings perf, `CollectionView` recycling, startup/NativeAOT/trimming, `OnAppearing` anti-patterns, Hot Reload workflow
- `docs/articles/maui/MAUI_XAMARIN_MIGRATION_GUIDE.md` — namespace changes, `MauiProgram.cs` migration, Shell navigation, `Device.*` → `MainThread.*`, Upgrade Assistant tool

---

## [2.9.0] - 2026-05-31

### feat - C# Knowledge Base Tier-2 expansion — 10 new articles + 5 updates (212 → 222 total)

### Added
- `docs/articles/csharp/CSHARP_NULLABLE_REFERENCE_TYPES_GUIDE.md` — nullable context, variable annotations, null-state flow analysis, null-forgiving `!`, nullable analysis attributes (`[NotNullWhen]`, `[MaybeNull]`, `[MemberNotNull]`, etc.), migration strategies, pitfalls
- `docs/articles/csharp/CSHARP_EXTENSION_METHODS_GUIDE.md` — classic `this`-parameter extensions, binding priority, ref extensions on structs, fluent API patterns, C# 14 `extension` blocks with extension properties and operators
- `docs/articles/csharp/CSHARP_SPAN_MEMORY_GUIDE.md` — `Span<T>`/`ReadOnlySpan<T>`/`Memory<T>`/`ReadOnlyMemory<T>`, ref struct restrictions, ref fields (C# 11), `MemoryMarshal`, `stackalloc`, C# 13 `allows ref struct`, ref struct interface implementation
- `docs/articles/csharp/CSHARP_ATTRIBUTES_REFLECTION_GUIDE.md` — attribute syntax/targets, custom attributes, `AttributeUsage`, `Type`/`Assembly`/`MethodInfo` reflection APIs, caller info, `[Experimental]` (C# 12), `[OverloadResolutionPriority]` (C# 13)
- `docs/articles/csharp/CSHARP_ASYNC_STREAMS_GUIDE.md` — `IAsyncEnumerable<T>`, `await foreach`, `[EnumeratorCancellation]`, `WithCancellation()`, `IAsyncDisposable`, comparison with sync iterators, C# 13 ref locals in iterators
- `docs/articles/csharp/CSHARP_OPERATOR_OVERLOADING_GUIDE.md` — `operator` keyword, pairing rules, `implicit`/`explicit` conversions, `true`/`false` overloads, C# 11 generic math interfaces, C# 14 compound assignment operators
- `docs/articles/csharp/CSHARP_SOURCE_GENERATORS_GUIDE.md` — `IIncrementalGenerator`, syntax/semantic model, `RegisterSourceOutput`, BCL patterns (`[GeneratedRegex]`, `[LoggerMessage]`, `[LibraryImport]`), Roslyn analyzer basics, interceptors (C# 12 experimental)
- `docs/articles/csharp/CSHARP_UNSAFE_CODE_GUIDE.md` — `unsafe` context, pointer types/arithmetic, `fixed` statement, GC pinning, fixed-size buffers, `stackalloc`, function pointers `delegate*<T>` (C# 9), calling conventions
- `docs/articles/csharp/CSHARP_INTEROP_GUIDE.md` — P/Invoke `[DllImport]`, `[LibraryImport]` (.NET 7+), marshaling, COM interop (RCW, `[ComImport]`), native AOT constraints
- `docs/articles/csharp/CSHARP_EXPRESSION_TREES_GUIDE.md` — `Expression<TDelegate>`, tree node types, `ExpressionVisitor`, building/compiling trees, EF Core `IQueryable<T>` translation, dynamic query building, limitations

### Updated
- `docs/articles/csharp/CSHARP_MODERN_FEATURES_GUIDE.md` — added C# 12 (`ref readonly` params, inline arrays, alias any type), C# 13 (`params` collections, `System.Threading.Lock`, `field` keyword preview, `\e` escape), C# 14 (`field` keyword final, null-conditional assignment, `nameof` unbound generics)
- `docs/articles/csharp/CSHARP_OOP_GUIDE.md` — added C# 13/14 partial properties, partial constructors, partial events; `field` keyword in property accessors
- `docs/articles/csharp/CSHARP_GENERICS_COLLECTIONS_GUIDE.md` — added C# 13 `params` Span/IEnumerable, `allows ref struct` anti-constraint, C# 11 generic math/static abstract interface members
- `docs/articles/csharp/CSHARP_DELEGATES_EVENTS_LAMBDAS.md` — added C# 12 optional lambda parameters; corrected method group natural type attribution (C# 10, improved in C# 13)
- `docs/articles/csharp/CSHARP_STRING_HANDLING_GUIDE.md` — added C# 13 `\e` ESCAPE escape sequence

---

## [2.8.0] - 2026-05-31

### feat - Python 3.12–3.16 KB expansion — 6 new articles + 4 updates (206 → 212 total)

### Added
- `docs/articles/PYTHON_MODERN_TYPING_GUIDE.md` — PEP 695 type params (`class Stack[T]:`), PEP 649/749 deferred annotations, `annotationlib`, TypeVar defaults (PEP 696), `ReadOnly` (PEP 705), `TypeIs` (PEP 742), plus draft PEPs 747/728/800 with provisional caveats
- `docs/articles/PYTHON_TSTRINGS_GUIDE.md` — PEP 750 t-strings (`t'...'`), `string.templatelib.Template`, `Interpolation` objects, SQL injection prevention, HTML auto-escaping, structured logging patterns
- `docs/articles/PYTHON_FREE_THREADING_GUIDE.md` — GIL-optional builds (`python3.13t`, PEP 703), experimental JIT (PEP 744), `concurrent.interpreters` (PEP 734), `InterpreterPoolExecutor`, concurrency model decision guide
- `docs/articles/PYTHON_NEW_SYNTAX_GUIDE.md` — PEP 701 f-string formalization (3.12), PEP 758 bracketless `except` (3.14), PEP 765 `finally` SyntaxWarning (3.14), draft PEPs 798/810 with provisional caveats
- `docs/articles/PYTHON_NEW_STDLIB_MODULES.md` — `annotationlib` (3.14), `compression.zstd` (3.14), `profiling`/Tachyon sampler (proposed 3.15), `queue.Queue.shutdown()` (3.13), `dbm.sqlite3` default (3.13), dead batteries removed in 3.13
- `docs/articles/PYTHON_PATHLIB_MODERN_API.md` — `Path.copy/move/copy_into/move_into` (3.14), `Path.info` (3.14), `PurePath.full_match()` (3.12), `Path.from_uri()` (3.13), `recurse_symlinks` (3.14), `UnsupportedOperation` (3.14)

### Changed
- `docs/articles/PYTHON_DATA_STRUCTURES_GUIDE.md` — added `frozendict` (draft caveat), `copy.replace()` + `__replace__()` protocol (3.13), comprehension unpacking (draft caveat); removed `sentinel` (PEP 661 was withdrawn — API does not exist)
- `docs/articles/PYTHON_EXCEPTIONS_GUIDE.md` — added PEP 758 bracketless `except` (3.14), PEP 765 `finally` SyntaxWarning (3.14), `PythonFinalizationError` (3.13), improved error messages with suggestions (3.13–3.15)
- `docs/articles/PYTHON_PERFORMANCE_PROFILING.md` — added `profiling.sampling` Tachyon sampler (proposed 3.15); clarified that `profile` (pure-Python only) is deprecated in 3.15 — `cProfile` is NOT deprecated
- `docs/articles/PYTHON_ENVIRONMENTS_AND_PACKAGING.md` — added `venv` auto `.gitignore` (3.13), lazy imports draft caveat (PEP 810), `.start` files draft caveat (PEP 829)
- `docs/articles/INDEX.md` — Best Practices 112 → 118, Total 206 → 212
- `docs/CONTENT_MAP.md` — 6 new rows in Python Language Reference section, count 206 → 212

---

## [2.7.9] - 2026-05-31

### fix - Remove instruction bloat (Tier 1 + Tier 2) — PR #227 + PR #228

### Changed
- `.claude/rules/mcp_tools.md` — moved schema-load precondition to section 1 (was buried after Available MCPs table); hardened sequentialthinking gate: "Do not launch agents, divide work across tools, or call any non-read tool until sequentialthinking has completed at least one chain — no exception for 'the approach seemed obvious.'"; added explicit prohibition on using Explore agents/Grep for KB content discovery; added KB inventory tool-selection item; condensed Explore-agents paragraph to one line
- `.claude/rules/agent_handoff.md` — merged "Resist Autopilot Triggers" section into Rule paragraph; removed "Full Pattern" 7-step list (both restated the Rule)
- `.claude/rules/documentation.md` — removed "Specification Files" section (fully duplicated in `specification.md`); added archive path to INDEX.md Synchronization step
- `CLAUDE.md` — removed "Code Standards" and "Documentation Rules" sections (duplicated `.claude/rules/`); added pointer to `.claude/rules/` as authoritative source; moved "Session Management Tips" to last section
- `.github/copilot-instructions.md` — removed hallucinated model names (GPT-5.2/5.5/Codex, Claude Opus 4.7); fixed Quick Navigation anchors for collapsed sections; synced sequentialthinking gate to match `mcp_tools.md` wording; collapsed 40-line "Project Knowledge Base" section to 2-line pointer; consolidated 4 single-redirect sections into one "Reference Guides" table; removed "When to Delegate to Agents" prose (duplicated Quick Reference box); condensed chunked-spec section from ~40 lines to 4; fixed §3 KB lookup to MCP-first; removed "Key Reminders" block (duplicated Pre-Work Checklist)

**Net**: PR #227 −138/+39 lines · PR #228 −87/+8 lines · Combined −225/+47 lines

---

## [2.7.8] - 2026-05-31

### refactor - Move TEMPLATE_CHANGELOG.md to repository root

### Changed
- `TEMPLATE_CHANGELOG.md` — moved from `.github/TEMPLATE_CHANGELOG.md` to repo root; the changelog covers the full template, not just GitHub-side config
- `.github/AI_INIT.md`, `.github/AI_UPDATE.md` — updated path references from `.github/TEMPLATE_CHANGELOG.md` to `TEMPLATE_CHANGELOG.md`
- `.github/copilot-instructions.md` — updated checklist and description text to reflect root path
- `.github/prompts/session-shutdown.prompt.md` — updated checklist item
- `.github/scripts/check-instructions-date.py` — fixed `CHANGELOG_PATH` (was resolving to `.github/`, now resolves to repo root)
- `.github/workflows/validate-instructions-date.yml` — updated `paths:` trigger and grep pattern to match new file location
- `.github/.distribution-build/exclusions.txt` — updated exclusion to `TEMPLATE_CHANGELOG.md` (root)
- `.claude/AI_INIT.md`, `.claude/AI_UPDATE.md` — updated all path references
- `README.md` — updated versioning note and full changelog link
- `docs/articles/TEMPLATE_AI_INIT_UPDATE_V1_2_0_PATCH.md` — updated instruction to point to root path

### Fixed
- Step 5k of `.github/AI_INIT.md` (`rm -f TEMPLATE_CHANGELOG.md`) now correctly deletes the file during project initialization; previously was a no-op since the file was in `.github/`

### Migration Checklist (v2.7.8)
- `TEMPLATE_CHANGELOG.md` — file moved from `.github/` to repo root; update any project-specific references

---

## [2.7.7] - 2026-05-31

### feat - Stronger proactive MCP trigger language for Claude Code and Copilot

### Changed
- `.claude/rules/mcp_tools.md` — replaced activity-based trigger lists with pre-flight check mantra: "Search before you think. Think before you plan." Removed "non-trivial" escape hatch; added verifiable assertion pattern; sequentialthinking now default-on alongside search_knowledge
- `.github/copilot-instructions.md` §3a — same reframing; sequential-thinking proactive trigger added
- All 8 agent files — sequential-thinking trigger changed from passive "use for non-trivial..." to proactive "plan before proposing steps"; workflow/manual-writer/localization agents updated (stale Serena/Code Index references removed)
- `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` — "When to Use It" trigger table rewritten with pre-flight check framing
- `docs/articles/tools/SEQUENTIAL_THINKING_MCP_SERVER.md` — proactive trigger rule added to "When to Use It" section
- `knowledge-mcp-server/install.ps1` — Unicode box-drawing chars replaced with ASCII (fixes PowerShell Windows-1252 parse error); nssm prerequisite check + winget install offer added; wizard launched at end of install
- `knowledge-mcp-server/uninstall.ps1` — new script: stops server, calls wizard --unregister (NSSM service removal), prompts for .venv and knowledge.db cleanup
- `knowledge-mcp-server/setup_wizard.py` — Windows Task Scheduler replaced with NSSM Windows Service; enable_watch/fts_only flags forwarded as AppParameters; nssm start result checked
- `docs/manuals/KNOWLEDGE_MCP_SERVER_MANUAL.md` — added Section 3a (setup wizard), Section 3b (uninstaller), expanded Section 5 to cover VS Code and Copilot CLI client configs

---

## [2.7.6] - 2026-05-30

### feat - Knowledge MCP: Embedding model TTL unloading to reduce memory usage

### Added
- `unload_model()` in `embedder.py` — thread-safe release of the fastembed ONNX model from RAM
- `_schedule_model_unload()` / `_do_unload_model()` idle TTL timer in `server.py` — auto-unloads model after N seconds of search inactivity (default 600s)
- `--model-ttl SECONDS` CLI argument and `KNOWLEDGE_MODEL_TTL` env var to configure or disable the idle unload
- `-ShowLog` switch in `start.ps1` — runs server in foreground with visible console output for testing/debugging

### Changed
- Embedding model now unloads immediately after `build_index()` completes at startup and after each watchdog-triggered re-index (previously stayed in RAM for the process lifetime)
- Watchdog re-index errors are now logged to console instead of silently swallowed
- Malformed `KNOWLEDGE_MODEL_TTL` env var prints a warning and falls back to default instead of crashing startup
- `threading.Lock` added around `_get_model()` to prevent double-load races on concurrent reload

### Fixed
- Computer freeze caused by embedding model (~150-200 MB) + indexing spike holding RAM indefinitely

---

## [2.7.5] - 2026-05-29

### 🐛 Fix — Knowledge MCP: Windows path false-positive in `_classify_doc_type`

### Fixed
- `_classify_doc_type` in `indexer.py` checked `"development"` in the full absolute `path.parts` — on Windows with the repo at `C:\Development\...`, every `docs/articles/` file contained `"development"` in its path and was misclassified as `guide` instead of `knowledge` or `pattern`. `get_pattern` queries `doc_type IN ('pattern', 'knowledge')` so no articles were ever returned from that tool.
- Removed the 2-line `parts` check entirely — it was dead code for `docs/articles/` files since guide files from `.github/domains`, `.github/languages`, and `.github/docs/development` already arrive with `forced_type="guide"` from `_iter_included_paths`.

---

## [2.7.4] - 2026-05-29

### ♻️ Refactor — Move all knowledge/docs content from .github/ to top-level docs/

### Changed
- Moved all documentation content out of the GitHub-reserved `.github/` folder into a visible top-level `docs/` directory
- `.github/docs/new-knowledge/` → `docs/articles/`
- `.github/domains/` → `docs/domains/`
- `.github/languages/` → `docs/languages/`
- `.github/manuals/` → `docs/manuals/`
- `.github/docs/pending-updates/` → `docs/specs/pending/`
- `.github/docs/archive/` → `docs/specs/archive/`
- `.github/docs/development/` → `docs/development/`
- `.github/docs/reference/` → `docs/reference/`
- `.github/docs/test-scenarios/` → `docs/test-scenarios/`
- `.github/docs/cleanup-reports/` → `docs/cleanup-reports/`
- `.github/docs/manual-templates/` → `docs/manual-templates/`
- `.github/docs/KNOWLEDGE_CONTENT_MAP.md` → `docs/CONTENT_MAP.md`
- 8 top-level `.github/docs/*.md` files → `docs/`

### Migration Checklist
- [x] 298 files moved via `git mv` (history preserved)
- [x] 113 reference files updated (path substitution + targeted edits)
- [x] `knowledge-mcp-server/indexer.py` updated for new article/guide paths
- [x] `.github/scripts/validate-knowledge-references.py` updated for new INDEX/MAP paths
- [x] `docs/CONTENT_MAP.md` relative links corrected for new location
- [x] Knowledge reference validator: 158 total, 0 missing ✅
- [x] Template config validator: 3 pre-existing warnings, no new errors ✅

---

## [2.7.2] - 2026-05-29

### 🔧 Fix — Knowledge MCP Server: Code Review Hardening (7 findings)

### Fixed
- **File descriptor leak in `_conn()`** — rewritten as a `@contextmanager` that commits on success, rolls back on exception, and always closes the connection. Previously connections were never explicitly closed.
- **SQL injection via unescaped LIKE wildcards** — `get_pattern` LIKE fallback now escapes `%`, `_`, and `\` in the topic string and appends `ESCAPE '\\'` to the query clause.
- **Semantic fallback precision** — `k` raised from 5 → 20 and a distance threshold of 1.5 added; results exceeding the threshold are discarded. Variable renamed `seen_docs` → `sem_seen` for clarity.
- **TypeError in `_check_model_identity`** — added `stored_dim is None` guard to prevent crash when the meta row exists but `embedding_dim` has never been written.
- **Duplicate tail chunk in `_split_oversized`** — added `break` after the fence-extension loop reaches end-of-text, preventing the final chunk from being appended twice.
- **Stale index when `INDEX.md` is renamed/moved** — `build_index` now stores a SHA-256 of `INDEX.md` in the meta table and forces a full re-index when the hash changes.

---

## [2.7.1] - 2026-05-29

### 🐛 Fix — `get_pattern` Semantic Fallback + Manual Corrections

### Fixed
- **`get_pattern` returns nothing for exploratory phrases** — added semantic search as a third fallback (FTS5 → LIKE → semantic). Queries like `"commit behavior"` that miss FTS5 and LIKE now resolve via vector similarity instead of returning an error.
- **Misleading docstring example** — `"commit behavior"` was listed in the `get_pattern` docstring as a working example but always returned no results (that document is `doc_type = guide`, excluded by the pattern/knowledge filter). Updated to `"error collection"`, `"tempblob"`, `"try function"` — all verified working.
- **Stale manual count** — `KNOWLEDGE_MCP_SERVER_MANUAL.md` listed `21+` indexed files; corrected to `94`.
- **Manual Tool 3 example** — replaced `get_pattern("commit behavior")` with `get_pattern("error collection")`; updated Tips to describe the three-tier search strategy.

---

## [2.7.0] - 2026-05-29

### 🔍 Feature — Knowledge MCP Server: Chunking, RRF, sqlite-vec, Watchdog

### Added
- **Heading-aware chunking** — each `.md` file is now split into H1-H3 sections before indexing. 165 documents → **2,644 independently searchable chunks**. Previously the entire document body was a single embedding using only its first 1,000 chars, making everything past the introduction invisible to semantic search.
- **Code-fence-safe chunk splitting** — fenced code blocks (` ``` ` and `~~~`) are never split across chunk boundaries, even when a section exceeds the 2,000-char window target.
- **Incremental indexing via SHA256** — on startup, only files whose content hash changed are re-indexed. Subsequent startups take ~0.2 s (vs ~294 s full rebuild). First run after upgrade triggers a one-time full rebuild.
- **Reciprocal Rank Fusion (RRF)** — replaces the old "FTS5 results first, semantic appended below" merge. Both search legs are interleaved by rank: `score += 1 / (60 + rank)`. A semantically relevant chunk that FTS5 missed now surfaces at the top, not at position 11+.
- **sqlite-vec k-NN index** (`chunks_vec` virtual table) — replaces the Python `numpy` cosine loop over BLOB columns. Vector search is now SQL-native and scales to 10K+ chunks without code changes.
- **Watchdog live re-index** — a `watchdog` observer watches the full `.github/` tree. Any `.md` file edit triggers a debounced (2 s) incremental `build_index` call; no server restart required.
- **WAL mode** (`PRAGMA journal_mode=WAL` + `busy_timeout=5000`) — readers no longer block during watchdog writes.
- **Embedding model identity guard** — `meta` table stores the active model name and output dimension. On startup, if the configured model changed, `chunks_vec` is wiped and all chunks are re-embedded automatically (no stale/garbage similarity scores).
- **`Section` column in `search_knowledge` output** — results now show the exact document section (`heading_path`) where each match was found, e.g. `> ✅ Solution Patterns > Pattern 3: CommitBehavior Attribute (BC 24+)`.

### Changed
- **`knowledge-mcp-server/indexer.py`** — full rewrite: `_chunk_document`, `_sha256`, `_is_in_fence`, incremental `build_index`, `_delete_doc`, `_insert_doc_and_chunks`, `_load_sqlite_vec`, `_ensure_schema`, `_check_model_identity`
- **`knowledge-mcp-server/server.py`** — `_fts_search`, `_semantic_search` (sqlite-vec), `_rrf_fuse` helpers; rewritten `search_knowledge`; watchdog + debounce in `main()`; WAL pragmas in `_conn()`; FTS fallback in `get_pattern`/`get_instruction` updated to `chunks_fts`
- **`knowledge-mcp-server/embedder.py`** — removed `doc_text()` (chunks are now the embedding unit); exported `MODEL_NAME` and `MODEL_DIM` for identity guard
- **`knowledge-mcp-server/pyproject.toml`** — added `sqlite-vec>=0.1` and `watchdog>=4.0`

### Architecture Note
The spec `FEATURE_MARKDOWN_MCP_SERVER_SPEC.md` (pending-updates) was used as the architectural blueprint. The separate generic `md-mcp/` project it described was intentionally not built — the improvements were applied directly to the domain-specific server to preserve its 5 specialized tools.

---

## [2.6.3] - 2026-05-29

### 📚 Content — AL Language Knowledge Base Expansion

### Added
- **18 new AL knowledge articles** in `docs/articles/al/` (knowledge base grows from 139 → 157 articles, AL coverage from 40 → 58 articles)
- **Batch 1 — Language Architecture**: Interface + Enum Polymorphism Pattern (canonical modern AL pattern), Object Types Reference, Modern Data Types Guide (TextBuilder, Dictionary, List, NumberSequence), `with` Statement Deprecation and Migration
- **Batch 2 — Performance**: Async Execution Patterns (Page Background Task vs Session.StartSession vs TaskScheduler vs Job Queue), Event Subscription Performance Impact (ModifyAll/DeleteAll row-by-row), Page Performance Patterns, Read Scale-Out with DataAccessIntent, Table Extension SQL Join Impact (pre/post BC23)
- **Batch 3 — Observability & Robustness**: Telemetry Session.LogMessage Guide (DataClassification silent failure, AppInsights setup), Actionable Errors Fix-it and Show-it (BC 2023 wave 2+), Error Message Voice Guidelines, Robust Coding Principles (6 Microsoft defensive coding principles), Database Locking Patterns (LockTable timing, NumberSequence, ReadIsolation)
- **Batch 4 — Integration & API**: API Page Best Practices, Event System Guide (all 7 event types), Query Object Guide (SqlJoinType, NCCI, query vs SetLoadFields), ALGuidelines Design Patterns Reference (9 canonical patterns)
- **`knowledge-mcp-server/README.md`** — developer-facing quick-reference covering architecture, tools, search strategy, setup, MCP config, and indexing rules

### Changed
- **`docs/articles/INDEX.md`** — 18 new rows; statistics updated: Patterns 55→60, Best Practices 63→72, Workarounds 5→6, Other 8→11, Total 139→157
- **`docs/CONTENT_MAP.md`** — four new subsections under BC AL Language: Architecture & Modern Patterns, Performance, Observability/Telemetry/Robustness, Integration & API

### Research Sources
- Microsoft Learn: `learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/`
- ALGuidelines.dev: design patterns and best practices community guide

---

## [2.6.2] - 2026-05-29

### 📖 Docs — Knowledge MCP Agent Guardrails

### Changed
- **`.github/copilot-instructions.md`** — added section 3a with explicit agent guidance for the Knowledge MCP Server: tool selection table (`search_knowledge` vs `get_pattern` vs `get_teachable_moment` vs `get_instruction`), query formulation tips, semantic score thresholds (≥0.55 relevant / <0.45 noise), hard boundary between MCP knowledge lookups and codebase search (Grep/Read), and fallback instructions when server is not running. Agents previously had no awareness these tools existed.

---

## [2.6.1] - 2026-05-29

### 🔧 Fix — Knowledge MCP Server Search Robustness + Semantic Search

### Added
- **`knowledge-mcp-server/embedder.py`** — lazy-loading embedding helper using `fastembed` (BAAI/bge-small-en-v1.5, ONNX-backed, no PyTorch); model downloaded once on first run (~33 MB)
- **Semantic search** — embeddings stored as float32 BLOBs in SQLite at index time; cosine similarity at query time (threshold 0.25); `search_knowledge` now returns hybrid FTS5 + semantic results
- **Keyword LIKE fallback** — when FTS5 and semantic both return nothing, splits query into terms and LIKE-searches title, tags, and document content; handles exploratory natural-language queries

### Fixed
- **FTS5 dot-syntax errors** — queries like `Email.Enqueue` no longer crash with `OperationalError`; dots and other FTS5 column-specifier chars are sanitized to spaces before MATCH
- **Unbalanced quote handling** — stray `"` in a query no longer causes FTS5 parse errors; balanced quotes (explicit FTS5 phrases) pass through unchanged
- **LIKE wildcard injection** — `%` and `_` in user query terms are now escaped with `ESCAPE '\'` to prevent unintended wildcard matches
- **Embedding dimension guard** — stale vectors from a different model version are skipped rather than producing garbage cosine scores
- **Silent embedding failures** — errors during batch embedding are now logged with a diagnostic message instead of failing silently

### Changed
- **`knowledge-mcp-server/pyproject.toml`** — added `fastembed>=0.3.6` and `numpy>=1.24` dependencies
- **`knowledge-mcp-server/indexer.py`** — adds `embedding BLOB` column; batch-embeds all docs after index build; `numpy` imported lazily
- **`knowledge-mcp-server/server.py`** — `numpy` imported lazily; `search_knowledge` result header shows `(N keyword + M semantic)` breakdown
- **`docs/manuals/KNOWLEDGE_MCP_SERVER_MANUAL.md`** — updated Tool 1 description to cover hybrid search; added first-run model download note

---

## [2.6.0] - 2026-05-28

### 🔌 Feature — Knowledge MCP Server

### Added
- **`knowledge-mcp-server/server.py`** — FastMCP server (`stateless_http=True`, port 9130) exposing 5 tools: `search_knowledge`, `get_teachable_moment`, `get_pattern`, `get_instruction`, `list_instructions`
- **`knowledge-mcp-server/indexer.py`** — doc crawler that parses `INDEX.md` for structured metadata (title/tags/category/date), walks all knowledge articles, domain guides, language guides, and instruction files, and builds a SQLite FTS5 index on startup (150 documents)
- **`knowledge-mcp-server/install.ps1`** — first-time installer: checks Python 3.10+, creates `.venv`, installs deps, verifies imports, copies `.env.example`, prints `.mcp.json` snippet
- **`knowledge-mcp-server/start.ps1`** / **`start.sh`** — cross-platform startup scripts; always re-run `pip install -e .` so dependency upgrades are picked up
- **`knowledge-mcp-server/.env.example`** — `KNOWLEDGE_HOST`, `KNOWLEDGE_PORT`, `KNOWLEDGE_REPO_ROOT` config template
- **`knowledge-mcp-server/pyproject.toml`** — `mcp[cli]>=1.6.0`, Python ≥3.10, setuptools flat layout, `knowledge-mcp` entry point
- **`knowledge-mcp-server/.gitignore`** — excludes `knowledge.db`, `.venv/`, `*.egg-info/`, `.env`
- **`docs/manuals/KNOWLEDGE_MCP_SERVER_MANUAL.md`** — beginner-friendly setup and usage manual covering prerequisites, installation, all 5 tools with examples, configuration, and troubleshooting

### Changed
- **`README.md`** — version bumped to 2.6.0; added MCP server to highlights, template structure, quick reference guides, and what's included sections
- **`.github/TEMPLATE_FEATURES.md`** — version bumped to 2.6.0; added Knowledge MCP Server feature section
- **`.github/copilot-instructions.md`** — Template Version bumped to 2.6.0
- **`docs/manuals/INDEX.md`** — added Knowledge MCP Server manual entry

### Client usage (for BC AL project `.mcp.json`)
```json
{
  "mcpServers": {
    "knowledge": {
      "type": "http",
      "url": "http://127.0.0.1:9130/mcp"
    }
  }
}
```

---

## [2.5.7] - 2026-05-28

### 📚 Knowledge — Scan and Integrate 15 New Knowledge Articles

### Added
- **`docs/articles/INDEX.md`** — 15 new knowledge articles integrated:
  - `CHECKPOINT_PUSH_PATTERN.md` (Pattern) — checkpoint/push cadence for sessions
  - `CLAUDE_CODE_STATUSLINE_WINDOWS_PATTERN.md` (Pattern) — Claude Code status line on Windows
  - `al/AL_DOCUMENT_TABLE_PK_PATTERN.md` (Pattern, AL-exempt) — document table primary key rules
  - `CODE_INDEX_MCP_SERVER.md` (Best Practice) — session initialization protocol for Code Index MCP
  - `MCP_SERVERS_REGISTRY.md` (Best Practice) — approved MCP server list
  - `SERENA_MULTI_INSTANCE_MAP.md` (Best Practice) — authoritative port/project mapping for Serena
  - `STOP_AND_WAIT_USER_COMMAND_PATTERN.md` (Best Practice) — stop-and-wait hand-off rule
  - `TEMPLATE_AI_INIT_UPDATE_V1_2_0_PATCH.md` (Best Practice) — Windows StatusLine guard propagation
  - `MCP_WORKFLOW_OPERATIONAL_GUARDRAILS.md` (Best Practice, superseded) — root version
  - `PLAYWRIGHT_MCP_SERVER.md` (Best Practice, superseded) — root version
  - `SEQUENTIAL_THINKING_MCP_SERVER.md` (Best Practice, superseded) — root version
  - `TM_01_AGENT_FALSE_SUCCESS_CONCISE.md` (Other) — teachable moment: false success reports
  - `TM_18_DELEGATION_HESITATION_CONCISE.md` (Other) — teachable moment: delegation hesitation
  - `TM_19_CHECK_INSTRUCTIONS_FIRST_CONCISE.md` (Other) — teachable moment: check instructions first
  - `TM_25_READ_EXECUTE_NOT_OBSERVE_CONCISE.md` (Other) — teachable moment: read = execute
- **`docs/CONTENT_MAP.md`** — New `💡 Teachable Moments` section with 4 TM entries; added 7 new entries across existing sections (Non-Negotiable Rules, Development Workflow, Copilot CLI & AI Tooling)

### Changed
- **`docs/articles/INDEX.md`** — Updated statistics: Patterns 52→55, Best Practices 51→63, Other 4→8, Total 120→139; updated `Last Updated` to 2026-05-28
- **`docs/CONTENT_MAP.md`** — Updated `Last Updated` to 2026-05-28; updated article count reference 120→139

---

## [2.5.6] - 2026-05-27

### 🐛 Fix — Claude Code Configuration Alignment with Official Documentation

### Fixed
- **`.claude/settings.json`** — Removed `--force-with-lease` from deny list (contradicted 5 project docs endorsing it; deny rules are absolute in Claude Code)
- **`.claude/settings.json`** — Removed redundant `Bash(cat *)` and `Bash(find * -type f)` allow rules (built-in read-only commands never prompt)
- **`.claude/agents/researcher.md`** — Changed `model: haiku` → `model: sonnet` and `effort: high` → `effort: medium` (effort levels are silently ignored on Haiku)
- **`.claude/AI_INIT.md`** — Added missing `"type": "stdio"` to MCP server recovery template (would cause launch failure)
- **`.claude/skills/*/SKILL.md`** (5 files) — Removed non-standard `when_to_use` frontmatter field (not in Claude Code spec, silently ignored)

### Added
- **`.claude/settings.json`** — Added `Read(.env)`, `Read(.env.*)`, `Read(secrets/**)` to deny list for secret protection
- **`docs/specs/pending/UPDATE_CLAUDE_CODE_CONFIGURATION_ALIGNMENT_SPEC.md`** — Formal specification documenting all changes with citations

### Changed
- **`.claude/AI_UPDATE.md`** — Researcher checklist now verifies `model: sonnet` in addition to effort/permissionMode
- **`CLAUDE.md`** — Agent table updated: researcher row reflects `sonnet` model

---

## [2.5.5] - 2026-05-27

### 🤖 Enhancement — Comprehensive Claude Code Setup (Full Feature Utilization)

### Added
- **`.claude/rules/`** — 4 path-scoped rule files (documentation, security, specification, testing) that load only when relevant files are in context, optimizing token usage
- **`.claude/skills/`** — 5 modern SKILL.md workflows replacing legacy commands: `initialize`, `shutdown`, `review`, `create-spec`, `pre-commit` — each with full frontmatter (description, when_to_use, allowed-tools, model, effort)
- **`.mcp.json`** — project-root MCP server configuration with `sequential-thinking` server (universal, npx-based, no API keys required)
- **`CLAUDE.local.md.example`** — template for personal Claude Code overrides (gitignored via new .gitignore entries)
- **`.claude/AI_INIT.md`** — Claude Code specific initialization prompt (populates CLAUDE.md placeholders, configures MCP, verifies structure)
- **`.claude/AI_UPDATE.md`** — Claude Code specific update prompt (changelog delta detection, structure verification, agent sync, freshness check)
- **`AI_CONTEXT.md`** — universal AI-agnostic entry point documenting knowledge architecture, tool-specific discovery files, and quick-start guide for any AI assistant

### Changed
- **`CLAUDE.md`** — restructured from a simple pointer file to a curated ~90-line project memory with: project overview, quick commands, key file locations, core conventions, agent table, and project-specific notes section
- **`.claude/settings.json`** — added `$schema` (enables IDE autocomplete), `model`, `env`, `includeGitInstructions` keys; added `Bash(rm -rf *)` to deny list
- **`.claude/agents/*.md`** (all 7) — enriched with full frontmatter (`model`, `permissionMode`, `maxTurns`, `effort`, `color`, `memory`) and hybrid body containing inline condensed prompts (responsibilities, workflow, key rules) plus `@import` referencing canonical `.github/agents/` files
- **`.gitignore`** — added `CLAUDE.local.md` and `.claude/settings.local.json` entries
- **`.github/copilot-instructions.md`** — standardized all ~40 path references to git-root-relative format (`docs/...` instead of `docs/...`)
- **`docs/copilot-learning/`** → renamed to **`docs/reference/`** — removes Copilot branding from AI-agnostic reference documentation

### Migration Checklist (v2.5.5)

> Used by `AI_UPDATE.md` Step 1.5 to verify that this version's changes are present.

**New files to verify:**
- [ ] `.claude/rules/` directory exists with 4 `.md` files (documentation, security, specification, testing)
- [ ] `.claude/skills/` directory exists with 5 subdirectories, each containing `SKILL.md`
- [ ] `.mcp.json` exists at project root with `mcpServers.sequential-thinking` configured
- [ ] `CLAUDE.local.md.example` exists at project root
- [ ] `.gitignore` contains `CLAUDE.local.md` and `.claude/settings.local.json`
- [ ] `.claude/AI_INIT.md` exists with `CLAUDE_INIT_v1.0.0` version tag
- [ ] `.claude/AI_UPDATE.md` exists with `CLAUDE_UPDATE_v1.0.0` version tag
- [ ] `AI_CONTEXT.md` exists at project root with tool-specific entry points table

**Modified files to verify:**
- [ ] `CLAUDE.md` contains "Claude Code Project Memory" heading (not just a pointer)
- [ ] `.claude/settings.json` has `"$schema"` key and `"model"` key
- [ ] All `.claude/agents/*.md` files have `model:`, `permissionMode:`, `maxTurns:`, `effort:`, `color:` in frontmatter
- [ ] All `.claude/agents/*.md` bodies contain `@.github/agents/` import reference
- [ ] `.github/copilot-instructions.md` uses `.github/` prefix for all doc/domain/language links
- [ ] `docs/reference/` exists (renamed from `copilot-learning/`)

**No deletions required for this version.**

---

## [2.5.3] - 2026-05-27



### 🤖 Enhancement — Explicit MCP Server Guidance Across All Core Agent Prompts

### Added
- **MCP SERVER USAGE (WHEN AVAILABLE)** section added to all 7 core agent instruction files, documenting the recommended discovery → planning → minimal-edit flow with fallback to local tools:
  - `.github/agents/developer-agent.md`
  - `.github/agents/localization-agent.md`
  - `.github/agents/manual-writer-agent.md`
  - `.github/agents/researcher-agent.md`
  - `.github/agents/reviewer-agent.md`
  - `.github/agents/spec-writer-agent.md`
  - `.github/agents/workflow-agent.md`
- **`mcp_usage_rules`** block added to `.github/agent-focus-rules.yml` to centralize the MCP-first principle across all agents.
- **YAML frontmatter** (`name`/`description`) added to `.github/agents/manual-writer-agent.md` to satisfy the required agent file format.

### Changed
- Copilot instructions "Before Ending Session" checklist now includes a **Template Changelog & Version Checklist** requiring that `TEMPLATE_CHANGELOG.md`, `README.md`, and the `copilot-instructions.md` footer are updated whenever template-level files are changed.
- `.github/prompts/session-shutdown.prompt.md` extended with a **Step 0 — Template changelog & version gate** that blocks the shutdown routine from completing until the changelog and version are current.

### Migration Checklist (v2.5.3)

> Used by `AI_UPDATE.md` Step 1.5 to verify that this version's changes are present.

> **Note**: The items below are **prompt/tool-file checks** (category 3 in Step 1.5d). They verify
> template-internal files, not project-specific files. In downstream project repositories these
> items are informational only — mark them ℹ️ Info-only and do not queue for Step 3e.

**Agent files to verify (informational in downstream repos):**
- [ ] `.github/agents/developer-agent.md` contains `### 🧰 MCP SERVER USAGE (WHEN AVAILABLE)`
- [ ] `.github/agents/localization-agent.md` contains `### 🧰 MCP SERVER USAGE (WHEN AVAILABLE)`
- [ ] `.github/agents/manual-writer-agent.md` starts with YAML frontmatter (`---\nname:`)
- [ ] `.github/agents/manual-writer-agent.md` contains `### 🧰 MCP SERVER USAGE (WHEN AVAILABLE)`
- [ ] `.github/agents/researcher-agent.md` contains `### 🧰 MCP SERVER USAGE (WHEN AVAILABLE)`
- [ ] `.github/agents/reviewer-agent.md` contains `### 🧰 MCP SERVER USAGE (WHEN AVAILABLE)`
- [ ] `.github/agents/spec-writer-agent.md` contains `### 🧰 MCP SERVER USAGE (WHEN AVAILABLE)`
- [ ] `.github/agents/workflow-agent.md` contains `### 🧰 MCP SERVER USAGE (WHEN AVAILABLE)`

**Config/rules files to verify (informational in downstream repos):**
- [ ] `.github/agent-focus-rules.yml` contains `mcp_usage_rules:` block

**Guardrails to verify (informational in downstream repos):**
- [ ] `.github/copilot-instructions.md` "Before Ending Session" contains "Template Changelog & Version Checklist"
- [ ] `.github/prompts/session-shutdown.prompt.md` contains "Step 0" template changelog gate

**No deletions required for this version.**

---

## [2.5.2] - 2026-05-20

### ✨ Feature Update — Researcher Agent Template Capability

### Added
- New custom agent definition:
  - `.github/agents/researcher-agent.md`
- New agent registration in:
  - `.github/copilot-agents.yml` (`researcher`)

### Changed
- Updated template documentation to reflect **7 total agents** (including Researcher):
  - `.github/agents/README.md`
  - `.github/copilot-instructions.md`
  - `.github/README.md`
  - `.github/QUICK_START.md`
  - `.github/TEMPLATE_FEATURES.md`
- Completed spec lifecycle for:
  - `FEATURE_MICROSOFT_365_COPILOT_RESEARCHER_SPEC`
  - moved from pending updates to archive and updated index/session tracking

### Migration Checklist (v2.5.2)

> Used by `AI_UPDATE.md` Step 1.5 to verify that this version's changes are present.

**Agent files/config to verify:**
- [ ] `.github/agents/researcher-agent.md` exists
- [ ] `.github/copilot-agents.yml` contains `agents.researcher`

**Documentation updates to verify:**
- [ ] `.github/agents/README.md` lists the Researcher agent
- [ ] `.github/TEMPLATE_FEATURES.md` shows 7 total agents
- [ ] `.github/README.md` reflects Researcher in the agent list

**No deletions required for this version.**

---

## [2.5.1] - 2026-05-18

### 🐛 Bug Fix — AI_UPDATE Changelog Tracking

### Fixed
- **`AI_UPDATE.md` did not process `TEMPLATE_CHANGELOG.md`** to detect and apply version delta changes.
  - Before this fix: `AI_UPDATE.md` only updated the date footer and knowledge references, completely ignoring new sections/behaviors introduced by newer template versions.
  - After this fix: `AI_UPDATE.md` now runs **Step 1.5 — Changelog Delta Analysis** which detects the project's template version, computes the delta against the latest template version, and applies (or reports) all missing changes.

### Added
- **Step 1.5 — Changelog Delta Analysis** in `AI_UPDATE.md`:
  - 1.5a: Detects project's current `**Template Version**:` from `copilot-instructions.md` footer
  - 1.5b: Reads latest template version from `TEMPLATE_CHANGELOG.md`
  - 1.5c: Computes version delta (list of versions newer than project's version)
  - 1.5d: Executes `### Migration Checklist` items from each changelog entry in the delta
  - 1.5e: Prints structured delta report before any edits
  - 1.5f: Queues `**Template Version**` footer update for Step 3f
- **Step 3e** in `AI_UPDATE.md`: Apply changelog delta content changes to `copilot-instructions.md` (sections queued by Step 1.5d)
- **`Changelog Delta Coverage` guardrail** in `AI_UPDATE.md`: ensures all migration checklist items are either applied or explicitly deferred
- **`Template Version Updated` guardrail** in `AI_UPDATE.md`: ensures `**Template Version**:` footer is updated after delta is applied
- **Structured `### Migration Checklist` subsections** in `TEMPLATE_CHANGELOG.md` for v2.2.0, v2.3.0, v2.4.0, and v2.5.0 — machine-readable checklists consumed by Step 1.5

### Impact
- `AI_UPDATE.md` now works without git access; it uses `TEMPLATE_CHANGELOG.md` as the single source of truth for version deltas
- Projects running `AI_UPDATE.md` will now receive all new sections, behaviors, and structural changes introduced by newer template versions
- Migration checklists in the changelog are explicit and actionable — the AI can check each item independently

### Migration Checklist (v2.5.1)

> Used by `AI_UPDATE.md` Step 1.5 to verify that this version's changes are present.

> **Note**: The items below are **prompt/tool-file checks** (category 3 in Step 1.5d). They verify
> template-internal files, not project-specific files. In downstream project repositories these
> items are informational only — mark them ℹ️ Info-only and do not queue for Step 3e.

**`AI_UPDATE.md` — verify (template-internal file check):**
- [ ] `AI_UPDATE.md` contains `## STEP 1.5 — Changelog Delta Analysis` section
- [ ] `AI_UPDATE.md` version tag reads `AI_UPDATE_v2.2.0` or later
- [ ] Execution Checklist includes `Step 1.5`, `Step 3e`, and `Step 3f` items

**`TEMPLATE_CHANGELOG.md` — verify (template-internal file check):**
- [ ] `### Migration Checklist (v2.5.0)` subsection exists in the v2.5.0 entry
- [ ] `### Migration Checklist (v2.4.0)` subsection exists in the v2.4.0 entry
- [ ] `### Migration Checklist (v2.3.0)` subsection exists in the v2.3.0 entry
- [ ] `### Migration Checklist (v2.2.0)` subsection exists in the v2.2.0 entry

**No deletions required for this version.**

---

## [2.5.0] - 2026-05-18

### 🚀 Session Lifecycle Update - Initialize/Shutdown Codewords

### Added
- **Session Lifecycle Codewords** in `.github/copilot-instructions.md`
  - Added `Initialize` startup routine requirements
  - Added `Shutdown` end-of-session routine requirements
- **Updated startup prompt**: `.github/prompts/session-startup.prompt.md` to:
  - Enforce reading all files in root `initialize/` directory at startup
  - Align startup checks with `docs/specs/pending/INDEX.md` and `SESSION_LOG.md`
- **Added shutdown prompt**: `.github/prompts/session-shutdown.prompt.md` to:
  - Enforce updating `SESSION_LOG.md` at session end
  - Enforce persisting distilled learnings to `initialize/SESSION_MEMORY.md`
- **Initialization context bundle**:
  - `initialize/README.md`
  - `initialize/SESSION_MEMORY.md`

### Impact
- Standardizes startup and shutdown behavior across sessions
- Improves cross-session continuity with persistent memory in `initialize/`
- Reduces risk of lost context between independent AI sessions

### Migration Checklist (v2.5.0)

> Used by `AI_UPDATE.md` Step 1.5 to verify that this version's changes are present.

**`copilot-instructions.md` — sections to verify:**
- [ ] `## 🔁 Session Lifecycle Codewords` heading exists
- [ ] Section describes the `Initialize` codeword with startup requirements (read all files in root `initialize/` directory, run pre-work checks)
- [ ] Section describes the `Shutdown` codeword with end-of-session requirements (update `SESSION_LOG.md`, persist learnings to `initialize/SESSION_MEMORY.md`)
- [ ] Section references `.github/prompts/session-startup.prompt.md` and `.github/prompts/session-shutdown.prompt.md`

**Files that should now exist:**
- [ ] `initialize/README.md`
- [ ] `initialize/SESSION_MEMORY.md`
- [ ] `.github/prompts/session-startup.prompt.md`
- [ ] `.github/prompts/session-shutdown.prompt.md`

**No deletions required for this version.**

---

## [2.4.0] - 2026-02-16

### 🚀 Major Update - Knowledge Base Integration & Copilot Instructions Optimization

#### Knowledge Base Integration (Phase 1 & 2)
- **Added TOC** to `copilot-instructions.md` with 28 navigation links in 6 logical groups
- **Added 3 quick reference boxes** (Agent Coordination, Pre-Work Checklist, Code Quality Checks)
- **Consolidated redundant sections** in Final Notes → cross-references only
- **16 new knowledge-base pattern references** added to `copilot-instructions.md`
- **Knowledge base coverage**: 97% (34 of 35 patterns referenced)
- **Knowledge Base INDEX.md** expanded: 28 → 50 total entries

#### Knowledge Base Articles Added
- `agents/COORDINATOR_DELEGATION_HESITATION.md` — anti-pattern for delegation hesitation
- `agents/PARALLEL_TASK_DELEGATION_PATTERN.md` — 3x–5x speedup with parallel agents
- `INSTRUCTIONS_COMPRESSION_WORKFLOW.md` — compress large instruction files
- `TEACHABLE_MOMENT_COMPRESSION_PATTERN.md` — compress verbose patterns
- `ERROR_COLLECTION_WRAPPER_PATTERN.md` — agnostic error collection
- `THIN_INTERFACE_PRINCIPLE.md` — single-responsibility interfaces
- `TRUST_PLATFORM_STANDARDS.md` — trust platform error handling
- `NO_SHORTCUTS_THOROUGHNESS_MANTRA.md` — AI thoroughness principle
- `tools/SERENA_*` — Serena MCP setup guides (Windows, remote server, memory session)
- `tools/OLLAMA_LOCAL_API_SETUP.md` — local LLM setup
- `AI_SHORTCUT_PREVENTION_TODO_ELIMINATION.md` — prevent TODO shortcuts in AI code
- `TEST_DATA_SETUP_VERIFICATION_PATTERN.md` — test data verification pattern
- `agents/AGENT_CLI_COMMAND_VALIDATION_PATTERN.md` — CLI command validation
- `al/AL_TRY_FUNCTION_PATTERNS.md` — TryFunction vs Codeunit.Run patterns
- `al/AL_TOOLTIP_PATTERN.md` — ToolTip property best practices
- `al/AL_COMMITBEHAVIOR_INTERFACE_WRAPPER_PATTERN.md` — CommitBehavior on interfaces

#### Files Changed
- `copilot-instructions.md`: 1,813 → ~1,940 lines (+126 lines, +7%)
- `docs/articles/INDEX.md`: 28 → 50 total entries
- `docs/pending-updates/INDEX.md`: status updated

### Migration Checklist (v2.4.0)

> Used by `AI_UPDATE.md` Step 1.5 to verify that this version's changes are present.

**`copilot-instructions.md` — sections to verify:**
- [ ] `## 📚 Quick Navigation` (or equivalent TOC/navigation block) exists near the top of the file with links to major sections
- [ ] Quick-reference boxes exist for: Agent Coordination, Pre-Work Checklist, and Code Quality Checks (boxes with `✅ ALWAYS DO FIRST:` or equivalent format)
- [ ] `## 📚 Project Knowledge Base` section references both `docs/KNOWLEDGE_CONTENT_MAP.md` and `docs/articles/INDEX.md`
- [ ] ~~`## 🔴 Reliability Guardrails Snapshot` section exists~~ — **superseded by v2.21.0**: replaced by `## Behavioral Rules` pointer to `.github/instructions/`; skip this item if v2.21.0 has been applied

**Files that should now exist:**
- [ ] `docs/CONTENT_MAP.md`
- [ ] `docs/articles/agents/COORDINATOR_DELEGATION_HESITATION.md`
- [ ] `docs/articles/agents/PARALLEL_TASK_DELEGATION_PATTERN.md`
- [ ] `docs/articles/INSTRUCTIONS_COMPRESSION_WORKFLOW.md`

**No deletions required for this version.**

---

## [2.3.0] - 2026-02-12

### 🚀 Major Update - Knowledge Base System

#### Knowledge Base System
- **New `docs/articles/` folder** with curated project patterns and learnings
- **`docs/articles/INDEX.md`** — central catalogue with 26+ articles
- **Sub-folders**: `agents/` (multi-agent patterns), `al/` (AL-specific patterns), `tools/` (tool guides)
- **Integration guide** (`COPILOT_INTEGRATION_GUIDE.md`) — single command to integrate new knowledge
- **`_KNOWLEDGE_TEMPLATE.md`** — template for creating new knowledge articles

#### Agent Architecture Enhancement
- All 6 agent files updated with **Git Branch-First Workflow** pattern
- **Agent Focus Rules** added (git history limits, delegation constraints, file creation patterns)
- **Copilot CLI best practices** documented (write files immediately, chunking for large files)
- **Coordinator Agent Patterns** added to `copilot-instructions.md`
- **Multi-Agent Invocation Patterns** added to `agents/README.md`

#### Knowledge Articles (Initial Set, ~26 articles)
- Agent chain tracking and delegation patterns
- AL Language: error collection, error handling ErrorInfo (BC27+), codeunit run behavior,
  ReadIsolation, SetLoadFields, package cache structure, object ID ranges, page structure order,
  TempBlob stream order, upgrade codeunit data migration
- Core patterns: Git branch-first, feature branch merge, file replacement safety
- Best practices: test creation, when to stop and regroup, validation before transaction

#### Files Added
- `docs/articles/` — 26 new knowledge articles
- `agents/spec-writer-agent.md` — added focus rules and chain tracking
- `agents/workflow-agent.md` — added (new agent)

### Migration Checklist (v2.3.0)

> Used by `AI_UPDATE.md` Step 1.5 to verify that this version's changes are present.

**`copilot-instructions.md` — sections to verify:**
- [ ] `## 📚 Project Knowledge Base` section exists describing the knowledge base system, its location, and how to consult it
- [ ] Agent Coordination & Delegation section describes **Agent Focus Rules** (git history limits: `git log --oneline -5` not `-20`; delegation constraints; file creation patterns)

**Files that should now exist:**
- [ ] `docs/articles/INDEX.md`
- [ ] `docs/articles/README.md`
- [ ] `docs/articles/_KNOWLEDGE_TEMPLATE.md`
- [ ] `docs/articles/agents/` (directory with at least one article)
- [ ] `.github/agents/spec-writer-agent.md`
- [ ] `.github/agents/workflow-agent.md`

**No deletions required for this version.**

---

## [2.2.0] - 2026-01-30

### 🚀 Major Update - New Agents, Workflows & Documentation Tooling

#### New Copilot Agents
- **Workflow Agent** (`workflow-agent.md`, 858 lines) — GitHub Actions and CI/CD expert
  - Debugging GitHub Actions workflows
  - Fixing permission issues (`workflows: write`)
  - Optimizing CI/CD pipelines
  - Git operations in automated contexts

#### Manual Writer Agent (significant enhancement)
- Now documents **application features only** (not repository operations or dev tasks)
- Manual location structure: `docs/manuals/[app-name]/`
- DOCX conversion support via `convert-manual-to-docx.py`

#### New GitHub Actions Workflows
- **`compress-sessions.yml`** — Monthly automated session log compression
- **`daily-manual-check.yml`** — Daily at 2 AM UTC, checks if manuals need updating
- **`initialize-copilot-instructions-plan-b.yml`** — Minimal one-step initialization
  - Commits directly to default branch (no PR permission issues)
  - Sets language-specific defaults automatically

#### New Scripts
- **`compress_session_log.py`** — Session log compression (archive old sessions)
- **`convert-manual-to-docx.py`** — Markdown → DOCX conversion

#### Documentation Additions
- **`docs/SESSION_LOG_MANAGEMENT.md`** — session log size management guide
- **`docs/SESSION_LOG_COMPRESSION_QUICK_REF.md`** — quick reference
- **`docs/manual-templates/`** — DOCX templates and samples
- **`docs/manuals/`** — application user manuals root directory
- **`docs/domains/`** — domain guides (architecture, database, error handling, etc.)
- **`docs/languages/`** — language guides (AL, C#, Java, Python, TypeScript)
- **`docs/copilot-learning/`** — Copilot learning materials folder

#### Localization Agent Compression
- Reduced from 1,016 → 463 lines (54% reduction, 61% file size reduction)
- Removes verbose chain-tracking boilerplate while preserving all core functionality

#### copilot-instructions.md Optimizations
- Template Configuration System overhaul (schema/config alignment)
- Documentation Location Guide integrated (`docs/domains/DOCUMENTATION_LOCATION_GUIDE.md`)
- GitHub Mention Handling section added (prevents `@username` notification spam)
- `copilot-agents.yml` updated with shared focus rules

### Migration Checklist (v2.2.0)

> Used by `AI_UPDATE.md` Step 1.5 to verify that this version's changes are present.

**`copilot-instructions.md` — sections to verify:**
- [ ] `## 🚫 CRITICAL: GitHub Mention Handling` section exists (warns against `@username` in docs, commits, PRs, comments — only safe in decorators, emails, or issue refs like `#123`)
- [ ] Manual Writer section (or equivalent) states that manuals are for **application features only**, not repository operations or dev tasks, and documents the location structure (`docs/manuals/[app-name]/`)

**Files that should now exist:**
- [ ] `.github/agents/workflow-agent.md`
- [ ] `.github/agents/manual-writer-agent.md`
- [ ] `.github/workflows/compress-sessions.yml`
- [ ] `.github/workflows/daily-manual-check.yml`
- [ ] `.github/workflows/initialize-copilot-instructions-plan-b.yml`
- [ ] `.github/scripts/compress_session_log.py`
- [ ] `.github/scripts/convert-manual-to-docx.py`
- [ ] `docs/domains/` directory (with domain guides: ARCHITECTURE_GUIDE.md, DATABASE_GUIDE.md, etc.)
- [ ] `docs/languages/` directory (with language guides: AL, C#, Java, Python, TypeScript)
- [ ] `docs/SESSION_LOG_MANAGEMENT.md`

**No deletions required for this version.**

---

## [2.1.2] - 2026-01-25

### 🐛 Bug Fix - Missing GH_TOKEN in Workflows

### Fixed
- **GitHub Actions Authentication** - Added missing `GH_TOKEN` environment variable to PR creation steps
  - Fixed `initialize-repository.yml` - Added `GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}` to "Create Pull Request" step
  - Fixed `initialize-copilot-instructions.yml` - Added `GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}` to "Create Pull Request" step
  - Resolves error: "gh: To use GitHub CLI in a GitHub Actions workflow, set the GH_TOKEN environment variable"
  - Aligns with existing pattern already implemented in `add-al-app.yml`
  - Minimal change: 4 lines total (2 per file)

### Impact
- Users can now successfully run initialization workflows without authentication errors
- Pull requests are created successfully during repository setup
- Consistent authentication pattern across all workflows using `gh` CLI

---

## [2.1.0] - 2026-01-23

### 🚀 Major Update - Documentation & Automation Systems

This release adds comprehensive documentation structure, 2 new Copilot agents, 3 new workflows, and an automated initialization system.

### Added

#### Copilot Agents (2 New)
- **Spec Writer Agent** (950 lines) - Feature specification expert
  - Creates detailed feature specifications from requirements
  - Documents database schema changes and relationships
  - Defines API contracts and interfaces
  - Outlines implementation phases with clear deliverables
  - Creates comprehensive test scenarios
  - Ensures specification completeness and clarity
  - Integrates with auto-spec-creation workflow

- **Localization Agent** (500+ lines) - Multi-language translation expert
  - Manages translation files (JSON-based system)
  - Ensures proper use of `tr()` function throughout codebase
  - Maintains translation completeness across all languages
  - Handles regional formatting (dates, numbers, currency)
  - Validates translation consistency and correctness
  - Manages translation dictionary for reusable translations
  - Automates translation workflow (extract, update, validate)

#### GitHub Actions Workflows (3 New)
- **auto-spec-creation.yml** - Automated specification generation
  - Triggers on "Specification Request" issue creation
  - Uses Spec Writer Agent to generate detailed specification
  - Creates PR with new spec file in `docs/specs/pending/`
  - Auto-updates INDEX.md with new spec entry
  - Assigns PR to reviewer for approval
  - Includes comprehensive spec checklist in PR description

- **security-on-merge.yml** - Comprehensive security scanning
  - Runs on merge to main/master branch
  - Bandit security linter for {{LANGUAGE}} code analysis
  - Safety dependency vulnerability scanning
  - Checks for hardcoded secrets and credentials
  - Validates dependency versions against CVE database
  - Creates detailed security report with findings
  - Blocks merge on critical vulnerabilities (configurable)
  - Posts security summary as PR comment

- **initialize-copilot-instructions.yml** - Automated project initialization
  - Triggers on "Initialize Copilot Instructions" issue
  - Replaces 35+ placeholders with project-specific values
  - Placeholders: PROJECT_NAME, LANGUAGE, GUI_FRAMEWORK, DATABASE, etc.
  - Creates customized copilot-instructions.md (1961 lines)
  - Updates all configuration files with project details
  - Creates PR with all customizations applied
  - Includes setup checklist in PR description
  - Links to QUICK_START.md and CUSTOMIZATION_CHECKLIST.md

#### Documentation Structure (Complete System)
- **docs/specs/pending/** - Specification tracking system
  - `INDEX.md` - Priority tracking (High/Medium/Low/Recently Completed)
  - `_SPEC_TEMPLATE.md` - Comprehensive specification template
  - `README.md` - Specification workflow documentation
  - Status tracking: Planned → In Progress → Completed
  - Automatic archiving on completion with dates
  - Search functionality for specifications

- **docs/specs/archive/** - Completed implementations archive
  - Historical documentation with `_IMPLEMENTED_YYYY-MM-DD` suffix
  - Implementation notes and any deviations from spec
  - Lessons learned and technical decisions
  - Searchable archive for reference

- **docs/test-scenarios/** - Test documentation framework
  - `INDEX.md` - Test scenario tracking and status
  - `README.md` - Testing workflow and guidelines
  - Test scenario templates with structure
  - Individual scenarios (`TEST_SCENARIO_*.md`)
  - Test execution tracking and results
  - Links to automated tests

- **docs/cleanup-reports/** - Project organization documentation
  - Completion summaries (`COMPLETION_*.md`)
  - Refactoring documentation
  - Technical debt tracking
  - Code organization reports
  - Project milestone summaries

#### Helper Scripts
- **.github/scripts/sync_index.sh** - INDEX.md synchronization utility
  - Detects stale entries (spec listed but file missing)
  - Auto-archives completed specifications with dates
  - Updates INDEX.md status automatically
  - Creates backup before making changes
  - Validates all file references
  - Cleans up "Recently Completed" section
  - Run automatically by Auto-Implementation workflow
  - Manual usage: `./.github/scripts/sync_index.sh`

#### Initialization System
- **Issue Template**: `.github/ISSUE_TEMPLATE/initialize-copilot-instructions.yml`
  - Form-based issue for project initialization
  - Collects: Project name, language, frameworks, domain, etc.
  - Validates required fields
  - Auto-assigns to initialization workflow
  - Provides context for customization

- **Setup Guides**:
  - `.github/QUICK_START.md` - Multi-speed setup options
    - **5-minute setup**: Basic placeholders only
    - **15-minute setup**: Common customizations
    - **Full customization**: Complete project-specific setup (30-60 min)
  - `.github/CUSTOMIZATION_CHECKLIST.md` - 7-phase detailed guide
    - Phase 1: Essential Placeholders (MUST do)
    - Phase 2: Project Context (SHOULD do)
    - Phase 3: Technical Stack (SHOULD do)
    - Phase 4: Domain-Specific Content (SHOULD do)
    - Phase 5: Development Standards (CAN do)
    - Phase 6: Advanced Features (CAN do)
    - Phase 7: Polish & Finalize (NICE to do)

- **Copilot Instructions Template**: `.github/copilot-instructions.md` (1961 lines)
  - Comprehensive project instructions template
  - 35+ placeholders for customization
  - Sections: Architecture, Standards, Database, Testing, Security, etc.
  - Language-agnostic with examples for Python, TypeScript, Go
  - Ready for immediate use after initialization

#### Placeholder System (35+ Placeholders)
**Project Identity:**
- `{{PROJECT_NAME}}` - Project name
- `{{PROJECT_DESCRIPTION}}` - Short description
- `{{PROJECT_TYPE}}` - Desktop/Web/API/CLI

**Technology Stack:**
- `{{PROGRAMMING_LANGUAGE}}` - Python, TypeScript, Go, etc.
- `{{GUI_FRAMEWORK}}` - PyQt6, Electron, Fyne, etc.
- `{{DATABASE_FRAMEWORK}}` - SQLAlchemy, TypeORM, GORM, etc.
- `{{TEST_FRAMEWORK}}` - pytest, Jest, Go testing, etc.
- `{{PACKAGE_MANAGER}}` - pip, npm, go mod, etc.
- `{{BUILD_TOOL}}` - PyInstaller, electron-builder, go build, etc.

**Domain-Specific:**
- `{{DOMAIN}}` - Retail, Healthcare, Finance, etc.
- `{{TARGET_USERS}}` - End users description
- `{{PRIMARY_USE_CASE}}` - Main use case
- `{{KEY_FEATURES}}` - Core features list

**Architecture:**
- `{{ARCHITECTURE_PATTERN}}` - 3-layer, microservices, etc.
- `{{DATABASE_TYPE}}` - SQLite, PostgreSQL, MongoDB, etc.
- `{{DEPLOYMENT_TARGET}}` - Desktop, Cloud, On-premise, etc.

**And 20+ more** for specific customization needs

### Changed

#### Documentation Updates
- Updated `HOW_TO_USE.md` with:
  - 4 Copilot agents documentation (was 2)
  - 8 GitHub workflows documentation (was 5)
  - Complete documentation structure section
  - Initialization system usage guide
  - Updated version history

- Updated `TEMPLATE_FEATURES.md` with:
  - Expanded Copilot agents section (4 agents)
  - Expanded GitHub Actions section (8 workflows)
  - Complete documentation structure details
  - Helper scripts section
  - Updated statistics (25+ docs pages, 4 agents, 8 workflows)

- Enhanced `.github/agents/` with 2 new agent definitions
  - Spec Writer Agent configuration
  - Localization Agent configuration

#### Issue Templates
- Added "Initialize Copilot Instructions" template
- Enhanced "Specification Request" template for auto-spec workflow
- Updated labels and assignees for new workflows

### Fixed
- INDEX.md synchronization issues (now automated with sync_index.sh)
- Specification archiving workflow (proper naming convention)
- Template placeholder consistency across all files

### Deprecated
- Manual INDEX.md updates (now automated via sync_index.sh)

### Removed
- None

### Security
- Added comprehensive security scanning on merge
- Bandit static analysis for security vulnerabilities
- Safety checks for dependency vulnerabilities
- Credential scanning to prevent secret leaks

---

## [2.0.0] - 2026-01-04

### 🎉 Major Update - Production-Ready Features

This release adds enterprise-grade features from a production project, making the template production-ready out of the box.

### Added

#### Core Systems
- **Comprehensive Logging System** (`src/utils/logging_config.py`)
  - Multi-level logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)
  - Color-coded console output
  - Multiple log file handlers (main log, errors only, daily rotating)
  - Rotating file handlers (10MB per file, 5 backups)
  - Performance monitoring utilities (`PerformanceLogger`)
  - Exception logging decorators (`@log_exception`)
  - Entry/Exit logging decorators (`@log_entry_exit`)
  - Logger context manager for temporary level changes
  - Full documentation in `docs/LOGGING_QUICK_REFERENCE.md` and `docs/development/LOGGING.md`

- **Localization/i18n System** (`src/utils/localization.py`)
  - Multi-language support (English, Croatian as examples)
  - Translation management with JSON files
  - Auto-detect system language
  - Fallback to English for missing translations
  - Support for nested translation keys
  - Regional settings (date, number, currency formats)
  - Translation tools (`src/utils/translation_tools.py`)
  - Validation, extraction, update, and XLIFF generation
  - Translation files in `src/translations/`

- **Date Range Utilities** (`src/utils/date_range_helper.py`)
  - 8 date range presets (TODAY, YESTERDAY, LAST_7_DAYS, etc.)
  - Date range validation
  - Date formatting utilities
  - Support for reports and time-based queries

#### Build & Deployment
- **Master Build Scripts**
  - `build-all.ps1` (PowerShell) - Build all deployment targets at once
  - `build-all.sh` (Bash) - Cross-platform build support
  - `build-translations.ps1` - Compile translation files
  - Selective targeting (build specific components)
  - Parallel execution support
  - Force rebuild options
  - Skip options (translations, zip)
  - Colored output with progress indicators
  - Build statistics and logging

#### Standards & Guidelines
- **PowerShell Scripting Guidelines**
  - Syntax rules (ASCII quotes, splatting, inline conditionals)
  - Testing requirements
  - Common pitfalls to avoid
  - Platform compatibility guidance

#### Documentation
- **Logging Documentation**
  - Quick reference guide (`docs/LOGGING_QUICK_REFERENCE.md`)
  - Comprehensive guide (`docs/development/LOGGING.md`)
  - Usage examples for all logging features

- **Localization Documentation**
  - Translation key naming conventions
  - Tools for managing translations
  - Code review checklist for i18n

### Changed

#### Requirements
- Updated `requirements.txt` with:
  - Deployment tools (pyinstaller)
  - Database drivers (PostgreSQL, MySQL) - optional
  - HTTP requests library
  - Updated version constraints

#### Project Structure
- Added `src/translations/` directory with JSON translation files
- Added `logs/` directory (auto-created by logging system)
- Added `docs/development/` for technical documentation
- Updated `src/utils/` with new utility modules

#### Templates
- Enhanced `HOW_TO_USE.md` with new features section
- Updated documentation structure examples
- Added references to new utilities

### Fixed
- PowerShell script syntax patterns
- Date handling in reports
- Translation file management

### Deprecated
- None

### Removed
- None

### Security
- Enhanced logging with security considerations
- Password hashing with bcrypt (already present)
- Input validation patterns documented

---

## [1.0.0] - 2025-12-23

### Initial Release

#### Added
- Python 3.10+ project structure
- PyQt6 GUI framework setup
- SQLAlchemy database ORM
- Custom GitHub Copilot agents (Developer & Reviewer)
- GitHub Actions workflows (CI/CD, quality, reminders)
- Issue templates (features, bugs, specs, reviews)
- Session log system for AI continuity
- 3-layer architecture (GUI → Services → Database)
- Complete documentation structure
- pytest testing framework
- Code quality tools (black, flake8, mypy)
- Automated setup script (`setup.py`)
- Quick start guide
- Template documentation

---

## How to Update Your Project

### From v2.0.0 to v2.1.0

If you've already created a project from v2.0.0 template, you can add the new features:

1. **Add New Copilot Agents**
   ```bash
   # Copy new agent definitions
   cp new_template/.github/agents/spec-writer-agent.md your_project/.github/agents/
   cp new_template/.github/agents/localization-agent.md your_project/.github/agents/
   ```

2. **Add New GitHub Workflows**
   ```bash
   # Copy new workflow files
   cp new_template/.github/workflows/auto-spec-creation.yml your_project/.github/workflows/
   cp new_template/.github/workflows/security-on-merge.yml your_project/.github/workflows/
   cp new_template/.github/workflows/initialize-copilot-instructions.yml your_project/.github/workflows/
   ```

3. **Add Documentation Structure**
   ```bash
   # Create documentation directories
   mkdir -p your_project/docs/pending-updates
   mkdir -p your_project/docs/archive
   mkdir -p your_project/docs/test-scenarios
   mkdir -p your_project/docs/cleanup-reports
   
   # Copy documentation templates
   cp new_template/docs/specs/pending/_SPEC_TEMPLATE.md your_project/docs/specs/pending/
   cp new_template/docs/specs/pending/INDEX.md your_project/docs/specs/pending/
   cp new_template/docs/specs/pending/README.md your_project/docs/specs/pending/
   cp new_template/docs/test-scenarios/INDEX.md your_project/docs/test-scenarios/
   cp new_template/docs/test-scenarios/README.md your_project/docs/test-scenarios/
   ```

4. **Add Helper Scripts**
   ```bash
   # Create scripts directory and copy utilities
   mkdir -p your_project/.github/scripts
   cp new_template/.github/scripts/sync_index.sh your_project/.github/scripts/
   chmod +x your_project/.github/scripts/sync_index.sh
   ```

5. **Add Initialization System** (Optional)
   ```bash
   # Copy initialization files
   cp new_template/.github/ISSUE_TEMPLATE/initialize-copilot-instructions.yml \
      your_project/.github/ISSUE_TEMPLATE/
   cp new_template/.github/QUICK_START.md your_project/.github/
   cp new_template/.github/CUSTOMIZATION_CHECKLIST.md your_project/.github/
   
   # Note: Your copilot-instructions.md is already customized
   # Only copy if you want to see new template features
   ```

6. **Update Issue Templates**
   ```bash
   # Add new issue template
   cp new_template/.github/ISSUE_TEMPLATE/specification-request.yml \
      your_project/.github/ISSUE_TEMPLATE/
   ```

### From v1.0.0 to v2.0.0

If you've already created a project from v1.0.0 template, you can add the new features:

1. **Add New Utilities**
   ```bash
   # Copy new utility modules
   cp new_template/src/utils/logging_config.py your_project/src/utils/
   cp new_template/src/utils/localization.py your_project/src/utils/
   cp new_template/src/utils/date_range_helper.py your_project/src/utils/
   cp new_template/src/utils/translation_tools.py your_project/src/utils/
   ```

2. **Add Translation Support**
   ```bash
   # Create translations directory
   mkdir -p your_project/src/translations
   
   # Copy example translation files
   cp new_template/src/translations/*.json your_project/src/translations/
   ```

3. **Add Build Scripts**
   ```bash
   # Copy build scripts
   cp new_template/build-*.ps1 your_project/
   cp new_template/build-*.sh your_project/
   chmod +x your_project/*.sh
   ```

4. **Update Dependencies**
   ```bash
   # Merge requirements
   # Add these to your requirements.txt:
   # pyinstaller>=6.0.0
   # requests>=2.31.0
   ```

5. **Add Documentation**
   ```bash
   # Copy new documentation
   mkdir -p your_project/docs/development
   cp new_template/docs/LOGGING_QUICK_REFERENCE.md your_project/docs/
   cp new_template/docs/development/LOGGING.md your_project/docs/development/
   ```

6. **Update Copilot Instructions** (if needed)
   - Add PowerShell scripting guidelines
   - Add localization standards
   - Add logging standards

---

## Version History

- **v2.5.7** (2026-05-28) - Knowledge base scan and integration update: registered 15 new knowledge articles, added Teachable Moments navigation, and synchronized template version metadata
- **v2.5.2** (2026-05-20) - Added Researcher custom agent, updated agent docs to 7 total agents, and completed Researcher spec archival lifecycle
- **v2.5.1** (2026-05-18) - Bug fix: AI_UPDATE.md now processes changelog delta; added Step 1.5 and Migration Checklists
- **v2.5.0** (2026-05-18) - Session lifecycle codewords and startup/shutdown persistence workflow
- **v2.4.0** (2026-02-16) - Knowledge integration phases 1-2 and copilot instructions optimization
- **v2.3.0** (2026-02-12) - Knowledge base system introduction
- **v2.2.0** (2026-01-30) - New agents, workflows, and documentation tooling
- **v2.1.0** (2026-01-23) - Documentation & automation systems (agents, workflows, docs structure)
- **v2.0.0** (2026-01-04) - Production-ready features (logging, i18n, build scripts)
- **v1.0.0** (2025-12-23) - Initial template release

---

## Future Enhancements

Planned for future versions:

### v2.2.0 (Planned - Q1 2026)
- Multi-language template variations
  - C# / .NET template
  - Java / Spring Boot template
  - TypeScript / Electron template
  - Go template
- Enhanced API templates (REST, GraphQL)
- Docker containerization support
- Kubernetes deployment manifests

### v2.3.0 (Planned - Q2 2026)
- Database migration templates (Alembic)
- Advanced GUI widgets library
- Reporting templates
- Email notification system

### v3.0.0 (Planned)
- Cloud deployment templates (AWS, Azure, GCP)
- Microservices architecture option
- Advanced monitoring and observability
- Multi-tenant support patterns

---

## Breaking Changes

### v2.1.0
No breaking changes. All additions are backward compatible. Existing v2.0.0 projects can adopt new features incrementally.

### v2.0.0
No breaking changes. All additions are backward compatible. Existing v1.0.0 projects can adopt new features incrementally.

---

## Contributing

Found a bug or have a feature request for the template?
1. Check existing issues
2. Create a new issue with "[TEMPLATE]" prefix
3. Describe the improvement or problem clearly

---

## License

This template is a standalone template and follows the same license.

---

**Last Updated**: May 28, 2026
**Template Version**: 2.5.7

## Summary Statistics

### v2.1.0 Additions
- **New Agents**: 2 (Spec Writer, Localization)
- **New Workflows**: 3 (auto-spec, security-on-merge, initialize)
- **New Documentation Structure**: 4 directories + helper scripts
- **New Issue Templates**: 1 (Initialize Copilot Instructions)
- **New Lines of Documentation**: 2,400+ lines
- **Placeholders Supported**: 35+
- **Setup Options**: 3 speeds (5/15/60 minutes)

### Cumulative Template Features (v2.1.0)
- **Copilot Agents**: 4 total
- **GitHub Workflows**: 8 total
- **Issue Templates**: 5 total
- **Utility Modules**: 5+ core utilities
- **Documentation Pages**: 25+ pages
- **Languages Supported**: Python (others in `.github/language-variants/`)
- **Setup Time**: 5-60 minutes (depending on customization level)
