# 🔄 AI Project Update

> **VERSION_TAG:** `AI_UPDATE_v2.3.2`
> **LAST_UPDATED:** `2026-07-07`

## Version Verification (Mandatory Before Running This Prompt)

Follow the version verification procedure in [AI_INIT.md → Version Verification](AI_INIT.md#version-verification-mandatory-before-running-this-prompt), reading both `AI_INIT.md` and `AI_UPDATE.md`.

## Changelog

| Version | Date       | Changes                                                                                                                                                                                                                                                                                                |
| ------- | ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| v2.3.2 | 2026-07-07 | Template v2.49.55 — Fixed 3 KB articles the Knowledge MCP quality gate flagged below threshold, all now 100/A: TM #100/#102 each had a leftover `##`-styled metadata line before their real H1 (removed); TM #109 was missing a `## Fix Applied` section (added). No new rule/skill/agent file. Verify: `GET /quality-articles?below_threshold=true` returns an empty list. |
| v2.3.1 | 2026-07-07 | Template v2.49.54 — `/housekeeping` issued an `Edit` call while on `main` (5th `branch_before_edit.md` violation): its only branch check lived at the commit step, but Step 3a (removing a resolved PENDING_NOTES.md entry) writes files several steps earlier. Fixed by adding an explicit branch-check line right after Step 1 in `.claude/skills/housekeeping/SKILL.md` and `.github/prompts/housekeeping.prompt.md`. `branch_before_edit.md` + mirror backfilled with the 5th occurrence. No new rule/skill/agent file. Verify: `.claude/skills/housekeeping/SKILL.md` has a branch-check line right after Step 1. |
| v2.3.0 | 2026-07-07 | Template v2.49.53 — New TM #109 documenting a background-process markdown corruption (paragraph-splitting + escaped bold, still syntactically valid, still passed the quality gate) caught only by reading a diff's content rather than trusting its stat. No new rule/skill/agent file. Verify: `docs/articles/INDEX.md` shows Other 59/Total 238. |
| v2.2.99 | 2026-07-06 | Template v2.49.52 — Fixed 3 live bugs in this repo's own `.github/hooks/` configs found while reviewing new downstream KB articles: bare relative path in `bash`/`powershell` command fields (silent fail-open no-op on Windows) fixed to explicit invocation; deny mechanism corrected from `exit 1` to `exit 0`+stdout JSON (TM #106); 4 tracked Claude Code hook docs missing `${CLAUDE_PROJECT_DIR}` fixed, plus a false working-directory claim in `DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` corrected (TM #108). Rejected a duplicate TM and resolved a TM #106/#107 numbering collision before integrating. No new rule/skill/agent file. Verify: `docs/articles/INDEX.md` shows Patterns 52/Other 58/Total 237; grep confirms zero remaining bare-path/`exit 1` occurrences. |
| v2.2.98 | 2026-07-06 | Template v2.49.51 — New TM #105 documenting a real fail-open-fix regression found during PR #404's review. Separately, `/shutdown`'s knowledge-capture step caused a 4th `branch_before_edit.md` violation (wrote files directly on `main`) — fixed with an explicit inline branch-check in both `.claude/skills/shutdown/SKILL.md` and `.github/prompts/session-shutdown.prompt.md`, since a rule-text-only fix had already failed 3 prior times. `branch-before-edit.instructions.md` backfilled with the 3rd occurrence it was missing. No new rule/skill/agent file. Verify: `docs/articles/INDEX.md` shows Other 54/Total 232; `python .github/scripts/validate-knowledge-references.py` reports 0 missing. |
| v2.2.97 | 2026-07-06 | Template v2.49.50 — `.github/hooks/` gained `block-main-commits.json` (preToolUse, generic — denies `git commit`/`push` on `main`) and two example hooks shipped inert as `localization-guard.json.example`/`test-existence-check.json.example` (ported from a downstream project; path patterns hardcoded to that project's layout). Fixed 3 real bugs in `check-secrets.{ps1,sh}` discovered during that port: tool-name filter used `("write","edit","create_file")` instead of Copilot's actual `("edit","create")`, deny JSON used `{decision,reason}` instead of the `preToolUse` contract's `{permissionDecision,permissionDecisionReason}`, and `check-secrets.sh`'s `set -euo pipefail` denied every tool call on a missing `python3` instead of failing open. Also fixed a `$repoRoot` off-by-one in the new example `.ps1` scripts via `git rev-parse --show-toplevel`. No new rule/skill/agent file. **Reminder**: the example hooks are inert until you copy `*.json.example` → `.json` and edit the hardcoded path pattern(s) in the corresponding script — see `.github/hooks/README.md`. Verify: `Get-Content .github/hooks/scripts/check-secrets.ps1 | Select-String permissionDecision` shows 2 matches; `bash -n .github/hooks/scripts/check-secrets.sh` parses clean. |
| v2.2.96 | 2026-07-06 | Template v2.49.49 — Knowledge MCP v3.4.2: fixed quality Scan tab Before/After always showing empty/"new" for edited documents. Root cause: `build_index()`'s watchdog re-index deletes and re-inserts each changed file's `documents` row (`AUTOINCREMENT` id), resetting `quality_score` to `NULL` on every edit. Fix: `indexer.py` now captures the old `quality_score` by filepath before the delete and restores it after the insert, matching the existing `doc_hits` filepath-relink idiom already in the same function. Documented trade-off: the startup self-heal thread (`_quality_scan_unscored`) no longer auto-catches edited docs on restart. A sibling `verified_date`-reset bug was found and deliberately deferred as a follow-up candidate. No new rule/skill/agent file. Verify: edit a previously-scored article, wait ~5s, confirm `quality_score` is preserved (not NULL) in the DB, then confirm Scan All shows a real Before value instead of "new." |
| v2.2.95 | 2026-07-06 | Template v2.49.48 — Fixed the 13 KB articles the Knowledge MCP quality gate flagged below its 100-point threshold: mdformat GFM pass (12 articles); restructured TM #100/#102/#103/#104's non-standard `---`-wrapped metadata header to the established H1-first/bold-metadata/hr convention (the old form parsed as a CommonMark Setext heading, so mdformat collapsed it into one garbled line); added language tags to 3 unlabeled code fences; renamed `CLAUDE_CODE_SESSION_RECOVERY_VIA_PLAN_FILES_AND_TRANSCRIPTS.md`'s `## Use Cases` to `## When to Use`. Also fixed `format_checker.py`'s `unknown_doc_type_label` check, which counted a trailing markdown hard-break backslash as part of the label. No new rule/skill/agent file. Verify: restart the Knowledge MCP server, confirm `GET /quality-summary` shows `below_count: 0`. |
| v2.2.94 | 2026-07-06 | Template v2.49.47 — New opt-in `UserPromptSubmit` hook `inject-knowledge-mcp-health.ps1`: reads probe target(s) from `.mcp.json`, probes each knowledge http server's `GET /about` with a hard 1s timeout, warns on any unreachable, silent when all healthy (inverted silence policy). Reads `.mcp.json` (not a hardcoded `127.0.0.1:9130`) to handle remote/multiple/per-machine servers. New KB doc `KNOWLEDGE_MCP_HEALTH_CHECK.md` (Best Practices 115→116, Total 230→231). No new rule/skill/agent file. Verify: `python .github/scripts/validate-knowledge-references.py` reports 0 missing. |
| v2.2.93 | 2026-07-06 | Template v2.49.46 — Two new opt-in `UserPromptSubmit` hooks: `inject-paused-task-banner.ps1` (per-task, last-marker-wins detection of unresolved `⏸ PAUSED:` entries via the new `▶ RESUMED:` marker) and `inject-version-drift-banner.ps1` (drift check across the 5 `changelog_version_update.md`-tracked files). `compaction_stop.md` + Copilot mirror + `housekeeping/SKILL.md` + mirror updated. New KB doc `HALT_STATE_AND_VERSION_DRIFT_BANNERS.md` (Best Practices 114→115, Total 229→230). No new rule/skill/agent file. Verify: `python .github/scripts/validate-knowledge-references.py` reports 0 missing. |
| v2.2.92 | 2026-07-06 | Template v2.49.45 — New KB article `docs/articles/tools/DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` (Pattern, `docs/articles/tools/`), generalizing the two already-shipped `UserPromptSubmit` injection hooks (`inject-tool-map.ps1`, `inject-git-state.ps1`): presence-not-obedience ceiling, mandatory fail-open, subprocess-timeout requirement, injection-budget guidance, live-vs-cached-snapshot discipline. Written by the article-writer agent, audited at grade A by article-auditor, indexed in `docs/articles/INDEX.md` (Patterns 50→51, Total 228→229), and cross-linked in `docs/CONTENT_MAP.md`. No new rule/skill/agent/instruction file. Verify: file exists at the path above; `docs/articles/INDEX.md` shows Patterns 51/Total 229; `python .github/scripts/validate-knowledge-references.py` reports 0 missing. |
| v2.2.91 | 2026-07-06 | Template v2.49.44 — `.claude/agents/reviewer.md`'s `model:` changed `sonnet`→`opus`; `CLAUDE.md` Available Agents table row updated. New "Model Tier for Independent Review Passes" section in `.claude/rules/review_mode_selection.md` + Copilot mirror. No new rule/skill/agent file. Verify: `.claude/agents/reviewer.md` frontmatter has `model: opus`. |
| v2.2.90 | 2026-07-06 | Template v2.49.43 — Fixed two deferred PR #378 findings in `knowledge-mcp-server`: (1) staging folder-picker's "Use this folder" button now disables on empty/root selection; (2) `propose_article`'s base64 decode strips whitespace before `b64decode(..., validate=True)` so wrapped base64 from real MCP clients decodes correctly. No new rule/skill/agent file. Verify: `python -m py_compile knowledge-mcp-server/server.py`; open the staging folder picker and confirm the button is disabled at root. |
| v2.2.89 | 2026-07-06 | Template v2.49.42 — 27 KB articles (24 TMs + 3 others) added to `docs/CONTENT_MAP.md`'s appropriate sections, resolving the Knowledge References Audit CI gap (`validate-knowledge-references.py`: 27→0 missing) and the older CONTENT_MAP.md TM-table gap note. Watchdog re-index latency docs fixed (5 stale "~2s" instances → "a few seconds") in the Manual, README, and OVERVIEW.md. `docs/articles/INDEX.md` Statistics table recounted and corrected (Best Practices 116→114, Other 37→53, Total 219→228). `copilot-instructions.md` footer bumped to 2.49.42 per the 5th-tracked-file rule. No new rule/skill/agent file. Verify: `python .github/scripts/validate-knowledge-references.py` reports 0 missing. |
| v2.2.88 | 2026-07-06 | Template v2.49.41 — `.github/copilot-instructions.md`'s footer (`**Template Version**: 2.24.0`, stale since 2026-06-25) fixed to `2.49.41`/`2026-07-05`, and added as a 5th tracked file in `.claude/rules/changelog_version_update.md` + `.github/instructions/changelog-version-update.instructions.md`. No new rule/skill/agent file. Verify: `copilot-instructions.md`'s footer shows Template Version 2.49.41; `changelog_version_update.md` lists 5 tracked items, not 4. |
| v2.2.87 | 2026-07-06 | Template v2.49.40 — Captured a `PENDING_NOTES.md` entry (stale `copilot-instructions.md` version footer, not yet fixed) and annotated `.claude/rules/branch_before_edit.md`'s Source section with a third recurrence of the same violation (no rule-text change). No new rule/skill/agent/instruction file. Verify: `docs/notes/PENDING_NOTES.md` has an entry about the stale Template Version footer. |
| v2.2.86 | 2026-07-05 | Template v2.49.39 — Knowledge MCP v3.4.1: 6 default topic cards re-authored to action-triggered text + clobber-safe refresh migration. No new rule/skill/agent/instruction file. Verify: `GET /cards` on an existing DB shows the new "BEFORE …" `when_to_use` text. |
| v2.2.85 | 2026-07-05 | Template v2.49.38 — TM concise-pair backfill: 20 new companion files in `docs/teachable-moments/` for TM #57, #68, #70–#85, #97, #98 (full articles already existed and were already indexed; only the concise companion was missing). No new rule/skill/agent/instruction file; no `docs/articles/INDEX.md` change (concise files aren't separately indexed). Verify: `docs/teachable-moments/` has a `_CONCISE.md` file for each of the 20 TM numbers above. |
| v2.2.84 | 2026-07-05 | Template v2.49.37 — Git-state injection hook: new tracked, opt-in `.claude/hooks/inject-git-state.ps1` (sibling to `inject-tool-map.ps1`) + new KB article `docs/articles/tools/GIT_STATE_BANNER.md` (Best Practices 115→116, Total 218→219). No new rule/skill/agent/instruction file. `docs/instructions/AI_INIT.md` Step 4d gains a parallel git-state-banner pointer paragraph (Claude Code-only, opt-in). No `.gitignore` change (hook generates no per-user file), no Copilot mirror (bare hook). Verify: `docs/articles/INDEX.md` Best Practices 116 / Total 219; `.claude/hooks/inject-git-state.ps1` exists; spec moved to `docs/specs/archive/` after merge. |
| v2.2.83 | 2026-07-05 | Template v2.49.36 — Tool-routing-map Stage Core implemented: new `sync-tool-map` skill (11→12) + Copilot mirror + README mapping row; new tracked `.claude/hooks/inject-tool-map.ps1` + `.claude/tool-map.example.json`; new KB article `TOOL_ROUTING_MAP.md` (Best Practices 114→115, Total 217→218); `.gitignore` entry added. No new rule/agent/instruction file. Same-unit follow-up: `/initialize` gains a read-only tool-map staleness check (new step 6) and the map schema gains a `tool_names` field so the read-only skill can set-diff without recomputing the hash. Step 5e gains an optional post-update "re-run sync-tool-map" reminder (with the Claude-Code-only auto-injection caveat). Verify: `.claude/skills/` has 12 directories; `docs/articles/INDEX.md` Best Practices 115 / Total 218; spec moved to `docs/specs/archive/`; `.claude/skills/initialize/SKILL.md` has a step 6 tool-map check. |
| v2.2.82 | 2026-07-05 | Template v2.49.35 — 1 new spec (`TOOL_ROUTING_MAP_CORE_SPEC.md`, pending) + 1 new KB article (Pattern: Claude Code session recovery via plan files/transcripts) indexed. No new rule/skill/agent/instruction file — counts unchanged. Verify: `docs/articles/INDEX.md` Patterns count is 50 / Total 217; `docs/specs/pending/INDEX.md` has a Medium-priority row for the new spec. |
| v2.2.81 | 2026-07-05 | Template v2.49.34 — 1 new TM article (#104) indexed; `task_assessment.md` + `pre-task-assessment.instructions.md` amended in place (no new rule/mirror file, counts unchanged). Verify: `docs/articles/INDEX.md` has a row for TM #104. |
| v2.2.80 | 2026-07-05 | Template v2.49.33 — Knowledge MCP v3.4.0: new Benefits tab (dashboard Docs pill, `BENEFITS.md` + `/benefits` route) + doc refresh (`README.md`, `STANDALONE_SETUP.md`, Manual brought current with the actual 10-tool/Staging-tab inventory). No new rule/skill/agent/instruction file — no other changes needed in this file. Verify: dashboard Docs tab shows 5 pills including Benefits; Manual has a new Section 7d. |
| v2.2.79 | 2026-07-05 | Template v2.49.32 — 1 new TM article (#103) added; `task_assessment.md` + `pre-task-assessment.instructions.md` amended in place (no new rule/mirror file, counts unchanged). Verify: `docs/articles/INDEX.md` has a row for TM #103. |
| v2.2.78 | 2026-07-05 | Template v2.49.31 — 3 new TM articles (#100/#101/#102) added; new `.github/instructions/list-pending-work.instructions.md` — Step 5f checklist count 38→39. Verify: `.github/instructions/` has 39 `.instructions.md` files, all with `applyTo:`; `docs/articles/INDEX.md` has rows for TM #100/#101/#102. |
| v2.2.77 | 2026-07-05 | Template v2.49.30 — Reviewed and verified; no changes needed in this file (fix was in `.claude/rules/branch_before_edit.md` + `knowledge-mcp-server/OVERVIEW.md`). |
| v2.2.76 | 2026-07-04 | Template v2.49.29 — Knowledge MCP v3.3.0: new `propose_article` MCP tool + Staging review/confirm dashboard tab. No new agent/skill/instruction file added — no other changes needed in this file. Verify: `knowledge-mcp-server/pyproject.toml` version `3.3.0`; `propose_article` appears in the MCP tool list after restarting the server; the dashboard's Settings tab has a "Staging Folder" field. |
| v2.2.75 | 2026-07-04 | Template v2.49.28 — Execution Checklist (top-of-file tracker) synced with the §5e/§5f bodies fixed in v2.2.74, which had missed these two checklist lines: Step 5e "6 directories"→"11", Step 5f "27 files total"→"38". Re-verified against live repo (11 `SKILL.md`, 38 `.instructions.md`). |
| v2.2.74 | 2026-07-04 | Template v2.49.27 — this file's own §5a agent list (6→9), §5e skill count (6→11), Step 5f instruction-file count (27→38) audited and fixed against live repo state. |
| v2.2.73 | 2026-07-04 | Template v2.49.26 — knowledge-local/knowledge MCP routing duplication (4 files) collapsed to one capability-level line/row each; concrete endpoints moved to new `docs/instructions/AI_INIT.md §Knowledge MCP Server Endpoints` section. STEP 1.5 will surface the new recommendation-only Migration Checklist item (v2.49.26) — ask the downstream user before applying. |
| v2.2.72 | 2026-07-04 | Template v2.49.25 — remaining stale counts in AI_INIT.md's Step 5 checklist fixed: skills 6→11 (directories + "expect N SKILL.md" comment); summary line "9 agents, 15 rules, 6 skills" → "9 agents, 27 rules, 11 skills". No Copilot-side mirror needed — checklist doesn't exist there. |
| v2.2.71 | 2026-07-04 | Template v2.49.24 — new `skill_mirror_sync.md` rule (26th→27th) + Copilot mirror: every `.claude/skills/` change must check/update its Copilot equivalent in the same commit; stale rules-count checklist in AI_INIT.md fixed. |
| v2.2.70 | 2026-07-04 | Template v2.49.23 — `/clarify` empty `allowed-tools:` fixed (broke Copilot parsing); missing Copilot mirror added (`.github/skills/clarify/`), closing a gap `focus-mode.instructions.md` already depended on. |
| v2.2.69 | 2026-07-04 | Template v2.49.22 — Copilot `session-startup.prompt.md`/`session-shutdown.prompt.md` get an additive notes-parity mirror (pending-notes read + light housekeeping check), matching Claude's `/initialize` + `/shutdown`. |
| v2.2.68 | 2026-07-04 | Template v2.49.21 — `/initialize` pending-notes wording made generic (was only naming 2 of 6 `/note` tags). |
| v2.2.67 | 2026-07-04 | Template v2.49.20 — `.github/prompts/housekeeping.prompt.md` Copilot mirror gets the Step 3a stale-notes audit that was missing since v2.49.17. |
| v2.2.66 | 2026-07-04 | Template v2.49.19 — pre-merge review fixes: `/initialize` stale step cross-references corrected; `/housekeeping` + `/shutdown` stale-notes tag match broadened to full `/note` label vocabulary. |
| v2.2.65 | 2026-07-04 | Template v2.49.18 — markdown lint formatting fix in 4 KB articles (list numbering, table alignment, blank lines); no content changes. |
| v2.2.64 | 2026-07-04 | Template v2.49.17 — housekeeping health check moved from `/initialize` to `/housekeeping` (stale notes audit) and `/shutdown` (light check); `/initialize` keeps only the pending-notes read. |
| v2.2.63 | 2026-07-04 | Template v2.49.16 — `/initialize` skill: added pending-notes read step. |
| v2.2.62 | 2026-07-02 | Template v2.49.15 — new Pattern article: AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md (Layers A/B/C decision framework). |
| v2.2.61 | 2026-07-02 | Template v2.49.14 — no_fabrication rule (25th rule); Copilot mirror; No Fabrication guardrail row in AI_INIT + AI_UPDATE; §3a Serena active-project pointer. |
| v2.2.60 | 2026-07-02 | Template v2.49.13 — Review fixes: §Fallback renamed; sequentialthinking hyphen fixed; serena key placeholder; tree count 15→24; §3a inline server names removed; Copilot mirror offline fallback added. |
| v2.2.59 | 2026-07-02 | Template v2.49.12 — Review fixes: Serena key corrected; fallback wording fixed; duplicate guardrail removed; Copilot mirror .claude/ reference removed. |
| v2.2.58 | 2026-07-02 | Template v2.49.11 — MCP routing table fixed; AI_INIT.md awareness section added; CLAUDE.md inline MCP note; Copilot mirrors updated. |
| v2.2.57 | 2026-07-02 | Template v2.49.10 — review_findings_capture rule + Copilot mirror; TM #99 (deferred findings not captured). |
| v2.2.56 | 2026-07-02 | Template v2.49.9 — TM #98 article format fix: YAML frontmatter → inline header fields; section separators added. |
| v2.2.55 | 2026-07-02 | Template v2.49.8 — two new AL KB articles: BCPT performance toolkit guide and SQL bulk insert optimization. |
| v2.2.54 | 2026-06-30 | Template v2.49.7 — /housekeeping skill: session log compaction step (keep 5 most recent, archive the rest). |
| v2.2.53 | 2026-06-29 | Template v2.49.6 — TM #98: wrong-arg TypeError hidden by bare except in worker loop. |
| v2.2.52 | 2026-06-29 | Template v2.49.5 — Phase 3: replace 11 bare except/pass blocks with proper logging in server.py/indexer.py. |
| v2.2.51 | 2026-06-29 | Template v2.49.4 — fix Smart Reformat All undefined _QUALITY_THRESHOLD (NameError → DB not ready); move status message below toolbar. |
| v2.2.50 | 2026-06-29 | Template v2.49.3 — fix admin token validation on service restart (GET /auth/validate + initAdmin stale-token purge). |
| v2.2.49 | 2026-06-28 | Reviewed and verified for template v2.49.2. |
| v2.2.48 | 2026-06-28 | Reviewed and verified for template v2.49.1. |
| v2.2.47 | 2026-06-28 | Reviewed and verified for template v2.49.0. |
| v2.2.46 | 2026-06-28 | Template v2.48.0 — focus_mode rule + /clarify skill + Copilot mirror: mid-task interruption handling. Reviewed and verified for template v2.48.0. |
| v2.2.45 | 2026-06-28 | Template v2.47.3 — TM #97 (session summary does not bypass MCP gate); task_assessment rule tightened. Reviewed and verified for template v2.47.3. |
| v2.2.44 | 2026-06-28 | Template v2.47.2 — TM #04 concise pair added. Reviewed and verified for template v2.47.2. |
| v2.2.43 | 2026-06-28 | Template v2.47.1 — AL ApplicationArea property guide + extending application areas pattern; INDEX 206→208. Reviewed and verified for template v2.47.1. |
| v2.2.42 | 2026-06-28 | Template v2.47.0 — Skill sync: 4 new GitHub Copilot skills + debug-workflow-failures for Claude; README mapping table; housekeeping prompt updated. Reviewed and verified for template v2.47.0. |
| v2.2.41 | 2026-06-28 | Template v2.46.0 — TM #93–96: combined branch workflow, review context drift, no-apology positive framing, AL codebase-first pattern; 4 companion rules + Copilot mirrors. Reviewed and verified for template v2.46.0. |
| v2.2.40 | 2026-06-28 | Template v2.45.0 — 9 AL design pattern articles added (alguidelines.dev). Reviewed and verified for template v2.45.0. |
| v2.2.39 | 2026-06-28 | Template v2.44.6 — AL MCP articles genericized; wrong TM #64 removed; AL_LSP non-functional tool warnings + troubleshooting fixes; SESSION_LOG PAUSED marker closed. Reviewed and verified for template v2.44.6. |
| v2.2.38 | 2026-06-28 | Template v2.44.5 — TM #04/11/13 Source sections added; AL_LSP Troubleshooting split (chunk_too_large fix). Reviewed and verified for template v2.44.5. |
| v2.2.37 | 2026-06-28 | Template v2.44.4 — Dashboard quality fixes: TM #04/11/13 metadata + INDEX registration; AL_LSP/DOCKER doc type corrections; GITHUB_COPILOT artifact removed. Reviewed and verified for template v2.44.4. |
| v2.2.36 | 2026-06-28 | Template v2.44.3 — TM #86 broken cross-reference fixed; BC_TEST_ISOLATION Pattern 4 added (No. Series seeding gap). Reviewed and verified for template v2.44.3. |
| v2.2.35 | 2026-06-28 | Template v2.44.2 — TM quality audit: Doc Type/Source fixes for TM #90/91/92; project identifiers generalized in TM #86/88/89/91; TM_86/87 concise pairs created; metadata added to all concise pairs. Reviewed and verified for template v2.44.2. |
| v2.2.34 | 2026-06-28 | Template v2.44.1 — changelog_version_update rule: added Copilot mirror + pointer line. Reviewed and verified for template v2.44.1. |
| v2.2.33 | 2026-06-27 | Template v2.44.0 — TM #88/#89 concise pairs + changelog_version_update rule + manual-writer admin setup requirement + directory cleanup. Reviewed and verified for template v2.44.0. |
| v2.2.32 | 2026-06-27 | Template v2.43.0 — TM #92 + /process-article skill + list_pending_work rule + TM_90/91/92 concise pairs. Reviewed and verified for template v2.43.0. |
| v2.2.31 | 2026-06-27 | Template v2.42.0 — TM #90 + TM #91 + housekeeping skill Step 6 squash-merge detection supplement. Reviewed and verified for template v2.42.0. |
| v2.2.30 | 2026-06-27 | Template v2.41.0 — Knowledge MCP v3.2.0 post-merge fixes + quality issue code filter. Reviewed and verified for template v2.41.0. |
| v2.2.29 | 2026-06-27 | Template v2.40.0 — Knowledge MCP v3.2.0 Analytics overhaul + /note skill + .mcp.json guard. Verify: `pyproject.toml` version 3.2.0; `/analytics/coverage-gaps` endpoint exists; `.claude/skills/note/SKILL.md` exists; `.claude/AI_UPDATE.md` guardrails table has `.mcp.json Guard` row. |
| v2.2.28 | 2026-06-27 | Template v2.39.0 — `/housekeeping` skill + Copilot mirror + `CLAUDE.md` entry. Verify: `.claude/skills/housekeeping/SKILL.md` and `.github/prompts/housekeeping.prompt.md` exist; `CLAUDE.md` Available Skills has `/housekeeping`. |
| v2.2.27 | 2026-06-27 | Template v2.38.0 — Knowledge MCP v3.1.0: 3 new MCP tools (get_related_articles, add_note, get_recent_articles) + contextual chunk expansion + sqlite3.Row fix; shutdown skill 4-point checklist; Copilot mirror sync. |
| v2.2.26 | 2026-06-27 | Template v2.37.0 — BC test isolation pattern + TM #88 + TM #89 (190→193 articles). |
| v2.2.25 | 2026-06-27 | Template v2.36.0 — TM #87 + `task_assessment.md` complementary-categories addendum; Copilot mirror updated. |
| v2.2.24 | 2026-06-27 | Template v2.35.0 — `review_mode_selection.md` implicit/explicit distinction; `CLAUDE.md` `/review` corrected. Verify: rule contains `## Implicit vs Explicit Review Requests`; decision table row 1 reads "Implicit request — pure-doc PR". |
| v2.2.23 | 2026-06-27 | Template v2.34.0 — TM #86: BC "Duplicate Package ID" unpublish pattern. Verify: `TM_86_BC_DUPLICATE_PACKAGEID_UNPUBLISH_PATTERN.md` exists with `**Doc Type**: Teachable Moment`; `docs/articles/INDEX.md` Other=30, Total=189. |
| v2.2.22 | 2026-06-26 | Template v2.33.0 — Session shutdown housekeeping: SESSION_LOG entry for PR #320 added; `docs/specs/pending/INDEX.md` Last Updated corrected to v2.33.0. Verify: `SESSION_LOG.md` top entry is v2.32.0 maintenance pass; `docs/specs/pending/INDEX.md` shows v2.33.0. |
| v2.2.21 | 2026-06-26 | Template v2.32.0 — SESSION_LOG 4 missing entries backfilled (PRs #315, #317, #318, #319); TM #85 stale plan re-execution risk; pending INDEX date corrected. Verify: `TM_85_STALE_PLAN_REEXECUTION_RISK.md` exists; `docs/articles/INDEX.md` Other=29, Total=188; `docs/specs/pending/INDEX.md` Last Updated shows v2.31.0. |
| v2.2.20 | 2026-06-26 | Template v2.31.0 — Two new KB articles (AL LSP MCP Server + BC Docker publish guide); TM #83 formatting fix. Verify: `docs/articles/tools/AL_LSP_MCP_SERVER.md` and `docs/articles/al/AL_BC_DOCKER_PUBLISH_GUIDE.md` exist; `docs/articles/INDEX.md` Total=187. |
| v2.2.19 | 2026-06-26 | Template v2.30.0 — TM #84 + `review_mode_selection.md` (19th rule). Verify: `.claude/rules/review_mode_selection.md` exists with mode definitions + decision table + pure-doc definition; `CLAUDE.md §Available Skills /review` row has pointer to `review_mode_selection.md`; `copilot-instructions.md` guardrail #23 present. |
| v2.2.18 | 2026-06-26 | Template v2.29.0 — TM #57 fixed and indexed. Verify: `docs/articles/teachable-moments/TM_57_AL_MCP_CANONICAL_COMPILE_INVOCATION.md` exists with `**Doc Type**: Teachable Moment` and five tools in wrapper list; `docs/articles/INDEX.md` Other=27, Total=184; legacy `docs/teachable-moments/TM_57_*.md` does NOT exist. |
| v2.2.17 | 2026-06-26 | Template v2.28.0 — Dedicated rule file pattern: TM #83 + `dedicated_rule_vs_amend.md` + Copilot mirror. Verify: `.claude/rules/dedicated_rule_vs_amend.md` exists; `.github/instructions/dedicated-rule-vs-amend.instructions.md` exists with `applyTo: "**"` and is self-contained (no `.claude/rules/` references). |
| v2.2.16 | 2026-06-26 | Template v2.27.0 — Dead version gate fix. All `.github/AI_INIT.md` / `.github/AI_UPDATE.md` path references corrected to `docs/instructions/`. |
| v2.2.15 | 2026-06-26 | Template v2.26.0 — AL/BC Serena rule. Verify: `.claude/rules/al_bc_serena.md` exists; `.github/instructions/al-bc-serena.instructions.md` exists with Step 0 inlined (no `.claude/rules/` cross-ref); `SERENA_VS_EXPLORE_INVESTIGATION_PATTERN.md` has AL/BC exception pointer line after Rule of Thumb with links to both rule files. |
| v2.2.14 | 2026-06-25 | Template v2.25.0 — Cross-repo guard. Verify: `CLAUDE.md §Cross-Repo Guard` exists; `copilot-instructions.md` lists guardrail #22 pointing to `cross-repo-guard.instructions.md`; neither `pre-task-assessment.instructions.md` nor `copilot-instructions.md` contains "fully specified with exact code". TM #82. |
| v2.2.13 | 2026-06-25 | Template v2.24.0 — MCP tool selection rule replaced. KB-First loop and `CLAUDE.md §Knowledge-First Response Protocol` REMOVED. New agnostic check in `task_assessment.md`. Verify: `CLAUDE.md §Knowledge-First Response Protocol` does NOT exist; `mcp_tools.md §KB Lookup Guardrail` DOES exist. TM #81. |
| v2.2.12 | 2026-06-25 | Template v2.23.0 — Reviewed and verified. KB article count 187→181. |
| v2.2.11 | 2026-06-24 | Template v2.22.0 — updated Step 5f: verify `.github/instructions/` contains all 27 files (4 pre-existing + 23 new behavioral rule mirrors); added 6 new files: pre-task-assessment, task-start-docs-scan, content-map-guardrail, sequential-thinking-guardrail, mcp-servers-policy, stop-protocol. |
| v2.2.10 | 2026-06-24 | Template v2.21.0 — added Step 5f: verify `.github/instructions/` contains all 21 files (4 pre-existing + 17 new behavioral rule mirrors). |
| v2.2.9  | 2026-06-24 | Template v2.20.0 — added Step 5e: verify `.claude/skills/` contains all 6 standard skills including `discussion`; two new always-on rules: `branch_before_edit.md` and `violation_response.md`; TM #78. |
| v2.2.8  | 2026-06-23 | Template v2.19.0 — PR merge approval rule added to `.claude/rules/` and `copilot-instructions.md`. Serena active-project verification note added to `.claude/rules/mcp_tools.md`. |
| v2.2.7  | 2026-06-16 | Template v2.18.0 — Default Work Mode meta-rule: MCP → agents → inline. New section in CLAUDE.md; preamble + step 5 in `mcp_tools.md`; delegation framing in copilot-instructions. |
| v2.2.6  | 2026-06-16 | Template v2.17.0 — KB-first SOP in `mcp_tools.md`, CLAUDE.md, copilot-instructions §3a. |
| v2.2.5  | 2026-06-02 | Reviewed and verified for template v2.10.1.                                                                                                                                                                                                                                                            |
| v2.2.4  | 2026-05-31 | Reviewed and verified for template v2.7.8.                                                                                                                                                                                                                                                             |
| v2.2.3  | 2026-05-31 | Reviewed and verified for template v2.7.8. No prompt changes.                                                                                                                                                                                                                                          |
| v2.2.2  | 2026-05-25 | Made Step 2 explicitly unconditional even when template version delta is zero, and clarified that knowledge-audit counts must be recomputed from `INDEX.md` on every run.                                                                                                                              |
| v2.2.1  | 2026-05-25 | Clarified that `AI_UPDATE.md` / `AI_INIT.md` changelogs track prompt-file revisions (not the overall template release version) and refreshed prompt metadata dates.                                                                                                                                    |
| v2.2.0  | 2026-05-18 | Added Step 1.5 (Changelog Delta Analysis) to detect and apply template version changes without git access; added Step 3e (apply delta content) and Step 3f (update Template Version footer after 3e); added Changelog Delta Coverage, Changelog File Present, and Template Version Updated guardrails. |
| v2.1.0  | 2026-05-17 | Added core-vs-optional execution profile, mature-repository divergence guard, and explicit version-tag example line.                                                                                                                                                                                   |
| v2.0.0  | 2026-05-17 | Added explicit version-tag verification mechanism; added structured changelog; added required read for knowledge content map and explicit post-update knowledge validation step.                                                                                                                       |
| v1.0.0  | 2026-02    | Initial six-step project self-update workflow with guardrails and knowledge audit.                                                                                                                                                                                                                     |

> **Important:** This changelog/version tag describes the **AI update prompt file** itself.
> The overall template release version is tracked separately in
> `TEMPLATE_CHANGELOG.md`.

> **How to use**: Paste the following command into GitHub Copilot Chat (or any AI assistant):
>
> ```
> Read `docs/instructions/AI_UPDATE.md` and update this project.
> ```
>
> The AI will audit your `copilot-instructions.md` for stale references and missing knowledge
> articles, integrate any new template features, and report exactly what changed — no forms
> to fill in, no manual diffs needed.
>
> **Prerequisite**: The project must already have been initialized (i.e., `AI_INIT.md` was run
> at some point and `{{PLACEHOLDER}}` values in `copilot-instructions.md` are filled in).
> If the project has not been initialized, run `AI_INIT.md` first.

## Safe Default Run (Recommended First Pass)

Run in **report-first mode** by default:

- Always execute Pre-step + Steps 1–4 + Step 6
- Keep Step 5 template parity in report-only mode for mature/diverged repositories
- Apply Step 5 changes only with explicit opt-in token:
  `APPLY_STEP5_TEMPLATE_PARITY`

## One-Screen Executive Summary

- **Inputs:** current repo state, `copilot-instructions.md`, knowledge index/map, validator scripts, `TEMPLATE_CHANGELOG.md`
- **Outputs:** reference/staleness fixes, changelog delta applied, guarded template-parity recommendations, update summary
- **Stop conditions:** unresolved placeholders in required YAML block, failed guardrail, malformed/missing version tags
- **Non-optional step:** Step 2 knowledge audit ALWAYS runs, even when template version delta = 0
- **Approval token:** `APPLY_STEP5_TEMPLATE_PARITY` (required to apply Step 5 parity changes in mature/diverged repos)

## Execution Checklist (Track Your Progress Here)

Copy this checklist into your first response and tick each item (`- [x]`) as you complete it.
Do not advance past a step until its checkbox is checked. This is your guard against silent step-skipping.

**Core scope (always run)**

- [ ] Pre-step — Git state verified; working on a feature branch, not `main`
- [ ] Step 1 — All listed files read; placeholder prerequisite confirmed; maturity/divergence assessed
- [ ] Step 1.5 — Delta report printed (PROJECT_TEMPLATE_VERSION detected; versions in delta listed; migration checklist items checked and ⚠️ items enumerated)
- [ ] Step 2 — Knowledge audit counts reported (total / exempt / checked / referenced / missing)
- [ ] Step 3a — Stale line counts checked and updated
- [ ] Step 3b — Broken file references fixed or removed
- [ ] Step 3c — Unfilled placeholders resolved (if any found outside code blocks)
- [ ] Step 3d — `**Last Updated**:` date footer updated to today
- [ ] Step 3e — Changelog delta content changes applied to `copilot-instructions.md` (or deferred with reason)
- [ ] Step 3f — `**Template Version**:` footer updated to LATEST_TEMPLATE_VERSION (after Step 3e)
- [ ] Step 4 — Missing knowledge article references added (or confirmed none missing)
- [ ] Step 4d — `validate-knowledge-references.py` passed
- [ ] Step 5e — `.claude/skills/` verified (12 directories with SKILL.md, including `discussion/`)
- [ ] Step 5f — .github/instructions/ verified (39 files total, all with applyTo:)
- [ ] Step 5g — .claude/rules/task_assessment.md exists
- [ ] Step 6 — Final summary and next steps reported

**Optional scope (requires token `APPLY_STEP5_TEMPLATE_PARITY`)**

- [ ] Step 5a — New agent files checked (reported or applied)
- [ ] Step 5b — New domain guides checked (reported or applied)
- [ ] Step 5c — New workflow files checked (reported or applied)
- [ ] Step 5d — INDEX.md vs disk discrepancies reported

______________________________________________________________________

## AI UPDATE PROMPT

*Everything below this line is the prompt the AI executes. You do not need to edit this file.*

______________________________________________________________________

# Project Update Task

You are updating a project that was created from the **New-Project-Template** and has already
been initialized. Work through the six steps below in order. Do the actual work (read files,
make edits, report results) — do not just describe what you would do.

______________________________________________________________________

## Execution Profile (Core vs Optional)

Use this execution split to reduce drift risk in mature repositories:

- **Core (always required):** Pre-step, Steps 1–4, and Step 6
- **Optional (template parity checks):** Step 5, especially when the project has intentionally diverged from template defaults

______________________________________________________________________

## 🔐 Guardrail Map (Mandatory — Do Not Skip)

Use this map as hard gates. Do not mark update complete unless every gate passes.

| Guardrail                           | Enforced In        | Pass Condition                                                                                                                                                                   |
| ----------------------------------- | ------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Placeholder Resolution Prerequisite | Step 1             | No unresolved `{{PLACEHOLDER}}` tokens remain in the `## 📋 Project Configuration` YAML block in `.github/copilot-instructions.md`                                               |
| Changelog File Present              | Step 1.5b          | `TEMPLATE_CHANGELOG.md` exists; if absent, delta guardrail hard-stops and version footer is not updated                                                                          |
| Changelog Delta Coverage            | Step 1.5 & Step 3e | All Migration Checklist items for versions newer than PROJECT_TEMPLATE_VERSION are either applied or explicitly deferred with user confirmation                                  |
| Template Version Updated            | Step 3f            | `**Template Version**:` footer reflects LATEST_TEMPLATE_VERSION only after all delta items (sections, missing files, and placeholders) are resolved or explicitly user-confirmed |
| Knowledge Audit Integrity           | Step 2             | Audit counts are explicitly reported (total/exempt/checked/referenced/missing) before any edits                                                                                  |
| Stale/Broken Reference Enforcement  | Step 3             | Broken paths are either corrected or removed; stale line-count references are updated where drift exceeds threshold                                                              |
| Mature Repository Divergence Guard  | Steps 1 & 5        | For mature/diverged repositories, Step 5 actions are reported first and only applied with explicit user opt-in                                                                   |
| Controlled Template Feature Changes | Step 5             | Missing template features are reported and optionally proposed, but not silently added without user confirmation                                                                 |
| Final Report Accuracy               | Step 6             | Summary reflects actual edits and unresolved items (if any) with no claimed changes that were not made                                                                           |

### Hard-Stop Rule

If any guardrail fails, **stop** and report:

1. Which guardrail failed
1. Exact file/path involved
1. What remains to fix

Do not output a success summary until all guardrails pass.

### Failure Recovery (When a Guardrail Stops Execution)

If blocked, do exactly this:

1. Report failing guardrail + exact file/path + remaining fix
1. Continue in report-only mode for optional/template-parity changes
1. Re-run only affected checks, then resume from blocked step

______________________________________________________________________

## PRE-STEP — Verify Git State and Create a Branch

Before making any changes, check the current git status and confirm you are not working directly
on `main`. If needed, create and switch to a new branch first:

```bash
git status
git checkout -b docs/project-update  # or another appropriate branch name
```

Use the naming convention from the repository's workflow rules:

- `docs/` prefix for documentation updates (this is the typical case for AI_UPDATE.md)
- `feature/` for new features, `fix/` for bug fixes, etc.

Do not edit any files until you are on a feature branch.

______________________________________________________________________

## STEP 1 — Assess Current State

Read the following files. Do not skip any. You need this context before making any changes.

### Required Reads

| File                                               | What to Look For                                                                                                   |
| -------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| `.github/copilot-instructions.md`                  | Current template version (footer "Last Updated"), PROJECT_NAME, PRIMARY_LANGUAGE — confirm placeholders are filled |
| `docs/articles/INDEX.md`                           | All knowledge articles: titles, paths, dates added                                                                 |
| `docs/CONTENT_MAP.md`                              | Topic map used by the knowledge-reference validator and navigation                                                 |
| `TEMPLATE_CHANGELOG.md`                            | Template versions and what changed (if file exists)                                                                |
| `.github/scripts/validate-knowledge-references.py` | Exemption rules used by the CI check (if file exists)                                                              |

### Detect Template Version

Look for one of these markers near the bottom of `copilot-instructions.md`:

```
**Last Updated**: YYYY-MM-DD       ← date of last update
**Template Version**: X.Y.Z        ← explicit version (may be absent)
```

If neither marker is present, the project is on an older template version.

### Confirm Initialization Is Complete

Scan only the primary `## 📋 Project Configuration` YAML block in `copilot-instructions.md`
for any remaining `{{PLACEHOLDER}}` tokens (pattern: `{{[A-Z_0-9]+}}`).
If any are found in that YAML block, list them and **stop** — prompt the user to run
`AI_INIT.md` first, or manually fill in the placeholders, before continuing with this update.

### Mature Repository Divergence Guard

Before applying Step 5 template-feature changes, assess whether the repository is mature and intentionally diverged (for example: customized agent set, non-standard workflow set, or pruned template docs).

If maturity/divergence is detected:

- Continue with Steps 1.5, 2–4 and Step 6 normally
- In Step 5, report candidate additions only
- Apply Step 5 changes only after explicit user opt-in confirmation: `APPLY_STEP5_TEMPLATE_PARITY`

______________________________________________________________________

## STEP 1.5 — Changelog Delta Analysis

**Purpose**: Detect which template-version changes have not yet been applied to this project,
and queue them for application in Step 3e. This step works entirely from
`TEMPLATE_CHANGELOG.md` — no git access required.

### 1.5a. Determine the Project's Template Version

Look for this line near the bottom of `.github/copilot-instructions.md`:

```
**Template Version**: X.Y.Z
```

Record it as **PROJECT_TEMPLATE_VERSION**.

If the line is absent (older copies of the template may not have it), record
**PROJECT_TEMPLATE_VERSION = "not set"** and treat it as unversioned — all Migration
Checklists from all tracked versions apply.

### 1.5b. Determine the Latest Template Version

Read `TEMPLATE_CHANGELOG.md`.

**If the file does not exist**:

```
⛔ CHANGELOG MISSING — cannot determine template version delta.
   TEMPLATE_CHANGELOG.md was not found in this repository.
   Failing guardrail: Changelog File Present (and by extension: Changelog Delta Coverage).
   Action required: obtain the latest TEMPLATE_CHANGELOG.md from the source template
   repository and copy it to the repo root, then re-run this update.
```

Hard-stop Step 1.5 and report this in STEP 6. Set LATEST_TEMPLATE_VERSION = "unknown".
Do not attempt to update the `**Template Version**:` footer in Step 3f.

If the file exists, the first `## [X.Y.Z]` heading is the **LATEST_TEMPLATE_VERSION**.

Also refer to the `## Version History` list near the bottom for the full ordered list.

### 1.5c. Compute the Version Delta

If **PROJECT_TEMPLATE_VERSION** equals **LATEST_TEMPLATE_VERSION**:
print the Step 1.5e report with `Versions in delta: none — already current` and
`Delta checklist items: 0`, then proceed to STEP 2. (Step 1.5d is skipped.)

> ⚠️ **Unconditional:** `delta = 0` means only that no **versioned migration checklist**
> items apply in Step 1.5. It does **not** mean the maintenance pass is complete, and it
> does **not** make Step 2 optional. Step 2 must still run to audit knowledge references,
> because new knowledge articles can be added outside the template-version cycle.

If **PROJECT_TEMPLATE_VERSION** is `"not set"` or is older than **LATEST_TEMPLATE_VERSION**:

1. List all changelog versions **newer than PROJECT_TEMPLATE_VERSION**, in ascending order
   (oldest first — apply changes in chronological order).
   If PROJECT_TEMPLATE_VERSION is `"not set"`, include all versions that contain a
   `### Migration Checklist (vX.Y.Z)` subsection (skip versions without one — they predate
   the migration-checklist convention and have no machine-readable items to process).
1. For each version in that list, locate its `### Migration Checklist (vX.Y.Z)` subsection in
   `TEMPLATE_CHANGELOG.md`
1. Collect all checklist items across all applicable versions into a unified **Delta Checklist**

### 1.5d. Execute the Delta Checklist

Work through every item in the Delta Checklist in order. Each item belongs to one of three
categories — identify it and handle it accordingly:

1. **`copilot-instructions.md` section checks** (prefixed with `` **`copilot-instructions.md`** ``)
   — Search for the listed heading or key phrase in `copilot-instructions.md`.

   - If present: mark ✅ Already present
   - If absent: mark ⚠️ Missing — queue for **Step 3e** (apply changelog-specified content changes)

1. **File existence checks** (prefixed with a file path like `` `path/to/file.md` ``)
   — Check whether the listed file exists in the repository.

   - If exists: mark ✅ Present
   - If missing: mark ⚠️ Missing file — the item must be either:
     - **Created** (by Step 5 or directly): item is then resolved/applied, or
     - **Explicitly deferred** with a user-confirmed reason: add to **Deferred Delta Items**
       (same list used for placeholder section items) and note the reason.
       Do not auto-create the file; report every missing-file item in STEP 6 under
       "⚠️ Deferred Delta Items". Cross-check against Step 5 for template parity additions.
       A missing-file item is considered "addressed" only when it is either created or the user
       has explicitly confirmed deferral — an unconfirmed ⚠️ blocks Step 3f.

1. **Prompt/tool-file checks** (items that verify template-internal prompt/AI files such as
   `AI_UPDATE.md` or `TEMPLATE_CHANGELOG.md` — **not** workflow files or project files)
   — These items are informational self-checks for the template repository itself and do not
   require action in downstream project repositories. In a downstream project:

   - Always mark these ℹ️ (info-only: template prompt/AI file, no action needed in downstream projects).
     Do **not** mark them ✅ — a passing self-check is still informational, not a resolved delta item.
   - Do not queue these for Step 3e or Step 5
   - Do not count them in "Delta checklist items" totals (they are excluded from the total, same as in Step 1.5e)
   - List them in STEP 6 under "Template Self-Check Items (Info Only)"

   > **Note**: Workflow files (`.github/workflows/*.yml`) are **not** category 3 — they are
   > file-existence checks (category 2) and are also surfaced by Step 5c. A missing workflow
   > from a migration checklist must be marked ⚠️ and reported, not silently treated as info-only.

### 1.5e. Report Delta Results

Before continuing to STEP 2, print this exact block:

```
📦 Template Delta Report (Step 1.5)
   PROJECT_TEMPLATE_VERSION : X.Y.Z  (from copilot-instructions.md footer, or "not set" if absent)
   LATEST_TEMPLATE_VERSION  : X.Y.Z  (from TEMPLATE_CHANGELOG.md)

   Versions in delta        : [vA.B.C → vX.Y.Z, ...] or "none — already current"
   Delta checklist items    : N total  (excludes ℹ️ info-only items)
   ✅ Already present        : N
   ⚠️  Needs update/missing  : N  (includes both missing sections and missing files)
   ℹ️  Info-only             : N  (prompt/tool-file checks — counted separately, not in total above)
```

List each ⚠️ item explicitly with the source version (e.g., `[v2.5.0] Missing section: Session Lifecycle Codewords`).

If no ⚠️ items are found, print `✅ All delta checklist items already present.` and then print
`➡️  No versioned migration steps remain. NOW PROCEED UNCONDITIONALLY TO STEP 2.` before continuing.

### 1.5f. Template Version Update (Queued for Step 3f)

After Step 3e has applied all delta content changes, **Step 3f** updates the
`**Template Version**:` footer to **LATEST_TEMPLATE_VERSION**.

If the `**Template Version**:` line is absent from `copilot-instructions.md`, Step 3f must add it
immediately below the `**Last Updated**:` line.

Do not update the version number until all delta items have been addressed (or explicitly deferred
by the user with a written reason in the STEP 6 summary).

______________________________________________________________________

## STEP 2 — Audit Knowledge References

⚠️ **Unconditional:** Step 2 always runs, even when Step 1.5 found `delta = 0`.
Version delta only controls versioned migration checklist work; it does **not** cover all
knowledge-article additions.

Identify which knowledge articles in `INDEX.md` are **not yet referenced** in
`copilot-instructions.md`.

This audit must be computed **fresh on every run** from the current `INDEX.md` contents.
Do **not** rely on memory, prior update output, or an earlier audit count.

### 2a. Parse INDEX.md

For every row in the INDEX.md article table (4-column rows with Title | Tags | Date | Link),
extract:

- **Title** — the text in column 1
- **Filename** — the `.md` filename inside the markdown link in column 4
  (e.g., `agents/AGENT_FOCUS_RULES_PATTERN.md` → filename `AGENT_FOCUS_RULES_PATTERN.md`)

### 2b. Apply Exemptions

The following articles do **not** require an individual reference in `copilot-instructions.md`:

| Exemption   | Rule                                                                                                |
| ----------- | --------------------------------------------------------------------------------------------------- |
| Superseded  | Title contains `(SUPERSEDED)`                                                                       |
| AL-specific | Path starts with `al/` — covered by the folder-level pointer in the AL Language Development section |

### 2c. Check References

For each non-exempt article, search `copilot-instructions.md` for the bare filename
(e.g., `AGENT_FOCUS_RULES_PATTERN.md`). If the filename appears anywhere in the file, the
article is considered referenced.

### 2d. Report Audit Results

Before making any changes, print a summary recomputed from the current `INDEX.md`:

```
Knowledge base audit
  Total articles in INDEX.md : N
  Exempt (superseded / al/)  : N
  Checked                    : N
  Already referenced         : N
  Missing references         : N   ← articles that need to be added
```

If **Missing references = 0**, continue to STEP 3 and skip STEP 4 later.

Even when **Missing references = 0**, the Step 2 summary is still mandatory and must be
reported in the update output as proof that the audit was re-run against current `INDEX.md`
article counts.

Run `python .github/scripts/validate-knowledge-references.py` only after completing STEP 4
(or immediately after STEP 3 if STEP 4 was skipped).

______________________________________________________________________

## STEP 3 — Fix Stale References

Update `copilot-instructions.md` to fix the following categories of staleness. Check each
one and fix what you find.

### 3a. Stale Line Counts

Several sections claim a line count for referenced files. These counts drift as files grow.
For each file listed below, check the actual current line count and update the reference
if it differs by more than ±20 lines (use `~` prefix for approximate counts):

| Referenced File                           | Location in copilot-instructions.md             |
| ----------------------------------------- | ----------------------------------------------- |
| `docs/languages/AL_LANGUAGE_GUIDE.md`     | AL Language Development section                 |
| `docs/languages/AL_LANGUAGE_QUICK_REF.md` | AL Language Development section                 |
| `docs/development/COPILOT_CLI_GUIDE.md`   | GitHub Copilot CLI section                      |
| `docs/domains/MODERN_PATTERNS_GUIDE.md`   | Modern Development Patterns section             |
| `docs/domains/GIT_WORKFLOWS_GUIDE.md`     | GitHub Workflows section                        |
| `docs/domains/TESTING_GUIDE.md`           | Testing Requirements section (if count present) |
| `docs/domains/SECURITY_GUIDE.md`          | Security Guidelines section (if count present)  |

### 3b. Broken File References

Search `copilot-instructions.md` for links or references to files that no longer exist.
For each reference found (markdown links, plain paths, or code examples):

1. Check whether the file actually exists at the stated path.
1. If it does not exist:
   - If there is a replacement file at a known new path → update the path.
   - If the file was removed with no replacement → remove the bullet or link.
1. Common paths that may have changed between template versions:

| Old Path Pattern                            | New Path Pattern                             |
| ------------------------------------------- | -------------------------------------------- |
| `docs/development/ARCHITECTURE.md`          | `docs/domains/ARCHITECTURE_GUIDE.md`         |
| `docs/user-guide/`                          | `docs/manuals/`                              |
| `docs/MICROSOFT_TEST_LIBRARIES_COMPLETE.md` | *(remove — file deleted)*                    |
| `docs/TEST_FRAMEWORK_LEARNINGS.md`          | *(remove — file deleted)*                    |
| `AL_LANGUAGE_LEARNINGS.md`                  | *(remove — superseded by AL Language Guide)* |

### 3c. Unfilled Placeholders

If any `{{PLACEHOLDER}}` tokens were found in STEP 1 (outside code blocks), replace them now
using values from:

- `README.md` (project name, description, author)
- `package.json` / `pyproject.toml` / `app.json` / `*.csproj` (language-specific metadata)
- `src/` directory structure (feature areas)

### 3d. Date Footer

Update the `**Last Updated**:` footer near the bottom of `copilot-instructions.md` to today's
date (ISO 8601: YYYY-MM-DD).

Do **not** update `**Template Version**:` here — that is done in Step 3f, after Step 3e has
applied all delta content changes.

### 3e. Apply Changelog Delta Content Changes

For each ⚠️ `copilot-instructions.md` section item identified in Step 1.5d:

1. **Locate the correct insertion point** in `copilot-instructions.md` using the guidance below.
1. **Insert the missing section** with appropriate content. Use the section description from
   the Migration Checklist as the required content signal. Write the section to match the style
   and tone of surrounding sections.
1. Mark the item ✅ in your working Delta Checklist.

#### Insertion guidance by section type

| Missing section                           | Insert before                                                     |
| ----------------------------------------- | ----------------------------------------------------------------- |
| `## 🔁 Session Lifecycle Codewords`       | `## Session Hygiene & Documentation` section                      |
| `## 📚 Quick Navigation` TOC block        | The first `##` content section after the main title               |
| `## Behavioral Rules`                     | `## 🎯 Agent Coordination & Delegation` section                   |
| `## 📚 Project Knowledge Base`            | `## Universal Reusable Patterns` section                          |
| `## 🚫 CRITICAL: GitHub Mention Handling` | `## Project Context` section                                      |
| Any other missing section                 | `## Final Notes` unless context clearly dictates another location |

> **Note**: If the content of a missing section is non-trivial and you are unsure of the exact
> text, add a placeholder comment **and treat the item as deferred**:
>
> ```markdown
> <!-- TODO: Add [Section Name] content — queued from template vX.Y.Z migration. See TEMPLATE_CHANGELOG.md Migration Checklist (vX.Y.Z). -->
> ```
>
> Replace `vX.Y.Z` with the actual version from the migration checklist item (e.g., `v2.5.0`).
>
> **Placeholder items are deferred, not complete.** Do **not** mark them ✅. Mark them
> ⚠️ Deferred (placeholder added) and include them in the deferred list in STEP 6.
> Step 3f will skip the version bump (or note the caveat) for any item still in deferred state.

### 3f. Update Template Version Footer

After Step 3e has been fully processed, update the `**Template Version**:` footer in
`copilot-instructions.md` to **LATEST_TEMPLATE_VERSION** (from Step 1.5b).

If the `**Template Version**:` line does not exist, add it immediately below `**Last Updated**:`:

```
**Last Updated**: YYYY-MM-DD
**Template Version**: X.Y.Z
```

**Skip this step (and note the reason in STEP 6) if any of the following are true:**

- `TEMPLATE_CHANGELOG.md` was absent (LATEST_TEMPLATE_VERSION = "unknown")
- Any `copilot-instructions.md` section item from Step 1.5d was left as ⚠️ Deferred
  (including items where only a placeholder TODO comment was added — those are deferred, not complete)
- Any missing-file item from Step 1.5d was not addressed (i.e., not created and not explicitly
  deferred with user confirmation — an unconfirmed ⚠️ is not addressed)

Advancing the template version while delta items are unresolved would make the project appear
updated while it is not. If the user has explicitly confirmed deferred items, you may advance
the version and note the remaining deferred items in STEP 6.

______________________________________________________________________

## STEP 4 — Integrate New Knowledge Articles

For each article identified as **missing** in STEP 2, add a reference in the correct section
of `copilot-instructions.md`. Use the placement rules below to decide where to put it.

### 4a. Placement Rules

Use this decision table in order (first matching rule wins):

| If the article filename / title contains…                                                                                                                   | Add it to…                                                                                                            |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `AGENT_`, `COORDINATOR_`, `DELEGATION_`, `MULTI_AGENT_`, `FLEET_`, `AGENT_CHAIN`                                                                            | **Agent Coordination & Delegation** section → "Reference" bullet list                                                 |
| `SERENA_`, `OLLAMA_`, `COPILOT_CLI_`, `VSCODE_IDE_`, `COPILOT_HOOKS_`, `COPILOT_CHAT_`                                                                      | **GitHub Copilot CLI** section → "MCP Integration" or main bullet list                                                |
| `GIT_BRANCH`, `GIT_ROOT`, `FEATURE_BRANCH`, `SAFE_SHUTDOWN`, `MANDATORY_READ`, `KNOWLEDGE_AUDIT`, `SESSION_LOG`, `WHEN_TO_STOP`, `INSTRUCTIONS_COMPRESSION` | **Related Knowledge Patterns** → "Development Workflow" sub-section                                                   |
| `TEST_`, `THOROUGHNESS_`, `NO_SHORTCUTS_`, `AI_SHORTCUT_`                                                                                                   | **Related Knowledge Patterns** → "Testing & Quality" sub-section                                                      |
| `ERP_`, `SYNC_`, `PRESERVE_`, `FILE_REPLACEMENT_`, `VALIDATION_BEFORE_`, `THIN_INTERFACE_`, `ERROR_COLLECTION_`, `TRUST_PLATFORM_`, `DOWNSTREAM_SYNC_`      | **Related Knowledge Patterns** → "Architecture & Design" sub-section                                                  |
| `NEGATIVE_`, `SAVE_PATTERN_`, `BASEDIALOG_`, `BASE_FORM_`, `DICT_GET_`, `SQLALCHEMY_`, `UNGUARDED_`, `QTIMER_`, `QT_RE_ENTRANCY_`                           | **Related Knowledge Patterns** → "Bug Fixes & Anti-Patterns" sub-section                                              |
| `AGNOSTIC_`, `EXAMPLE_`, `COPILOT_INTEGRATION_`                                                                                                             | **Related Knowledge Patterns** → closest thematically matching sub-section                                            |
| Anything not matched above                                                                                                                                  | **Related Knowledge Patterns** → most thematically appropriate sub-section; if unclear, add to "Development Workflow" |

### 4b. Reference Format

Add each new article as a bullet point matching the style already used in the section.
The format is:

```markdown
- **[Article Short Title](path/to/FILENAME.md)** — one-sentence description of what it covers
```

Where:

- **Article Short Title** is a 3–5 word descriptive label (not the raw filename)
- `path/to/FILENAME.md` is the path relative to `.github/`, e.g. `docs/articles/agents/AGENT_FOCUS_RULES_PATTERN.md`
- The description is derived from the article title in INDEX.md or the first sentence of the article itself

### 4c. Create Sub-Sections If Missing

If the target sub-section (e.g., "Testing & Quality") does not yet exist in
`copilot-instructions.md`, create it following the pattern of existing sub-sections:

```markdown
**Testing & Quality**:
- **[...](...md)** — description
```

### 4d. Validate Knowledge References

Run:

```bash
python .github/scripts/validate-knowledge-references.py
```

This command must pass before you continue to STEP 5 feature checks.

______________________________________________________________________

## STEP 5 — Apply New Template Features

Check whether the template has new files that this project does not yet have. For each
category below, compare what exists in the project against what the template provides.

> **Important**: Do not overwrite files that already exist — only offer to add genuinely
> new files. Always describe what each file does and ask for confirmation before copying.

### Step 5 Decision Table (Apply vs Report-Only)

| Repository State              | Token Present                       | Mode        | Step 5 Behavior                                                   |
| ----------------------------- | ----------------------------------- | ----------- | ----------------------------------------------------------------- |
| Mature/diverged               | No                                  | Report-only | List candidate parity additions; do not create/apply              |
| Mature/diverged               | Yes (`APPLY_STEP5_TEMPLATE_PARITY`) | Apply       | Create approved parity additions only                             |
| Not mature/minimally diverged | No                                  | Report-only | Still recommend report-first unless user explicitly asks to apply |
| Any guardrail risk            | Any                                 | Report-only | Stop apply actions and report blockers                            |

**Apply gate:** If parity apply is requested, require explicit token in active instruction context:
`APPLY_STEP5_TEMPLATE_PARITY`

### 5a. Check for New Agent Files

List files currently in `.github/agents/`. The standard agent set is:

| Agent File               | Purpose                         |
| ------------------------ | ------------------------------- |
| `developer-agent.md`     | Implementation, coding, testing |
| `reviewer-agent.md`      | Code review, quality checks     |
| `localization-agent.md`  | Translation management          |
| `manual-writer-agent.md` | User manual writing             |
| `spec-writer-agent.md`   | Feature specifications          |
| `workflow-agent.md`      | GitHub Actions / CI/CD          |
| `article-auditor-agent.md` | KB article content audit (doc_type compliance, thin sections, duplicates) |
| `article-writer-agent.md`  | New KB article creation (topic + doc_type, template enforcement) |
| `researcher-agent.md`      | Deep research, multi-source analysis |

If any of these are missing, report:

```
⚠️  Missing agent: [filename] — [purpose]
```

Ask the user whether to create the missing agent file(s). If yes, create a starter file
following the pattern of existing agent files in this repository.

### 5b. Check for New Domain Guides

List files currently in `docs/domains/`. The standard set is:

| Domain Guide                      | Purpose                                     |
| --------------------------------- | ------------------------------------------- |
| `ARCHITECTURE_GUIDE.md`           | Architecture patterns and design principles |
| `DATABASE_GUIDE.md`               | Database design and schema guidelines       |
| `MODERN_PATTERNS_GUIDE.md`        | Multi-language modern patterns              |
| `REUSABLE_PATTERNS_GUIDE.md`      | Universal reusable patterns                 |
| `ERROR_HANDLING_GUIDE.md`         | Error handling patterns                     |
| `LOCALIZATION_GUIDE.md`           | Localization and i18n                       |
| `SECURITY_GUIDE.md`               | Security best practices                     |
| `TESTING_GUIDE.md`                | Testing philosophy and patterns             |
| `GIT_WORKFLOWS_GUIDE.md`          | Git workflow patterns                       |
| `DOCUMENTATION_LOCATION_GUIDE.md` | Where to put documentation                  |

Report any missing domain guides. Do not create them automatically — they require
project-specific content. Simply flag them so the user can request them if needed.

### 5c. Check for New Workflow Files

List files currently in `.github/workflows/`. Report any that are in the standard template
set but not present in this project:

| Standard Workflow                   | Purpose                                                 |
| ----------------------------------- | ------------------------------------------------------- |
| `validate-knowledge-references.yml` | CI check: knowledge articles vs copilot-instructions.md |
| `validate-template-config.yml`      | CI check: template config consistency                   |
| `code-quality.yml`                  | Automated code review on PRs                            |
| `compress-sessions.yml`             | Monthly SESSION_LOG.md compression                      |

If `validate-knowledge-references.yml` is missing, offer to create it (it requires
`.github/scripts/validate-knowledge-references.py` as well). Ask before creating.

### 5c2. Check Knowledge MCP Server Configuration

If `knowledge-mcp-server/` exists at the repo root:

1. Check whether the user has the knowledge MCP configured in their IDE (VS Code: `.vscode/mcp.json`; Copilot CLI: `~/.copilot/mcp-config.json`).
1. If not configured, **ask** (do not auto-add): "The Knowledge MCP server is present but not configured in your MCP config. Would you like to add it?"
1. If user declines, note it in the Step 6 report — do not ask again in the same session.
1. If user has previously opted out (check `SESSION_LOG.md` for "opted out" note), skip the prompt entirely.

### 5d. Check for New Knowledge Articles

Compare the articles in `docs/articles/INDEX.md` against the articles that
exist as actual files. If any article is listed in INDEX.md but the file is missing from disk,
report it:

```
⚠️  INDEX.md lists [FILENAME.md] but the file does not exist on disk
```

This usually means the article was added to the template after this project was initialized.
Report these to the user — do not automatically create knowledge articles.

### 5e. Check for Missing Claude Code Skills

Verify `.claude/skills/` contains all 12 standard skill directories, each with a `SKILL.md` file:

```bash
find .claude/skills -name "SKILL.md" | wc -l   # expect 12
```

The canonical skill list and expected file names are in `.claude/AI_UPDATE.md §Skills`. If any skill is missing, report it:

```
⚠️  Missing Claude Code skill: .claude/skills/discussion/SKILL.md
```

Do not create skill files automatically — report them to the user. Each skill file requires a tailored prompt for the project context.

**Optional post-update reminder — tool-routing map.** If the project uses the opt-in
tool-routing-map feature (a `.claude/tool-map.local.json` exists), a template update may have
changed the available toolset — remind the user to re-run the `sync-tool-map` skill to refresh
it. If no local map exists, the feature isn't enabled — say nothing. Note the per-turn
auto-injection is Claude Code-only (Copilot has no equivalent); under Copilot the map is
manual-reference. Details: `docs/articles/tools/TOOL_ROUTING_MAP.md`.

### Step 5f — Verify `.github/instructions/` rule files

Confirm the instructions folder contains 38 behavioral rule files (4 pre-existing + 17 added in v2.21.0 + 6 added in v2.22.0 + 11 added since, see below):

```bash
# Git Bash:
ls .github/instructions/*.instructions.md | wc -l   # expect 38

# PowerShell equivalent:
(Get-ChildItem .github/instructions/*.instructions.md).Count   # expect 38
```

Files added since v2.22.0 (11, not part of a single dated batch — added incrementally):
`al-bc-serena`, `changelog-version-update`, `check-codebase-before-al-pattern`,
`combined-branch-workflow`, `cross-repo-guard`, `dedicated-rule-vs-amend`, `focus-mode`,
`no-fabrication`, `review-findings-capture`, `review-mode-selection`, `skill-mirror-sync`.

New files added in v2.22.0 (6): `pre-task-assessment`, `task-start-docs-scan`,
`content-map-guardrail`, `sequential-thinking-guardrail`, `mcp-servers-policy`,
`stop-protocol`.

Files added in v2.21.0 (17): `agent-handoff`, `branch-before-edit`, `complete-lifecycle`,
`discussion-first`, `documentation`, `no-apology`, `paused-task-state`,
`plan-quality-gate`, `pr-merge-approval`, `security`, `specification`,
`state-persistence`, `testing-standards`, `tool-retry`, `uncertainty-handling`,
`verification-first`, `violation-response`.

Pre-existing files (not new): `agents`, `services`, `tests`, `workflows`.

______________________________________________________________________

### Step 5g — Verify `.claude/rules/task_assessment.md` exists

Confirm the pre-task assessment enforcement gate rule file is present:

```bash
ls .claude/rules/task_assessment.md
```

If missing: copy from the template or create from scratch — content is in TM #79
(`docs/articles/teachable-moments/TM_79_PRE_TASK_ASSESSMENT_GATE.md`).

______________________________________________________________________

## Final Quick Validation Checklist (Before Declaring Success)

- [ ] Version tags and changelog sections verified in `AI_UPDATE.md` and `AI_INIT.md`
- [ ] Required YAML placeholder prerequisite passed (or hard-stopped correctly)
- [ ] `TEMPLATE_CHANGELOG.md` present (or hard-stop reported correctly)
- [ ] Step 1.5 delta report was printed before any edits
- [ ] All migration checklist items addressed (applied, deferred with reason, or marked info-only)
- [ ] Knowledge audit counts were reported before edits
- [ ] Broken/stale references were corrected or removed accurately
- [ ] `**Last Updated**:` date footer updated in Step 3d
- [ ] `**Template Version**:` footer updated in Step 3f (after Step 3e, or skipped with reason)
- [ ] Step 5 parity remained report-only unless explicit token approval was provided
- [ ] Final summary matches real edits and unresolved items

## Minimal Example Run Transcript

```text
User: Read .github/AI_UPDATE.md and update this project.
Agent: Running pre-step + Steps 1, 1.5, 2–4 in report-first mode. Step 5 parity will not be applied without token.
Agent: Step 1.5 delta report: PROJECT_TEMPLATE_VERSION=2.3.0, LATEST=2.5.1, 3 versions in delta, 6 items checked, 2 missing.
Agent: Step 3e: Applied missing session lifecycle section (v2.5.0). Reliability Guardrails Snapshot (v2.4.0) — superseded by v2.21.0 Behavioral Rules pointer; skipped.
Agent: Step 3f: Template Version footer updated to 2.5.1. Knowledge/staleness updates complete.
Agent: Step 5 candidates identified for mature repo.
User: APPLY_STEP5_TEMPLATE_PARITY
Agent: Token received. Applying approved Step 5 parity additions, then final guardrail summary.
```

______________________________________________________________________

## STEP 6 — Report Results and Suggest Next Steps

After completing Steps 1–5, provide the following output to the user.

### Update Summary

```
📊 Final Delta Summary
   PROJECT_TEMPLATE_VERSION : X.Y.Z  (or "not set")
   LATEST_TEMPLATE_VERSION  : X.Y.Z  (or "unknown" if TEMPLATE_CHANGELOG.md missing)
   Versions in delta        : [list] or "none — already current"
   Delta items checked      : N total | ✅ Already present: N | ✅ Applied (Step 3e/3f): N | ⚠️ Deferred: N | ℹ️ Info-only: N

📋 Knowledge Audit Results
   Knowledge articles in INDEX.md   : N
   Exempt (superseded + al/)        : N
   Missing references (before fix)  : N

✅ References Added    : [list every article link added, with section name]
✅ Delta Sections Added: [list each section added from changelog migration (Step 3e)]
🔧 Stale Refs Fixed    : [list every path or line count corrected]
🗓️  Footer Updated     : Last Updated (3d) → YYYY-MM-DD | Template Version (3f) → X.Y.Z
⚠️  Broken Links Removed: [list every dead link removed]
⚠️  Deferred Delta Items : [list any migration checklist items not applied, with reason]
ℹ️  Template Self-Check Items (Info Only): [list any prompt/tool-file checks from delta, with state]
🔐 Guardrails:
   - Placeholder Resolution Prerequisite [PASS/FAIL]
   - Changelog File Present [PASS/FAIL]
   - Changelog Delta Coverage [PASS/FAIL/DEFERRED]
   - Knowledge Audit Integrity [PASS/FAIL]
   - Stale/Broken Reference Enforcement [PASS/FAIL]
   - Template Version Updated (Step 3f) [PASS/FAIL/SKIPPED]
   - Controlled Template Feature Changes [PASS/FAIL]
   - Final Report Accuracy [PASS/FAIL]

🆕 New Template Features Available  : [list any missing agents / guides / workflows found in 5a–5c]
❌ Nothing Changed     : [if no changes were needed, state this explicitly]
```

### Current State After Update

Provide a brief (2–3 sentence) description of:

- How many knowledge articles are now referenced in `copilot-instructions.md`
- Which template version the project is now on, and whether any delta items were deferred
- Whether any template features are still missing and worth adding

### Suggested Next Steps

Provide **3–5 concrete, actionable** next steps based on what was actually found. Examples:

1. If delta items were applied → "Review the newly added sections in `copilot-instructions.md` and customize them for this project"
1. If missing files were reported → "Create the missing files listed in the delta report (see Step 5 and deferred items)"
1. If new template features were found → "Add `.github/workflows/validate-knowledge-references.yml` — run `Read docs/instructions/AI_UPDATE.md and create the missing CI workflow` to generate it"
1. If broken links were removed → "Review the removed links in the Related Knowledge Patterns section; some may need replacement articles"
1. If unfilled placeholders remain → "Fill in `{{PLACEHOLDER}}` in `copilot-instructions.md` — or run `Read docs/instructions/AI_INIT.md and initialize this project` to populate them automatically"

Tailor every step to what you actually found in **this** repository.

______________________________________________________________________

*AI_UPDATE.md — New-Project-Template v2.2.0*
