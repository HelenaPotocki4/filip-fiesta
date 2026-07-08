# 🔄 Claude Code Project Update

> **VERSION_TAG:** `CLAUDE_UPDATE_v1.3.7`
> **LAST_UPDATED:** `2026-07-07`

## Changelog

| Version | Date | Changes |
|---------|------|---------|
| v1.3.7 | 2026-07-07 | Template v2.49.55 — Fixed 3 KB articles the Knowledge MCP quality gate flagged below threshold, all now score 100/A: `TM_100_SKILL_REPORT_NOT_SUBSTITUTE_FOR_PENDING_WORK.md` and `TM_102_NEXT_STEPS_SINGLE_SOURCE_MISS.md` each had a leftover `##`-styled metadata line before their real H1 (an artifact of an earlier restructuring pass) causing `missing_h1`+`empty_section` warnings — removed. `TM_109_AUTOREFORMAT_CORRUPTED_MARKDOWN_CAUGHT_BY_DIFF_REVIEW.md` was missing the TM template's required Fix/Solution section — added `## Fix Applied` describing the `git restore` action already referenced elsewhere in the article. No new rule/skill/agent file. Verify: `GET /quality-articles?below_threshold=true` returns an empty list. |
| v1.3.6 | 2026-07-07 | Template v2.49.54 — `/housekeeping` issued an `Edit` call while on `main` (5th `branch_before_edit.md` violation): the routine's only branch check lived at Step 8 (commit time), but Step 3a (removing a resolved PENDING_NOTES.md entry) writes files several steps earlier. Fixed by adding an explicit branch-check line right after Step 1 in `.claude/skills/housekeeping/SKILL.md` and `.github/prompts/housekeeping.prompt.md`, naming Steps 3a/4/5 as the write points it must precede. `branch_before_edit.md` + `branch-before-edit.instructions.md` backfilled with the 5th occurrence. No new rule/skill/agent file. Verify: `.claude/skills/housekeeping/SKILL.md` has a branch-check line right after Step 1; `branch_before_edit.md`'s Source section lists a 2026-07-07 fifth-occurrence entry. |
| v1.3.5 | 2026-07-07 | Template v2.49.53 — New TM #109 documenting a background-process markdown corruption caught during PR #407's follow-up quality fixes: every wrapped line of `TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md` had been split into its own paragraph and mid-sentence `**bold**` escaped to `\*\*bold\*\*`, while sibling articles modified by the same process were legitimately reformatted (list renumbering, hr-style normalization). The file stayed syntactically valid and passed the quality gate — only reading the diff content, not just the stat, surfaced it. Restored via `git restore`. No new rule/skill/agent file. Verify: `docs/articles/INDEX.md` shows Other 59/Total 238; TM_109 full + concise pair exist. |
| v1.3.4 | 2026-07-06 | Template v2.49.52 — Fixed 3 live bugs in this repo's own `.github/hooks/` configs found while reviewing new downstream KB articles: bare relative path in `bash`/`powershell` command fields (silent fail-open no-op on Windows — `security.json`, `block-main-commits.json`, both `.json.example` files, plus the README example) fixed to explicit `powershell -NoProfile -File "..."`/`bash "..."` invocation; deny mechanism in `check-secrets.{ps1,sh}` and `block-main-commits.{ps1,sh}` corrected from `exit 1` to `exit 0`+stdout JSON (non-zero is the fail-closed crash channel that discards the reason, per a live-verified Copilot CLI session — TM #106). Also fixed 4 tracked Claude Code hook docs missing `${CLAUDE_PROJECT_DIR}` in their `-File` command examples, and corrected a false working-directory claim in `DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` (TM #108). Rejected a duplicate TM article and resolved a TM #106/#107 numbering collision (renumbered to #107/#108) before integrating. No new rule/skill/agent file. Verify: `docs/articles/INDEX.md` shows Patterns 52/Other 58/Total 237; grep confirms zero remaining bare-path occurrences in `.github/hooks/*.json(.example)` and zero remaining `exit 1` on a deny path in the 4 hook scripts. |
| v1.3.3 | 2026-07-06 | Template v2.49.51 — New TM #105 documenting a real fail-open-fix regression found during PR #404's review (a fallback keyed on exit code couldn't distinguish "crashed" from "deliberately denied," silently allowing secrets through). Separately, `/shutdown`'s own knowledge-capture step caused a 4th `branch_before_edit.md` violation (wrote the TM files directly on `main`) — fixed by adding an explicit inline branch-check to that exact step in both `.claude/skills/shutdown/SKILL.md` and `.github/prompts/session-shutdown.prompt.md`, since a rule-text-only fix had already failed 3 prior times for this category. `branch-before-edit.instructions.md`'s Source section backfilled with the 3rd occurrence it was missing. No new rule/skill/agent file (skill and mirror amended in place). Verify: `docs/articles/INDEX.md` shows Other 54/Total 232; `python .github/scripts/validate-knowledge-references.py` reports 0 missing; `.claude/skills/shutdown/SKILL.md` Step 4 has a "Branch check first" line. |
| v1.3.2 | 2026-07-06 | Template v2.49.50 — `.github/hooks/` gained `block-main-commits.json` (preToolUse, generic — denies `git commit`/`push` on `main`) and two example hooks shipped inert as `localization-guard.json.example`/`test-existence-check.json.example` (ported from a downstream project; path patterns hardcoded to that project's layout). Fixed 3 real bugs in `check-secrets.{ps1,sh}` discovered during that port: tool-name filter used `("write","edit","create_file")` instead of Copilot's actual `("edit","create")` (so new files with secrets were never scanned), deny JSON used `{decision,reason}` instead of the `preToolUse` contract's `{permissionDecision,permissionDecisionReason}`, and `check-secrets.sh`'s `set -euo pipefail` meant a missing `python3` denied every tool call instead of failing open like its siblings. Also fixed a `$repoRoot` off-by-one in the new example `.ps1` scripts (`Split-Path -Parent` twice from `scripts/` lands on `.github/`, not repo root) by switching to `git rev-parse --show-toplevel`. No new rule/skill/agent file. **Reminder**: the example hooks are inert until you copy `*.json.example` → `.json` and edit the hardcoded path pattern(s) in the corresponding script — see `.github/hooks/README.md`. Verify: `Get-Content .github/hooks/scripts/check-secrets.ps1 | Select-String permissionDecision` shows 2 matches; `bash -n .github/hooks/scripts/check-secrets.sh` parses clean. |
| v1.3.1 | 2026-07-06 | Template v2.49.49 — Knowledge MCP v3.4.2 — fixed a real data-loss bug: `build_index()`'s watchdog re-index deletes and re-inserts each changed file's `documents` row (`AUTOINCREMENT` id), which reset `quality_score` to `NULL` on every edit, so the Quality tab's Scan All/Scan Below Threshold always showed Before as empty and every just-fixed document as "new." Fix carries the old `quality_score` forward by filepath before the delete and restores it after the insert (`knowledge-mcp-server/indexer.py`), matching the existing `doc_hits` filepath-relink pattern already in that function. Trade-off: the startup self-heal thread (`_quality_scan_unscored`) no longer auto-catches edited docs on restart since they're no longer NULL — a manual rescan is now required, which is what makes the diff meaningful. A sibling `verified_date`-reset bug was found and deliberately deferred (product decision, not a clear bug). No new rule/skill/agent file. Verify: edit a previously-scored article, wait ~5s for re-index, `SELECT quality_score FROM documents WHERE filepath=...` shows the old score (not NULL); Scan All in the dashboard shows a real Before value and delta, not "new." |
| v1.3.0 | 2026-07-06 | Template v2.49.48 — Fixed the 13 KB articles the Knowledge MCP quality gate had flagged below its 100-point threshold: mdformat GFM pass (12 articles); restructured TM #100/#102/#103/#104's non-standard `---`-wrapped metadata header to the established H1-first/bold-metadata/hr convention (the old form parsed as a CommonMark Setext heading, so mdformat collapsed it into one garbled line — a real formatting bug, not just a lint nit); added language tags to 3 unlabeled code fences (TM #99, TM #101, `TOOL_ROUTING_MAP.md`); renamed `CLAUDE_CODE_SESSION_RECOVERY_VIA_PLAN_FILES_AND_TRANSCRIPTS.md`'s `## Use Cases` to `## When to Use` to satisfy the Pattern-article template check. Also fixed `format_checker.py`'s `unknown_doc_type_label` check: the regex captured a trailing markdown hard-break backslash (`**Doc Type**: Pattern\`) as part of the label, flagging a valid label as unknown — now strips a trailing `\` before validating. No new rule/skill/agent file. Verify: restart the Knowledge MCP server (so the `format_checker.py` fix loads) and confirm `GET /quality-summary` shows `below_count: 0`. |
| v1.2.98 | 2026-07-06 | Template v2.49.46 — Two new opt-in `UserPromptSubmit` hooks: `inject-paused-task-banner.ps1` (per-task, last-marker-wins detection of an unresolved `⏸ PAUSED:` entry, keyed off a new `▶ RESUMED:` companion marker) and `inject-version-drift-banner.ps1` (warns when any of the 5 `changelog_version_update.md`-tracked files disagree with `TEMPLATE_CHANGELOG.md`'s top entry). `.claude/rules/compaction_stop.md` + Copilot mirror document the new marker; `.claude/skills/housekeeping/SKILL.md` + mirror updated so a later `▶ RESUMED:` line clears the archive guard. New KB doc `docs/articles/tools/HALT_STATE_AND_VERSION_DRIFT_BANNERS.md` (Best Practices 114→115, Total 229→230). No new rule/skill/agent file. Verify: both hooks exit 0 with crafted stdin JSON against test SESSION_LOG.md/version-file scenarios; `python .github/scripts/validate-knowledge-references.py` reports 0 missing. |
| v1.2.97 | 2026-07-06 | Template v2.49.45 — New KB article `docs/articles/tools/DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` (Pattern, `docs/articles/tools/`), generalizing the two already-shipped `UserPromptSubmit` injection hooks (`inject-tool-map.ps1`, `inject-git-state.ps1`): presence-not-obedience ceiling, mandatory fail-open, subprocess-timeout requirement, injection-budget guidance, live-vs-cached-snapshot discipline. Written by the article-writer agent, audited at grade A by article-auditor, indexed in `docs/articles/INDEX.md` (Patterns 50→51, Total 228→229), and cross-linked in `docs/CONTENT_MAP.md`. No new rule/skill/agent/instruction file. Verify: file exists at the path above; `docs/articles/INDEX.md` shows Patterns 51/Total 229; `python .github/scripts/validate-knowledge-references.py` reports 0 missing. |
| v1.2.96 | 2026-07-06 | Template v2.49.44 — `.claude/agents/reviewer.md`'s `model:` changed `sonnet`→`opus`; `CLAUDE.md` Available Agents table row updated to match. New "Model Tier for Independent Review Passes" section in `.claude/rules/review_mode_selection.md` + `.github/instructions/review-mode-selection.instructions.md`: agent-spawned reviews (especially of self-diagnostic work) run at a higher tier than the work reviewed, to avoid a correlated blind spot. No new rule/skill/agent file. Verify: `.claude/agents/reviewer.md` frontmatter has `model: opus`; spawning the `reviewer` agent still works. |
| v1.2.95 | 2026-07-06 | Template v2.49.43 — Fixed two deferred PR #378 findings in `knowledge-mcp-server`: (1) staging folder-picker's "Use this folder" button now disables on empty/root selection (`ui.html` — new `#folderPickerConfirmBtn` id, guard in `browseTo()`, defense-in-depth check in `confirmFolderPick()`); (2) `propose_article`'s base64 decode strips whitespace before `b64decode(..., validate=True)` so wrapped base64 from real MCP clients decodes correctly (`server.py`). No new rule/skill/agent file. Verify: `python -m py_compile knowledge-mcp-server/server.py`; open the staging folder picker and confirm the button is disabled at root. |
| v1.2.94 | 2026-07-06 | Template v2.49.42 — 27 KB articles (24 TMs + 3 others) added to `docs/CONTENT_MAP.md`'s appropriate sections, resolving the Knowledge References Audit CI gap (`validate-knowledge-references.py`: 27→0 missing) and the older CONTENT_MAP.md TM-table gap note. Watchdog re-index latency docs fixed (5 stale "~2s" instances → "a few seconds") in the Manual, README, and OVERVIEW.md. `docs/articles/INDEX.md` Statistics table recounted and corrected (Best Practices 116→114, Other 37→53, Total 219→228). `copilot-instructions.md` footer bumped to 2.49.42 per the 5th-tracked-file rule. No new rule/skill/agent file. Verify: `python .github/scripts/validate-knowledge-references.py` reports 0 missing. |
| v1.2.93 | 2026-07-06 | Template v2.49.41 — `.github/copilot-instructions.md`'s footer (`**Template Version**: 2.24.0`, stale since 2026-06-25) fixed to `2.49.41`/`2026-07-05`, and added as a 5th tracked file in `.claude/rules/changelog_version_update.md` + `.github/instructions/changelog-version-update.instructions.md`. No new rule/skill/agent file. Verify: `copilot-instructions.md`'s footer shows Template Version 2.49.41; `changelog_version_update.md` lists 5 tracked items, not 4. |
| v1.2.92 | 2026-07-06 | Template v2.49.40 — Captured a `PENDING_NOTES.md` entry (stale `copilot-instructions.md` version footer, not yet fixed) and annotated `.claude/rules/branch_before_edit.md`'s Source section with a third recurrence of the same violation (no rule-text change). No new rule/skill/agent file. Verify: `docs/notes/PENDING_NOTES.md` has an entry about the stale Template Version footer. |
| v1.2.91 | 2026-07-05 | Template v2.49.39 — Knowledge MCP v3.4.1: 6 default topic cards re-authored to action-triggered `when_to_use`/`description` + clobber-safe refresh migration (`_migrate_reauthor_default_cards_v1`). No new rule/skill/agent file. Verify: `GET /cards` on an existing DB shows the new "BEFORE …" `when_to_use` text. |
| v1.2.90 | 2026-07-05 | Template v2.49.38 — TM concise-pair backfill: 20 new companion files in `docs/teachable-moments/` for TM #57, #68, #70–#85, #97, #98 (full articles already existed and were already indexed in `docs/articles/INDEX.md`; only the concise companion was missing). No new rule/skill/agent/instruction file; no `docs/articles/INDEX.md` change (concise files aren't separately indexed). Verify: `docs/teachable-moments/` has a `_CONCISE.md` file for each of the 20 TM numbers above. |
| v1.2.89 | 2026-07-05 | Template v2.49.37 — Git-state injection hook: new tracked, opt-in `.claude/hooks/inject-git-state.ps1` (sibling to `inject-tool-map.ps1`) + `docs/articles/tools/GIT_STATE_BANNER.md` (Best Practices 115→116, Total 218→219). No new rule/skill/agent/instruction file; `.claude/skills/` count stays 12. `.claude/AI_INIT.md` Step 3.6 heading generalized to "Enable Per-User Injection Hooks" with an added git-state pointer — additive, no new checklist count. No `.gitignore` change (hook generates no per-user file), no Copilot mirror (bare hook, `skill_mirror_sync.md` scopes to `.claude/skills/*` only). Verify: `docs/articles/INDEX.md` Best Practices 116 / Total 219; `.claude/hooks/inject-git-state.ps1` exists; spec moved to `docs/specs/archive/` after merge. |
| v1.2.88 | 2026-07-05 | Template v2.49.36 — Tool-routing-map Stage Core implemented: new `.claude/skills/sync-tool-map/SKILL.md` (11→12 skills) + Copilot mirror `.github/skills/sync-tool-map/SKILL.md` + README mapping row; new tracked `.claude/hooks/inject-tool-map.ps1` + `.claude/tool-map.example.json`; new KB article `docs/articles/tools/TOOL_ROUTING_MAP.md` (Best Practices 114→115, Total 217→218); `.gitignore` entry for `.claude/tool-map.local.json`. `.claude/rules/` count stays 27 (feature is framed as `task_assessment.md`'s enforcement mechanism, rule text itself untouched). Spec moved to `docs/specs/archive/` after merge. Same-unit follow-up: `/initialize` gains a read-only tool-map staleness check (new step 6) and the map schema gains a `tool_names` field (full cleartext tool-name set) so the read-only skill can set-diff without recomputing the hash — updated `sync-tool-map` skill + both Copilot mirrors + example map + `TOOL_ROUTING_MAP.md`. Optional opt-in discoverability pointers added to this file (post-update "re-run /sync-tool-map" reminder by the Skills checklist) and to `.claude/AI_INIT.md` Step 3.6 + both `docs/instructions/` init/update docs — no auto-enable, setup stays opt-in. Verify: `.claude/skills/` has 12 directories; `docs/articles/INDEX.md` Best Practices 115 / Total 218; `.claude/skills/initialize/SKILL.md` has a step 6 tool-map check. |
| v1.2.87 | 2026-07-05 | Template v2.49.35 — 1 new spec (`TOOL_ROUTING_MAP_CORE_SPEC.md`, pending) + 1 new KB article (Pattern: Claude Code session recovery via plan files/transcripts) indexed. `.claude/rules/` count stays 27, `.github/instructions/` count stays 39 — no new rule/skill/agent/instruction file. Verify: `docs/articles/INDEX.md` Patterns count is 50 / Total 217; `docs/specs/pending/INDEX.md` has a Medium-priority row for the new spec. |
| v1.2.86 | 2026-07-05 | Template v2.49.34 — 1 new TM article (#104) indexed; `.claude/rules/` count stays 27 (`task_assessment.md` amended in place, no new rule file). `.github/instructions/` count stays 39 (`pre-task-assessment.instructions.md` amended in place). Verify: `docs/articles/INDEX.md` has a row for TM #104. |
| v1.2.85 | 2026-07-05 | Template v2.49.33 — Knowledge MCP v3.4.0: new Benefits tab (dashboard Docs pill, `BENEFITS.md` + `/benefits` route) + doc refresh (`README.md`, `STANDALONE_SETUP.md`, Manual all brought current with the actual 10-tool/Staging-tab inventory). No new rule/skill/agent/instruction file — no other changes needed in this file. Verify: dashboard Docs tab shows 5 pills including Benefits; Manual has a new Section 7d. |
| v1.2.84 | 2026-07-05 | Template v2.49.32 — 1 new TM article (#103) indexed; `.claude/rules/` count stays 27 (`task_assessment.md` amended in place, no new rule file). `.github/instructions/` count stays 39 (`pre-task-assessment.instructions.md` amended in place, already existed). Verify: `docs/articles/INDEX.md` has a row for TM #103. |
| v1.2.83 | 2026-07-05 | Template v2.49.31 — 3 new TM articles (#100/#101/#102) indexed; `.claude/rules/` count stays 27 (both `list_pending_work.md` and `no_fabrication.md` amended in place, no new rule file). `.github/instructions/` count 38→39 (new `list-pending-work.instructions.md` — this rule never had a mirror before). Verify: `grep -c "^applyTo" .github/instructions/*.md` style file count is 39; `docs/articles/INDEX.md` has rows for TM #100/#101/#102. |
| v1.2.82 | 2026-07-05 | Template v2.49.30 — Reviewed and verified; no changes needed in this file (`branch_before_edit.md` content changed but rule count stays 27 — fix was a post-merge-cleanup trigger scenario added to existing rule text, not a new rule file). |
| v1.2.81 | 2026-07-04 | Template v2.49.29 — Knowledge MCP v3.3.0: new `propose_article` MCP tool + Staging review/confirm dashboard tab. No new rule/skill/agent file added — no other changes needed in this file. Verify: `knowledge-mcp-server/pyproject.toml` version `3.3.0`; `propose_article` appears in the MCP tool list (or the dashboard's Built-in Tools toggle) after restarting the server. |
| v1.2.80 | 2026-07-04 | Template v2.49.28 — Reviewed and verified; no changes needed in this file (fix was in `docs/instructions/AI_UPDATE.md` Execution Checklist counts: Step 5e 6→11, Step 5f 27→38). |
| v1.2.79 | 2026-07-04 | Template v2.49.27 — this file's own Structure Verification section audited and fixed: rules 15→27 (12 missing names added), skills 6→11 (5 missing names added), 2 agent effort values corrected, AL detection step reference fixed, mcp_tools row count fixed to 5 (post-v2.49.26 collapse, already merged), superseded ToolSearch/stub/bullet claims reconciled. |
| v1.2.78 | 2026-07-04 | Template v2.49.26 — knowledge-local/knowledge MCP routing duplication (4 files) collapsed to one capability-level line/row each; concrete endpoints moved to new `docs/instructions/AI_INIT.md §Knowledge MCP Server Endpoints` section. New Root files checklist item added (recommendation-only, ask downstream user first). |
| v1.2.77 | 2026-07-04 | Template v2.49.25 — remaining stale counts in AI_INIT.md's Step 5 checklist fixed: skills 6→11 (directories + "expect N SKILL.md" comment); summary line "9 agents, 15 rules, 6 skills" → "9 agents, 27 rules, 11 skills". No Copilot-side mirror needed — checklist doesn't exist there. |
| v1.2.76 | 2026-07-04 | Template v2.49.24 — new `skill_mirror_sync.md` rule (26th→27th) + Copilot mirror: every `.claude/skills/` change must check/update its Copilot equivalent in the same commit; stale rules-count checklist in AI_INIT.md fixed. |
| v1.2.75 | 2026-07-04 | Template v2.49.23 — `/clarify` empty `allowed-tools:` fixed (broke Copilot parsing); missing Copilot mirror added (`.github/skills/clarify/`), closing a gap `focus-mode.instructions.md` already depended on. |
| v1.2.74 | 2026-07-04 | Template v2.49.22 — Copilot `session-startup.prompt.md`/`session-shutdown.prompt.md` get an additive notes-parity mirror (pending-notes read + light housekeeping check), matching Claude's `/initialize` + `/shutdown`. |
| v1.2.73 | 2026-07-04 | Template v2.49.21 — `/initialize` pending-notes wording made generic (was only naming 2 of 6 `/note` tags). |
| v1.2.72 | 2026-07-04 | Template v2.49.20 — `.github/prompts/housekeeping.prompt.md` Copilot mirror gets the Step 3a stale-notes audit that was missing since v2.49.17. |
| v1.2.71 | 2026-07-04 | Template v2.49.19 — pre-merge review fixes: `/initialize` stale step cross-references corrected; `/housekeeping` + `/shutdown` stale-notes tag match broadened to full `/note` label vocabulary. |
| v1.2.70 | 2026-07-04 | Template v2.49.18 — markdown lint formatting fix in 4 KB articles (list numbering, table alignment, blank lines); no content changes. |
| v1.2.69 | 2026-07-04 | Template v2.49.17 — housekeeping health check moved from `/initialize` to `/housekeeping` (stale notes audit) and `/shutdown` (light check); `/initialize` keeps only the pending-notes read. |
| v1.2.68 | 2026-07-04 | Template v2.49.16 — `/initialize` skill: added pending-notes read step. |
| v1.2.67 | 2026-07-02 | Template v2.49.15 — new Pattern article: AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md (Layers A/B/C decision framework). |
| v1.2.66 | 2026-07-02 | Template v2.49.14 — no_fabrication rule (25th rule); Copilot mirror; guardrail row in AI_INIT + AI_UPDATE; §3a Serena active-project pointer. |
| v1.2.65 | 2026-07-02 | Template v2.49.13 — Review fixes: §Fallback renamed; sequentialthinking hyphen fixed; serena key placeholder; tree count 15→24; §3a inline server names removed; Copilot mirror offline fallback added. |
| v1.2.64 | 2026-07-02 | Template v2.49.12 — Review fixes: Serena key corrected; fallback wording fixed; duplicate guardrail removed; Copilot mirror .claude/ reference removed. |
| v1.2.63 | 2026-07-02 | Template v2.49.11 — MCP routing table fixed; AI_INIT.md awareness section added; CLAUDE.md inline MCP note; Copilot mirrors updated. |
| v1.2.62 | 2026-07-02 | Template v2.49.10 — review_findings_capture rule + Copilot mirror; TM #99 (deferred findings not captured). |
| v1.2.61 | 2026-07-02 | Template v2.49.9 — TM #98 article format fix: YAML frontmatter → inline header fields; section separators added. |
| v1.2.60 | 2026-07-02 | Template v2.49.8 — two new AL KB articles: BCPT performance toolkit guide and SQL bulk insert optimization. |
| v1.2.59 | 2026-06-30 | Template v2.49.7 — /housekeeping skill: session log compaction step (keep 5 most recent, archive the rest). |
| v1.2.58 | 2026-06-29 | Template v2.49.6 — TM #98: wrong-arg TypeError hidden by bare except in worker loop. |
| v1.2.57 | 2026-06-29 | Template v2.49.5 — Phase 3: replace 11 bare except/pass blocks with proper logging in server.py/indexer.py. |
| v1.2.56 | 2026-06-29 | Template v2.49.4 — fix Smart Reformat All undefined _QUALITY_THRESHOLD (NameError → DB not ready); move status message below toolbar. |
| v1.2.55 | 2026-06-29 | Template v2.49.3 — fix admin token validation on service restart (GET /auth/validate + initAdmin stale-token purge). |
| v1.2.54 | 2026-06-28 | Reviewed and verified for template v2.49.2. |
| v1.2.53 | 2026-06-28 | Reviewed and verified for template v2.49.1. |
| v1.2.52 | 2026-06-28 | Reviewed and verified for template v2.49.0. |
| v1.2.51 | 2026-06-28 | Template v2.48.0 — focus_mode rule + /clarify skill + Copilot mirror: mid-task interruption handling. Reviewed and verified for template v2.48.0. |
| v1.2.50 | 2026-06-28 | Template v2.47.3 — TM #97 (session summary does not bypass MCP gate); task_assessment rule tightened. Reviewed and verified for template v2.47.3. |
| v1.2.49 | 2026-06-28 | Template v2.47.2 — TM #04 concise pair added. Reviewed and verified for template v2.47.2. |
| v1.2.48 | 2026-06-28 | Template v2.47.1 — AL ApplicationArea property guide + extending application areas pattern; INDEX 206→208. Reviewed and verified for template v2.47.1. |
| v1.2.47 | 2026-06-28 | Template v2.47.0 — Skill sync: 4 new GitHub Copilot skills + debug-workflow-failures for Claude; README mapping table; housekeeping prompt updated. Reviewed and verified for template v2.47.0. |
| v1.2.46 | 2026-06-28 | Template v2.46.0 — TM #93–96: combined branch workflow, review context drift, no-apology positive framing, AL codebase-first pattern. Reviewed and verified for template v2.46.0. |
| v1.2.45 | 2026-06-28 | Template v2.45.0 — 9 AL design pattern articles (alguidelines.dev). Reviewed and verified for template v2.45.0. |
| v1.2.44 | 2026-06-28 | Template v2.44.6 — AL MCP articles genericized; wrong TM #64 removed; AL_LSP non-functional tool warnings + troubleshooting fixes; SESSION_LOG PAUSED marker closed. Reviewed and verified for template v2.44.6. |
| v1.2.43 | 2026-06-28 | Template v2.44.5 — TM #04/11/13 Source sections added; AL_LSP Troubleshooting split into two sections (chunk_too_large fix). Reviewed and verified for template v2.44.5. |
| v1.2.42 | 2026-06-28 | Template v2.44.4 — Dashboard quality fixes: TM #04/11/13 metadata + INDEX registration; AL_LSP/DOCKER doc type corrections + code block language tags; GITHUB_COPILOT artifact section removed. Reviewed and verified for template v2.44.4. |
| v1.2.41 | 2026-06-28 | Template v2.44.3 — TM #86 broken cross-reference fixed; BC_TEST_ISOLATION Pattern 4 added. Reviewed and verified for template v2.44.3. |
| v1.2.40 | 2026-06-28 | Template v2.44.2 — TM quality audit: Doc Type/Source fixes for TM #90/91/92; project identifiers generalized in TM #86/88/89/91; TM_86/87 concise pairs created; metadata added to all concise pairs. Reviewed and verified for template v2.44.2. |
| v1.2.39 | 2026-06-28 | Template v2.44.1 — changelog_version_update rule: added Copilot mirror + pointer line. Reviewed and verified for template v2.44.1. |
| v1.2.38 | 2026-06-27 | Template v2.44.0 — TM #88/#89 concise pairs + changelog_version_update rule + manual-writer admin setup requirement + directory cleanup. Reviewed and verified for template v2.44.0. |
| v1.2.37 | 2026-06-27 | Template v2.43.0 — TM #92 + /process-article skill + list_pending_work rule + TM_90/91/92 concise pairs. Reviewed and verified for template v2.43.0. |
| v1.2.36 | 2026-06-27 | Template v2.42.0 — TM #90 + TM #91 + housekeeping skill Step 6 squash-merge detection supplement. Reviewed and verified for template v2.42.0. |
| v1.2.35 | 2026-06-27 | Template v2.41.0 — Knowledge MCP v3.2.0 post-merge fixes + quality issue code filter. Reviewed and verified for template v2.41.0. |
| v1.2.34 | 2026-06-27 | Template v2.40.0 — Knowledge MCP v3.2.0 (Analytics overhaul: per-tool tracking, coverage gaps, dead zone, date range, collapsible sections, CSV export, Suggest Tags); /note skill; .mcp.json guard. Reviewed and verified for template v2.40.0. |
| v1.2.33 | 2026-06-27 | Template v2.39.0 — `/housekeeping` skill + Copilot mirror + CLAUDE.md entry. Reviewed and verified for template v2.39.0. |
| v1.2.32 | 2026-06-27 | Template v2.38.0 — Knowledge MCP v3.1.0: 3 new MCP tools + contextual expansion + sqlite3.Row fix; shutdown skill expanded with post-impl checklist; Copilot mirror sync. Reviewed and verified for template v2.38.0. |
| v1.2.31 | 2026-06-27 | Template v2.37.0 — BC test isolation pattern + TM #88 + TM #89; 3 new AL knowledge articles (190→193 total). Reviewed and verified for template v2.37.0. |
| v1.2.30 | 2026-06-27 | Template v2.36.0 — TM #87 + `task_assessment.md` addendum: KB lookup and code navigation are complementary; both apply to implementation/design tasks; Copilot mirror updated. |
| v1.2.29 | 2026-06-27 | Template v2.35.0 — `review_mode_selection.md`: implicit/explicit distinction added; "run a reviewer" routes by content, not skill. `CLAUDE.md` `/review` description corrected. |
| v1.2.28 | 2026-06-27 | Template v2.34.0 — TM #86: BC "Duplicate Package ID" unpublish pattern; article format corrected (metadata block, TM number, broken link removed). |
| v1.2.27 | 2026-06-26 | Template v2.33.0 — Session shutdown housekeeping: SESSION_LOG entry for PR #320 added; `docs/specs/pending/INDEX.md` Last Updated corrected to v2.33.0. |
| v1.2.26 | 2026-06-26 | Template v2.32.0 — SESSION_LOG 4 missing entries backfilled; TM #85 (stale plan re-execution risk); pending INDEX date corrected. |
| v1.2.25 | 2026-06-26 | Template v2.31.0 — Two new KB articles: AL LSP MCP Server complete reference + BC Docker publish guide; TM #83 formatting fix. |
| v1.2.24 | 2026-06-26 | Template v2.30.0 — TM #84 + `review_mode_selection.md` (19th rule) + Copilot mirror; CLAUDE.md `/review` pointer; copilot-instructions.md guardrail #23. |
| v1.2.23 | 2026-06-26 | Template v2.29.0 — TM #57 fixed and indexed: wrapper count Four→Five, Root Cause strengthened, legacy file retired; TM #57 added to articles INDEX. |
| v1.2.22 | 2026-06-26 | Template v2.28.0 — Dedicated rule file pattern: TM #83 + `dedicated_rule_vs_amend.md` + Copilot mirror. |
| v1.2.21 | 2026-06-26 | Template v2.27.0 — Dead version gate fix. All `.github/AI_INIT.md` / `.github/AI_UPDATE.md` references corrected to `docs/instructions/`; shutdown SKILL.md and Copilot shutdown prompt gate exception rule also fixed. |
| v1.2.20 | 2026-06-26 | Template v2.26.0 — Dedicated AL/BC Serena rule: new `al_bc_serena.md` + `al-bc-serena.instructions.md`; pointer line in `SERENA_VS_EXPLORE_INVESTIGATION_PATTERN.md`. Reviewed and verified for template v2.26.0. |
| v1.2.19 | 2026-06-25 | Template v2.25.0 — Cross-repo guard: new `cross_repo_guard.md` + `cross-repo-guard.instructions.md` (guardrail #22); `CLAUDE.md §Cross-Repo Guard` added; escape-hatch "fully specified with exact code" removed from `pre-task-assessment.instructions.md` and `copilot-instructions.md`. TM #82. |
| v1.2.18 | 2026-06-25 | Template v2.24.0 — MCP tool selection rule replaced. KB-First loop (mcp_tools.md §KB-First Response Loop) and CLAUDE.md §Knowledge-First Response Protocol REMOVED. New agnostic check in task_assessment.md. mcp_tools.md retains KB guardrail + Serena check + fallback. TM #81. |
| v1.2.17 | 2026-06-25 | Template v2.23.0 — Reviewed and verified. KB article count 187→181 (6 articles removed). |
| v1.2.16 | 2026-06-24 | Template v2.22.0 — pre-task assessment gate: `.claude/rules/task_assessment.md` (15th rule); six new `.github/instructions/` files (guardrails #17–#21, #23); `CLAUDE.md` enforcement gate reference; `plan_quality_gate.md` Relationship to Task Assessment section; TM #79 and TM #80. |
| v1.2.15 | 2026-06-24 | Template v2.20.0 — `discussion` skill added to skills checklist (5→6); two new always-on rules: `branch_before_edit.md` and `violation_response.md`; AI_UPDATE.md rules checklist corrected from 9→14 (checklist was stale; AI_INIT.md was already at 12); agent checklist corrected 7→9 (article-auditor, article-writer missing); TM #78. |
| v1.2.14 | 2026-06-23 | Template v2.19.0 — PR merge approval rule. New `.claude/rules/pr_merge_approval.md`; item 18 added to `copilot-instructions.md §Reliability Guardrails`. Serena active-project verification note added to `mcp_tools.md`. |
| v1.2.13 | 2026-06-16 | Template v2.18.0 — Default Work Mode meta-rule: MCP tools first → agents second → inline last. New `## Default Work Mode` section in CLAUDE.md; preamble + step 5 updated in `mcp_tools.md`; delegation framing flipped in `copilot-instructions.md`. |
| v1.2.12 | 2026-06-16 | Template v2.17.0 — KB-first response SOP: `search_knowledge` → fallback → `sequentialthinking` → agent delegation; max-3-lookup guardrail. Canonical in `mcp_tools.md §KB-First Response Loop`; stubs in CLAUDE.md and copilot-instructions §3a. CLAUDE.md meta-rule updated to permit behavioral SOP exceptions. |
| v1.2.11 | 2026-06-15 | Template v2.15.3 — article quality post-audit (PRs #272-273): article-auditor + article-writer agents added; recheck_all.py in knowledge-mcp-server/; 31 articles fixed, VERIFICATION_CHECKLIST.md deleted; doc type labels corrected (How-To Guide → Guide). |
| v1.2.10 | 2026-06-14 | Template v2.15.1 — KB articles moved to docs/articles/ subdirs (al/, csharp/, maui/, agents/); INDEX 280→147; KNOWLEDGE_MCP_SERVER.md merged; developer-agent AL rules (ALCops + al_run_tests). |
| v1.2.9 | 2026-06-14 | Template v2.15.0 — KB-driven MCP discovery: stripped ToolSearch load blocks from mcp_tools.md/copilot-instructions §3a-3c/agent files; added KNOWLEDGE_MCP_SERVER.md (missing article); KB articles are now the single source of truth for MCP routing. |
| v1.2.8 | 2026-06-14 | Template v2.14.1 — post-test doc fixes: mcp_tools.md AL LSP entry, INDEX.md count corrected (279→280), troubleshooting rows, §3c capability notes, developer-agent AL LSP bullet. |
| v1.2.7 | 2026-06-14 | Template v2.14.0 — added migration checklist items for AL LSP MCP server, agent Bash tool fix, and copilot-instructions §3c. |
| v1.2.6 | 2026-06-14 | Template v2.13.0 — added migration checklist items for agent files and copilot-instructions §3b (AL MCP wiring). |
| v1.2.5 | 2026-06-14 | Reviewed and verified for template v2.12.0. AL Language Server MCP documented — verify mcp_tools.md contains `al-language-server` row and ToolSearch load line. |
| v1.2.4 | 2026-06-07 | Added Required MCP Pre-flight Tools section (Sequential, Knowledge, Serena mandate) + mcp_tools.md verification step. |
| v1.2.3 | 2026-06-02 | Reviewed and verified for template v2.10.1. |
| v1.2.2 | 2026-05-31 | Reviewed and verified for template v2.7.8. |
| v1.2.1 | 2026-05-31 | Reviewed and verified for template v2.7.8. No prompt changes. |
| v1.2.0 | 2026-05-28 | Added Step 6 check for `statusLine.command` shape on Windows (forward slashes, `powershell` not `pwsh`) — catches drift that causes silent status-bar failure. |
| v1.1.0 | 2026-05-27 | Fixed @import path format, corrected rules frontmatter field (globs not paths), added memory check, error recovery, concrete verification commands, settings.json deep validation. |
| v1.0.0 | 2026-05-27 | Initial Claude Code update prompt with structure verification, changelog delta detection, and sync workflow. |

> **Important:** This changelog tracks the **Claude Code update prompt file** itself.
> The overall template release version is tracked in `TEMPLATE_CHANGELOG.md`.

> **How to use**: In Claude Code, run:
> ```
> Read .claude/AI_UPDATE.md and update this project's Claude Code setup.
> ```
>
> Claude will check for template updates, verify structure integrity, sync any
> new agents or rules, and report what changed.

## Prerequisites

- Project must already have been initialized (`.claude/AI_INIT.md` was run)
- `CLAUDE.md` should not contain unresolved `{{PLACEHOLDER}}` tokens

---

---

> ### ⚠️ Behavioral Change — v2.24.0 (June 2026)
>
> **The KB-First Response Loop has been replaced.** Three previous attempts to enforce MCP-first behavior (TM #73, #75, #79) all failed because they relied on text instructions that didn't intercept the default behavior of reaching for Grep/Read immediately.
>
> **Root cause**: Inline tools (Grep, Read, Glob) have zero friction. Specialized tools (Serena, search_knowledge, sequentialthinking) required a conscious choice that never got made because no rule intercepted that moment.
>
> **New approach (v2.24.0)**: At task start, scan the available specialized tools, read their descriptions, and try the one that fits before reaching for inline tools. This is tool-agnostic — when new MCPs are added, their descriptions tell you when to use them. No rule update needed.
>
> **What was removed**: `mcp_tools.md §KB-First Response Loop` and `CLAUDE.md §Knowledge-First Response Protocol`. Both are gone. Do not add them back.
>
> **Canonical gate**: `.claude/rules/task_assessment.md §Trigger 1`. See **TM #81** for the full diagnosis.
>
> **Migration checklist for v2.24.0**:
> - [ ] `CLAUDE.md` — `## Default Work Mode` is one sentence + enforcement gate reference (no multi-step loop)
> - [ ] `CLAUDE.md` — `## Knowledge-First Response Protocol` section does NOT exist
> - [ ] `.claude/rules/mcp_tools.md` — does NOT contain `§KB-First Response Loop`; DOES contain `§KB Lookup Guardrail`
> - [ ] `.claude/rules/task_assessment.md` — Trigger 1 is tool-agnostic (scan descriptions, no specific tool names)
> - [ ] `.github/instructions/pre-task-assessment.instructions.md` — updated to match task_assessment.md
> - [ ] `.github/copilot-instructions.md §3a` — KB-First loop replaced with agnostic scan-descriptions rule; no dead anchor to `mcp_tools.md §KB-First Response Loop`

---

## Required MCP Pre-flight Tools (Operational Mandate)

Before any non-trivial action, check available specialized tools and try the best fit first. The table below shows the most common tools — the full gate is in `task_assessment.md`.

| Tool | When to use | Purpose |
|------|------------|---------|
| `search_knowledge` | Before forming a response on any unfamiliar topic | Pre-flight KB check — confirms whether the KB has coverage |
| `sequentialthinking` | Before any multi-file change, spec, or implementation | Forces structured planning before acting |
| Serena (`find_symbol`, `get_symbols_overview`) | For code navigation and edits | Preferred over Grep/Read on source code |

If the knowledge MCP server is not running, fall back to `docs/CONTENT_MAP.md` and `docs/articles/INDEX.md`. Task-start gate: `.claude/rules/task_assessment.md`. KB guardrail: `.claude/rules/mcp_tools.md §KB Lookup Guardrail`.

Also verify during update: `.claude/rules/task_assessment.md` exists and is non-empty. If missing, report it — this file is the authoritative source for task-start tool selection.

---

## Claude Code Update Task

You are updating the Claude Code configuration for a project that uses the **New-Project-Template**.
Work through the steps below in order. Do the actual work — do not just describe what you would do.

**Error Recovery Rule**: After each step, verify it succeeded. If verification fails, report what went wrong and retry once. If it fails again, ask the user for guidance before proceeding.

---

## 🔐 Guardrails

| Guardrail | Pass Condition |
|-----------|----------------|
| Version Tag Valid | Both `CLAUDE_INIT` and `CLAUDE_UPDATE` version tags parse correctly |
| Structure Intact | All expected `.claude/` files still exist after update |
| No Placeholder Regression | No new `{{PLACEHOLDER}}` tokens introduced in CLAUDE.md |
| Changelog Delta Applied | Any new `.claude/`-related migration checklist items are verified |
| Settings Valid | `settings.json` is valid JSON with model alias (not pinned version) |
| `.mcp.json` Guard | `.mcp.json` is **read-only during update** — validate it but do NOT modify it without explicit user confirmation; it is project-scoped (checked in) and changes affect all contributors |
| No Fabrication | No file path, function name, endpoint, or package name cited without first verifying via Read, Glob, Grep, or a symbol tool. Uncertainty → state "unverified" before citing. |

---

## Step 1: Version & Delta Detection

1. **Read current versions**:
   - `.claude/AI_INIT.md` → extract `VERSION_TAG`
   - `.claude/AI_UPDATE.md` → extract `VERSION_TAG`
   - `TEMPLATE_CHANGELOG.md` → find latest version with `.claude/` changes

2. **Detect template version delta**:
   - Read `.github/copilot-instructions.md` footer for `**Template Version**:`
   - Compare with latest entry in `TEMPLATE_CHANGELOG.md`
   - If newer version exists with `.claude/`-related migration checklist → proceed to Step 2

3. **If no delta detected**: Skip to Step 3 (structure verification).

---

## Step 2: Apply Changelog Delta

For each new version in `TEMPLATE_CHANGELOG.md` that has a **Migration Checklist** with `.claude/` items:

1. Read the migration checklist items
2. Verify each item against current file state
3. If items are NOT met (missing files, outdated frontmatter, etc.):
   - Report what's missing
   - Apply fixes (create missing files, update frontmatter, etc.)
4. Check off each verified item

**If creating new agent files**, use this format:
```yaml
---
name: "Agent Name"
description: "Purpose"
model: sonnet
tools: [Read, Write, Edit, Bash, Glob, Grep]
permissionMode: default
maxTurns: 200
effort: high
color: blue
memory: project
---
```

---

## Step 3: Structure Verification

Verify the complete `.claude/` structure using concrete checks.

> **Note**: Bash commands below work in Claude Code's built-in shell, Git Bash on Windows, or native Linux/macOS terminals. Use `python3` instead of `python` if your system requires it.

### Settings
```bash
# Verify settings.json exists and is valid (use python3 if python unavailable)
python -c "import json; d=json.load(open('.claude/settings.json')); assert 'permissions' in d; print('✅ valid')"
```
- [ ] Has `$schema` key
- [ ] Has `permissions.allow` and `permissions.deny` arrays
- [ ] `model` value is an alias (`sonnet`, `opus`, `haiku`) NOT a pinned version (e.g., NOT `claude-sonnet-4-6`)
- [ ] No secrets or tokens in the file

### Agents (expect 9)

```bash
# Count and list agents
ls .claude/agents/*.md | wc -l   # expect 9
```

Each agent MUST have these frontmatter fields:
- `name`, `description`, `model`, `tools`, `permissionMode`, `maxTurns`, `effort`, `color`, `memory`

Verify all have `memory: project`:
```bash
grep -L "memory:" .claude/agents/*.md   # expect empty (all should have it)
```

Files to check:
- [ ] `developer.md` — `permissionMode: default`, `effort: high`
- [ ] `reviewer.md` — `permissionMode: plan`, `effort: high`
- [ ] `spec-writer.md` — `permissionMode: default`, `effort: high`
- [ ] `localization.md` — `permissionMode: default`, `effort: medium`
- [ ] `manual-writer.md` — `permissionMode: default`, `effort: medium`
- [ ] `workflow.md` — `permissionMode: default`, `effort: high`
- [ ] `researcher.md` — `model: sonnet`, `permissionMode: plan`, `effort: medium`
- [ ] `article-auditor.md` — `permissionMode: plan`, `effort: high`
- [ ] `article-writer.md` — `permissionMode: default`, `effort: high`

### Rules (expect 27; always-on rules have no globs by design)

```bash
ls .claude/rules/*.md | wc -l   # expect 27
grep -L "globs:" .claude/rules/*.md   # always-on rules (no globs, 23 total): agent_handoff, al_bc_serena, branch_before_edit, changelog_version_update, check_codebase_before_al_pattern, combined_branch_workflow, compaction_stop, cross_repo_guard, dedicated_rule_vs_amend, discussion_first, focus_mode, list_pending_work, mcp_tools, no_apology, no_fabrication, plan_quality_gate, pr_merge_approval, review_findings_capture, review_mode_selection, skill_mirror_sync, task_assessment, tool_retry, violation_response
```

- [ ] `agent_handoff.md` — no globs (always-on behavioral rule)
- [ ] `al_bc_serena.md` — no globs (always-on: AL/BC symbol lookup via Serena MCP)
- [ ] `branch_before_edit.md` — no globs (always-on: create branch before any Edit/Write on main)
- [ ] `changelog_version_update.md` — no globs (always-on: changelog + version bump same commit)
- [ ] `check_codebase_before_al_pattern.md` — no globs (always-on: check codebase before AL pattern)
- [ ] `combined_branch_workflow.md` — no globs (always-on: combined branch workflow)
- [ ] `compaction_stop.md` — no globs (always-on behavioral rule)
- [ ] `cross_repo_guard.md` — no globs (always-on: cross-repo path guard)
- [ ] `dedicated_rule_vs_amend.md` — no globs (always-on: dedicated rule file vs. amend)
- [ ] `discussion_first.md` — no globs (always-on behavioral rule)
- [ ] `documentation.md` — globs target doc files
- [ ] `focus_mode.md` — no globs (always-on: mid-task interruption handling)
- [ ] `list_pending_work.md` — no globs (always-on: list pending work, don't ask "what's next")
- [ ] `mcp_tools.md` — no globs (always-on pre-work rule)
- [ ] `no_apology.md` — no globs (always-on behavioral rule)
- [ ] `no_fabrication.md` — no globs (always-on: verify before citing files/functions/endpoints)
- [ ] `plan_quality_gate.md` — no globs (always-on behavioral rule)
- [ ] `pr_merge_approval.md` — no globs (always-on behavioral rule)
- [ ] `review_findings_capture.md` — no globs (always-on: unfixed review findings must be captured)
- [ ] `review_mode_selection.md` — no globs (always-on: inline vs workflow review routing)
- [ ] `security.md` — globs target source code
- [ ] `skill_mirror_sync.md` — no globs (always-on: Claude↔Copilot skill mirror sync)
- [ ] `specification.md` — globs target spec files
- [ ] `task_assessment.md` — no globs (always-on: scan tool descriptions before any non-trivial task)
- [ ] `testing.md` — globs target test files
- [ ] `tool_retry.md` — no globs (always-on behavioral rule)
- [ ] `violation_response.md` — no globs (always-on: root cause analysis required on any violation)

### Skills (expect 12 directories, each with SKILL.md)

```bash
find .claude/skills -name "SKILL.md" | wc -l   # expect 12
```

- [ ] `initialize/SKILL.md`
- [ ] `shutdown/SKILL.md`
- [ ] `review/SKILL.md`
- [ ] `create-spec/SKILL.md`
- [ ] `pre-commit/SKILL.md`
- [ ] `discussion/SKILL.md`
- [ ] `note/SKILL.md`
- [ ] `process-article/SKILL.md`
- [ ] `debug-workflow-failures/SKILL.md`
- [ ] `clarify/SKILL.md`
- [ ] `housekeeping/SKILL.md`
- [ ] `sync-tool-map/SKILL.md`

> **Optional post-update reminder — tool-routing map.** If this project uses the opt-in
> tool-routing-map feature (i.e. `.claude/tool-map.local.json` exists and a `UserPromptSubmit`
> hook is registered in `.claude/settings.local.json`), a template update may have changed the
> available toolset. Remind the user to re-run `/sync-tool-map` to refresh the map. If no local
> map exists, the feature isn't enabled here — say nothing. Setup/enable details:
> `docs/articles/tools/TOOL_ROUTING_MAP.md`.

### Root files
```bash
grep -c '{{' CLAUDE.md                           # expect 0
python -c "import json; json.load(open('.mcp.json')); print('✅')"   # valid JSON
```
- [ ] `CLAUDE.md` — no `{{PLACEHOLDER}}` tokens
- [ ] `.mcp.json` — valid JSON, has `sequential-thinking` entry
- [ ] `.mcp.json` — if `knowledge-mcp-server/` directory exists, also has `knowledge` entry (`http://127.0.0.1:9130/mcp`); if missing, **do NOT auto-add** — `.mcp.json` is project-scoped (checked into source control) and affects all contributors; notify the user and ask before modifying it
- [ ] `.claude/rules/mcp_tools.md` — contains `al-language-server` row in the Available MCPs table (added in template v2.12.0; the "ToolSearch load line" part of this item was removed in v2.15.0 — see that item below — do not expect one)
- [ ] `.github/copilot-instructions.md` — contains `### 3b. AL Language Server MCP` section after §3a (added in template v2.13.0)
- [ ] `.github/agents/developer-agent.md` — MCP section has AL Language Server MCP bullet (added in template v2.13.0; superseded in v2.15.0 — see that item below, now a single discovery paragraph, not a per-tool bullet)
- [ ] `.github/agents/reviewer-agent.md` — MCP section has AL Language Server MCP bullet (added in template v2.13.0; superseded in v2.15.0 — see that item below, now a single discovery paragraph, not a per-tool bullet)
- [ ] `.github/agents/localization-agent.md` — MCP section has both Knowledge MCP bullet AND AL Language Server MCP bullet (added in template v2.13.0)
- [ ] `.github/agents/spec-writer-agent.md` — MCP section has AL Language Server MCP bullet (added in template v2.13.0)
- [ ] `.claude/AI_INIT.md` — Step 4 contains AL MCP detection block (added in template v2.13.0; corrected from an earlier mislabeled "Step 2" — Step 2 is CLAUDE.md placeholder population, no AL content)
- [ ] `al-lsp-mcp-server/` — directory present with `server.py`, `pyproject.toml`, `install.ps1`, `start.ps1` (added in template v2.14.0)
- [ ] `.gitignore` — contains `al-lsp-mcp-server/.venv/` (added in template v2.14.0)
- [ ] `.claude/agents/spec-writer.md` — `tools:` list includes `Bash` (added in template v2.14.0)
- [ ] `.claude/agents/localization.md` — `tools:` list includes `Bash` (added in template v2.14.0)
- [ ] `.claude/agents/manual-writer.md` — `tools:` list includes `Bash` (added in template v2.14.0)
- [ ] `docs/articles/tools/AL_LSP_MCP_SERVER.md` — new KB article present (added in template v2.14.0)
- [ ] `docs/CONTENT_MAP.md` — AL LSP MCP Server entry in Tools section (added in template v2.14.0)
- [ ] `.claude/AI_INIT.md` — Step 4 contains AL LSP MCP detection block (added in template v2.14.0)
- [ ] `.github/copilot-instructions.md` — contains `### 3c. AL LSP MCP Server` section (added in template v2.14.0)
- [ ] `.claude/rules/mcp_tools.md` — has `al-lsp` row in Available MCPs table (added in template v2.14.1; the "ToolSearch load line" part of this item was removed in v2.15.0 — see that item below — do not expect one)
- [ ] `docs/articles/tools/AL_LSP_MCP_SERVER.md` — troubleshooting table has rows for completion timing (~30–60 s) and disabled providers (`typeHierarchyProvider`/`inlayHintProvider`) (added in template v2.14.1)
- [ ] `.github/copilot-instructions.md` — §3c has capability notes block after the §3b/§3c comparison table (added in template v2.14.1)
- [ ] `.github/agents/developer-agent.md` — MCP section has AL LSP MCP bullet (added in template v2.14.1)
- [ ] `.claude/rules/mcp_tools.md` — does NOT contain ToolSearch load command blocks; has Available MCPs table with 5 rows (`knowledge`, `sequential-thinking`, `serena`, `al-language-server`, `al-lsp`) + KB discovery rule (added in template v2.15.0; row count updated in v2.49.26 — the `knowledge-local`/`knowledge` rows collapsed into one `knowledge` row).
- [ ] `.github/copilot-instructions.md` §3b/§3c — each section is a short stub (~5–8 lines) pointing to its KB article (added in template v2.15.0). §3a is longer (~17-18 lines) — it carries a RULE block, response-wide guardrail, task-start gate reference, and a Grep/Glob caveat, not just a KB-article pointer; do not expect §3a to match the "short stub" shape.
- [ ] `.github/agents/developer-agent.md` — MCP section is a single discovery paragraph, not per-tool bullets (added in template v2.15.0)
- [ ] `.github/agents/reviewer-agent.md` — same (added in template v2.15.0)
- [ ] `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` — file exists with ToolSearch load line in `## Session startup` section (added in template v2.15.0)
- [ ] `docs/instructions/AI_INIT.md` — contains `§Knowledge MCP Server Endpoints` section after Step 4e (added in template v2.49.26; recommendation-only migration item, see `TEMPLATE_CHANGELOG.md` Migration Checklist (v2.49.26) before applying the `knowledge-local`/`knowledge` collapse to a downstream project)

---

## Step 4: Sync Check

### Agent ↔ Source Sync

Verify that `.claude/agents/` `@import` references are still valid:

```bash
# Extract @import targets and verify they exist
grep -h "^@" .claude/agents/*.md | while read line; do
  target="${line#@}"
  # @import paths resolve RELATIVE TO THE FILE, not the workspace root
  # From .claude/agents/, path ../../.github/agents/X resolves to .github/agents/X
  resolved=".github/agents/$(basename "$target")"
  [ -f "$resolved" ] && echo "✅ $resolved" || echo "❌ MISSING: $resolved"
done
```

**Critical path rule**: From `.claude/agents/`, the correct import path format is:
```
@../../.github/agents/{name}-agent.md
```
(Goes up 2 levels from `.claude/agents/` to reach git root, then into `.github/agents/`)

### New Agent Detection

If a new agent was added to `.github/agents/` that has no `.claude/agents/` counterpart:
1. Report the gap
2. Create the missing `.claude/agents/{name}.md` using the hybrid format:
   - Full frontmatter (copy structure from existing agents)
   - Inline condensed prompt (3-5 key responsibilities)
   - `@../../.github/agents/{name}-agent.md` import at the end

### New Rule Detection

If new path-specific instruction files were added to `.github/instructions/` that could benefit from a Claude Code rule:
- Suggest adding a corresponding `.claude/rules/{name}.md` with appropriate `globs:` pattern
- Exception: behavioral/meta rules (like `agent_handoff.md`, `mcp_tools.md`) should have no `globs:` so they are always-on

---

## Step 5: CLAUDE.md Freshness

Check if `CLAUDE.md` content matches current project state:

1. **Compare values**: `## Project Overview` against `.github/copilot-instructions.md` YAML block
2. **Check commands**: `## Quick Commands` against actual build tools (check `package.json`, `Makefile`, `*.csproj`, `pom.xml`, `Cargo.toml`)
3. **Check file locations**: Verify each path in `## Key File Locations` actually exists:
   ```bash
   # For each path in the table, verify it exists
   [ -f ".github/copilot-instructions.md" ] && echo "✅" || echo "❌ missing"
   [ -d ".github/agents/" ] && echo "✅" || echo "❌ missing"
   # ... etc
   ```
4. **If values have drifted** (e.g., framework changed, new features added):
   - Update the relevant CLAUDE.md sections
   - Report what was updated

---

## Step 6: Settings Deep Check

Verify `settings.json` is optimal for the current project:

1. **Model alias check**: Ensure value is `sonnet`, `opus`, or `haiku` (not a version-pinned ID like `claude-sonnet-4-6`)
2. **Allow list relevance**: Check if project's primary tools are covered
   - Read `package.json`, `Makefile`, `*.csproj`, etc. for common commands
   - If a frequently-used tool isn't in allow list, add it
3. **Deny list safety**: Verify dangerous commands are still blocked
4. **Env vars**: Check if any new required env vars should be added (e.g., `PYTHONIOENCODING` for Windows Python projects)
5. **Windows command-string shape** (when running on Windows and `statusLine` or `hooks.*` are configured): verify each `command` value satisfies all three rules below. Drift here causes silent status-bar failure / non-firing hooks with no visible error.

   | Check | Pass condition |
   |-------|----------------|
   | Shell binary | Uses `powershell` (not `pwsh`) — PS 7 often not on Git Bash's PATH |
   | Path separators | Forward slashes only — Git Bash strips `\` as escape chars |
   | PS-script stdin | Script reads via `$input \| Out-String`, not `[Console]::In.ReadToEnd()` |

   If any check fails: report the offending entry and propose the corrected command shape. Full reference: `.github/Agnostic Instructions/CLAUDE_CODE_STATUSLINE_WINDOWS_PATTERN.md`.

---

## Step 7: Report

```markdown
## Claude Code Update Complete

### Template Version
- Current: [version]
- Latest: [version]
- Delta applied: [yes/no/not needed]

### Structure Verification
- Agents: [X]/9 ✅ (all have memory: project)
- Rules: [X]/15 ✅ (always-on: 11 no globs; scoped with globs: 4)
- Skills: [X]/6 ✅
- Settings: ✅ (model: [alias], [N] allow, [N] deny)
- MCP: ✅

### Changes Made
- [List of files modified/created, or "No changes needed — everything current"]

### Sync Status
- Agent @import references: [all valid / gaps found and fixed]
- CLAUDE.md freshness: [current / updated X fields]
- Settings.json: [current / added N commands to allow list]

### Health Score
- [X]/[total] checks passed
- Issues found: [0 or list]

### Next Steps
- [Any recommended actions, or "None — setup is healthy"]
```
