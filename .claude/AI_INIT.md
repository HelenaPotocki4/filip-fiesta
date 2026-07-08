# 🤖 Claude Code Project Initialization

> **VERSION_TAG:** `CLAUDE_INIT_v1.3.6`
> **LAST_UPDATED:** `2026-07-07`

## Changelog

| Version | Date | Changes |
|---------|------|---------|
| v1.3.6 | 2026-07-07 | Template v2.49.55 — Fixed 3 below-quality-threshold KB articles (all now 100/A): TM #100/#102 each had a leftover stray metadata line before their real H1 (removed); TM #109 was missing a `## Fix Applied` section (added). No changes needed in this file itself beyond this row; no MCP config or init checklist count changes. |
| v1.3.5 | 2026-07-07 | Template v2.49.54 — `branch_before_edit.md` violated a 5th time, inside `/housekeeping` itself: its only branch check lived at the commit step, but earlier steps (removing resolved notes, archiving session-log entries, version bumps) already write files. Added an explicit branch-check line right after Step 1 in `.claude/skills/housekeeping/SKILL.md` and its Copilot mirror; logged as the 5th occurrence in `branch_before_edit.md` + mirror. No changes needed in this file itself beyond this row; no MCP config or init checklist count changes. |
| v1.3.4 | 2026-07-07 | Template v2.49.53 — New TM #109: an unattended background process corrupted `TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md` (every line split into its own paragraph, mid-sentence `**bold**` escaped) while other recently-added articles were harmlessly reformatted by the same process — caught by reading the diff content, not just the stat, before commit; restored via `git restore`. No changes needed in this file itself beyond this row; no MCP config or init checklist count changes. |
| v1.3.3 | 2026-07-06 | Template v2.49.52 — Reviewed new KB articles ported from downstream repos: rejected a duplicate TM, resolved a TM #106/#107 numbering collision, and fixed 3 live bugs the articles exposed in this repo's own `.github/hooks/` configs (bare-path command fields, deny-via-`exit 1` instead of `exit 0`+stdout JSON) and `.claude/hooks/` documentation (missing `${CLAUDE_PROJECT_DIR}` anchor). New TM #106/#107/#108 + `COPILOT_CLI_HOOKS_SCHEMA_AND_CONTRACT.md` + `AL_TESTPAGE_MODALPAGEHANDLER_STANDARDDIALOG_PATTERN.md`. No changes needed in this file itself beyond this row; no MCP config or init checklist count changes. |
| v1.3.2 | 2026-07-06 | Template v2.49.51 — New TM #105 (fail-open fix swallowed deliberate denies, from PR #404's review). `.claude/skills/shutdown/SKILL.md` Step 4 gained an inline branch-check reminder after a 4th `branch_before_edit.md` violation occurred inside that exact step; Copilot mirror and `branch-before-edit.instructions.md` updated to match. No changes needed in this file itself beyond this row; no MCP config or init checklist count changes. |
| v1.3.1 | 2026-07-06 | Template v2.49.50 — Copilot `.github/hooks/` gained a generic `block-main-commits` hook (preToolUse deny while on `main`) plus two illustrative example hooks (`localization-guard`, `test-existence-check`, shipped as inert `.json.example`) ported from a downstream project. Fixed 3 real bugs in `check-secrets.{ps1,sh}` found during that port (wrong tool-name filter, wrong deny-field names, `.sh` fail-closed on missing python3) and a `$repoRoot` off-by-one in the new example `.ps1` scripts. **Reminder**: the example hooks ship inert — copy `*.json.example` to `.json` and edit the hardcoded path patterns in the matching script before they do anything. No changes needed in this file itself beyond this row; no MCP config or init checklist count changes. |
| v1.3.0 | 2026-07-06 | Template v2.49.49 — Knowledge MCP v3.4.2: fixed quality Scan tab Before/After always showing empty/"new" for edited docs — `build_index()` now carries `quality_score` forward across the watchdog re-index's delete+re-insert cycle (`indexer.py`), keyed by filepath, same idiom as the existing `doc_hits` relink. No changes needed in this file itself; no MCP config or init checklist count changes. |
| v1.2.99 | 2026-07-06 | Template v2.49.48 — Fixed 13 below-quality-threshold KB articles (mdformat GFM pass, restructured 4 TM headers off a CommonMark Setext-heading trap, added 3 code-fence language tags, renamed a Pattern article's `## Use Cases` to `## When to Use`) and a `format_checker.py` Doc Type label parser bug (trailing hard-break backslash counted as part of the label). No changes needed in this file itself; no MCP config or init checklist count changes. |
| v1.2.97 | 2026-07-06 | Template v2.49.46 — Two new opt-in `UserPromptSubmit` hooks: paused-task banner (`inject-paused-task-banner.ps1`) + version-drift detector (`inject-version-drift-banner.ps1`). `compaction_stop.md` + Copilot mirror document the new `▶ RESUMED:` marker; `housekeeping/SKILL.md` + mirror updated to recognize it. No changes needed in this file itself; no MCP config or init checklist count changes. |
| v1.2.96 | 2026-07-06 | Template v2.49.45 — New KB article `docs/articles/tools/DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` (Pattern), generalizing the tool-map/git-state injection hooks. Indexed in `docs/articles/INDEX.md` (Patterns 50→51, Total 228→229) and cross-linked in `docs/CONTENT_MAP.md`. No changes needed in this file itself; no MCP config or init checklist count changes. |
| v1.2.95 | 2026-07-06 | Template v2.49.44 — Reviewer agent bumped to `model: opus`; `CLAUDE.md` Available Agents table updated; new model-tier rule section in `review_mode_selection.md` + Copilot mirror. No changes needed in this file itself; no MCP config or init checklist count changes. |
| v1.2.94 | 2026-07-06 | Template v2.49.43 — Fixed two deferred PR #378 findings in `knowledge-mcp-server`: staging folder-picker client-side empty/root guard, `propose_article` base64 whitespace-strip before decode. No changes needed in this file itself; no MCP config or init checklist count changes. |
| v1.2.93 | 2026-07-06 | Template v2.49.42 — Fixed Knowledge References Audit CI gap (27 articles added to CONTENT_MAP.md), watchdog latency docs (5 stale "~2s" instances), and INDEX.md Statistics drift (Best Practices 116→114, Other 37→53, Total 219→228). No changes needed in this file itself; no MCP config or init checklist count changes. |
| v1.2.92 | 2026-07-06 | Template v2.49.41 — Fixed `.github/copilot-instructions.md`'s stale Template Version footer (2.24.0 → 2.49.41) and added it as a 5th tracked file in `changelog_version_update.md` + Copilot mirror. No changes needed in this file itself beyond this row; no MCP config or init checklist count changes. |
| v1.2.91 | 2026-07-06 | Template v2.49.40 — Reviewed and verified; no changes needed in this file (PENDING_NOTES capture + `branch_before_edit.md` Source-section annotation; no MCP config or init checklist count changes). |
| v1.2.90 | 2026-07-05 | Template v2.49.39 — Reviewed and verified; no changes needed in this file (Knowledge MCP v3.4.1 re-authored the 6 default topic cards' text + added a clobber-safe migration; no MCP config or init checklist count changes). |
| v1.2.89 | 2026-07-05 | Template v2.49.38 — TM concise-pair backfill: 20 new companion files in `docs/teachable-moments/` (TM #57, #68, #70–#85, #97, #98). No new rule/skill/agent/instruction file; no MCP config changes; no init checklist count changes. |
| v1.2.88 | 2026-07-05 | Template v2.49.37 — Git-state injection hook (opt-in, fail-open `UserPromptSubmit` hook `.claude/hooks/inject-git-state.ps1`, sibling to the tool-map hook): counters `branch_before_edit.md` (this repo's most-violated rule). No new rule/agent/skill/instruction file; skills count stays 12. **Step 3.6** heading generalized to "Enable Per-User Injection Hooks" with a short added pointer for the git-state banner (`GIT_STATE_BANNER.md`); existing tool-map content unchanged. No MCP config changes. |
| v1.2.87 | 2026-07-05 | Template v2.49.36 — Tool-routing-map Stage Core implemented: new `sync-tool-map` skill (12th) + Copilot mirror. No new rule/agent/instruction file; skills count 11→12. `/initialize` gains a read-only tool-map staleness check (new step 6: reports current/stale via a `tool_names` set-diff of `.claude/tool-map.local.json`; silent when no map exists; never writes) — changes the init routine but adds no new checklist *count*. New **Step 3.6** (optional, opt-in): pointer to enable tool-routing-map injection via `TOOL_ROUTING_MAP.md`. No MCP config changes. |
| v1.2.86 | 2026-07-05 | Template v2.49.35 — Reviewed and verified; no changes needed in this file (new pending spec + new KB article, no MCP config or init checklist count changes). |
| v1.2.85 | 2026-07-05 | Template v2.49.34 — Reviewed and verified; no changes needed in this file (TM #104 + `task_assessment.md`/mirror amendment don't touch MCP config or init checklist counts). |
| v1.2.84 | 2026-07-05 | Template v2.49.33 — Knowledge MCP v3.4.0: new Benefits tab in the dashboard's Docs pill bar. No new MCP server registration needed, existing `knowledge` entry covers it; no init checklist count changes. |
| v1.2.83 | 2026-07-05 | Template v2.49.32 — Reviewed and verified; no changes needed in this file (TM #103 + `task_assessment.md`/mirror amendment don't touch MCP config or init checklist counts). |
| v1.2.82 | 2026-07-05 | Template v2.49.31 — Reviewed and verified; no changes needed in this file (3 new TM articles + `list_pending_work.md`/`no_fabrication.md` amendments don't touch MCP config or init checklist counts). |
| v1.2.81 | 2026-07-05 | Template v2.49.30 — Reviewed and verified; no changes needed in this file (fix was in `.claude/rules/branch_before_edit.md` + `knowledge-mcp-server/OVERVIEW.md`). |
| v1.2.80 | 2026-07-04 | Template v2.49.29 — `## MCPs Configured in This Template` now describes the new `propose_article` MCP tool (knowledge-mcp-server v3.3.0) — any agent with MCP access can submit an article for admin review via the dashboard's Staging tab; no new MCP server registration needed, existing `knowledge` entry covers it. |
| v1.2.79 | 2026-07-04 | Template v2.49.28 — Reviewed and verified; no changes needed in this file (fix was in `docs/instructions/AI_UPDATE.md` Execution Checklist counts: Step 5e 6→11, Step 5f 27→38). |
| v1.2.78 | 2026-07-04 | Template v2.49.27 — AI_UPDATE.md staleness audit: Structure Verification section fixed (rules 15→27, skills 6→11, agent effort values, AL detection step reference, mcp_tools row count, superseded ToolSearch/stub/bullet claims). See TEMPLATE_CHANGELOG.md for full list. |
| v1.2.77 | 2026-07-04 | Template v2.49.26 — knowledge-local/knowledge MCP routing duplication (4 files) collapsed to one capability-level line/row each; concrete endpoints moved to new `docs/instructions/AI_INIT.md §Knowledge MCP Server Endpoints` section. Migration Checklist item is recommendation-only (ask downstream user first). |
| v1.2.76 | 2026-07-04 | Template v2.49.25 — remaining stale counts in AI_INIT.md's Step 5 checklist fixed: skills 6→11 (directories + "expect N SKILL.md" comment); summary line "9 agents, 15 rules, 6 skills" → "9 agents, 27 rules, 11 skills". No Copilot-side mirror needed — checklist doesn't exist there. |
| v1.2.75 | 2026-07-04 | Template v2.49.24 — new `skill_mirror_sync.md` rule (26th→27th) + Copilot mirror: every `.claude/skills/` change must check/update its Copilot equivalent in the same commit; stale rules-count checklist in AI_INIT.md fixed. |
| v1.2.74 | 2026-07-04 | Template v2.49.23 — `/clarify` empty `allowed-tools:` fixed (broke Copilot parsing); missing Copilot mirror added (`.github/skills/clarify/`), closing a gap `focus-mode.instructions.md` already depended on. |
| v1.2.73 | 2026-07-04 | Template v2.49.22 — Copilot `session-startup.prompt.md`/`session-shutdown.prompt.md` get an additive notes-parity mirror (pending-notes read + light housekeeping check), matching Claude's `/initialize` + `/shutdown`. |
| v1.2.72 | 2026-07-04 | Template v2.49.21 — `/initialize` pending-notes wording made generic (was only naming 2 of 6 `/note` tags). |
| v1.2.71 | 2026-07-04 | Template v2.49.20 — `.github/prompts/housekeeping.prompt.md` Copilot mirror gets the Step 3a stale-notes audit that was missing since v2.49.17. |
| v1.2.70 | 2026-07-04 | Template v2.49.19 — pre-merge review fixes: `/initialize` stale step cross-references corrected; `/housekeeping` + `/shutdown` stale-notes tag match broadened to full `/note` label vocabulary. |
| v1.2.69 | 2026-07-04 | Template v2.49.18 — markdown lint formatting fix in 4 KB articles (list numbering, table alignment, blank lines); no content changes. |
| v1.2.68 | 2026-07-04 | Template v2.49.17 — housekeeping health check moved from `/initialize` to `/housekeeping` (stale notes audit) and `/shutdown` (light check); `/initialize` keeps only the pending-notes read. |
| v1.2.67 | 2026-07-04 | Template v2.49.16 — `/initialize` skill: added pending-notes read step. |
| v1.2.66 | 2026-07-02 | Template v2.49.15 — new Pattern article: AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md (Layers A/B/C decision framework). |
| v1.2.65 | 2026-07-02 | Template v2.49.14 — no_fabrication rule (25th rule); Copilot mirror; guardrail row in AI_INIT + AI_UPDATE; §3a Serena active-project pointer; rules count 24→25. |
| v1.2.64 | 2026-07-02 | Template v2.49.13 — Review fixes: §Fallback renamed; sequentialthinking hyphen fixed; serena key placeholder; tree count 15→24; §3a inline server names removed; Copilot mirror offline fallback added. |
| v1.2.63 | 2026-07-02 | Template v2.49.12 — Review fixes: Serena key corrected; fallback wording fixed; duplicate guardrail removed; Copilot mirror .claude/ reference removed. |
| v1.2.62 | 2026-07-02 | Template v2.49.11 — MCP routing table fixed; AI_INIT.md awareness section added; CLAUDE.md inline MCP note; Copilot mirrors updated. |
| v1.2.61 | 2026-07-02 | Template v2.49.10 — review_findings_capture rule + Copilot mirror; TM #99 (deferred findings not captured). |
| v1.2.60 | 2026-07-02 | Template v2.49.9 — TM #98 article format fix: YAML frontmatter → inline header fields; section separators added. |
| v1.2.59 | 2026-07-02 | Template v2.49.8 — two new AL KB articles: BCPT performance toolkit guide and SQL bulk insert optimization. |
| v1.2.58 | 2026-06-30 | Template v2.49.7 — /housekeeping skill: session log compaction step (keep 5 most recent, archive the rest). |
| v1.2.57 | 2026-06-29 | Template v2.49.6 — TM #98: wrong-arg TypeError hidden by bare except in worker loop. |
| v1.2.56 | 2026-06-29 | Template v2.49.5 — Phase 3: replace 11 bare except/pass blocks with proper logging in server.py/indexer.py. |
| v1.2.55 | 2026-06-29 | Template v2.49.4 — fix Smart Reformat All undefined _QUALITY_THRESHOLD (NameError → DB not ready); move status message below toolbar. |
| v1.2.54 | 2026-06-29 | Template v2.49.3 — fix admin token validation on service restart (GET /auth/validate + initAdmin stale-token purge). |
| v1.2.53 | 2026-06-28 | Reviewed and verified for template v2.49.2. |
| v1.2.52 | 2026-06-28 | Reviewed and verified for template v2.49.1. |
| v1.2.51 | 2026-06-28 | Reviewed and verified for template v2.49.0. |
| v1.2.50 | 2026-06-28 | Template v2.48.0 — focus_mode rule + /clarify skill + Copilot mirror: mid-task interruption handling. |
| v1.2.49 | 2026-06-28 | Template v2.47.3 — TM #97 (session summary does not bypass MCP gate); task_assessment rule tightened. |
| v1.2.48 | 2026-06-28 | Template v2.47.2 — TM #04 concise pair added; completes TM #04/#11/#13 concise pair set. |
| v1.2.47 | 2026-06-28 | Template v2.47.1 — AL ApplicationArea property guide + extending application areas pattern; INDEX 206→208. |
| v1.2.46 | 2026-06-28 | Template v2.47.0 — Skill sync: 4 new GitHub Copilot skills (note, discussion, pre-commit, process-article) + debug-workflow-failures for Claude; README mapping table; housekeeping prompt updated. |
| v1.2.45 | 2026-06-28 | Template v2.46.0 — TM #93–96: combined branch workflow, review context drift, no-apology positive framing, AL codebase-first pattern. 4 companion rules + Copilot mirrors. |
| v1.2.44 | 2026-06-28 | Template v2.45.0 — 9 AL design pattern articles added (API Register Fieldset, Command Queue, Delegate API Operation, Error Handling, Event Bridge, Façade, Generic Method, No. Series, Template Method); INDEX + CONTENT_MAP updated; 3 stale cross-refs fixed. |
| v1.2.43 | 2026-06-28 | Template v2.44.6 — AL MCP articles genericized (BE-terna content replaced); wrong TM #64 removed from implementation guide; AL_LSP non-functional tool warnings + troubleshooting fixes; SESSION_LOG PAUSED marker closed. |
| v1.2.42 | 2026-06-28 | Template v2.44.5 — TM #04/11/13 Source sections added; AL_LSP Troubleshooting split into two sections (chunk_too_large fix). |
| v1.2.41 | 2026-06-28 | Template v2.44.4 — Dashboard quality fixes: TM #04/11/13 metadata + INDEX registration; AL_LSP/DOCKER doc type corrections + code block language tags; GITHUB_COPILOT artifact section removed. |
| v1.2.40 | 2026-06-28 | Template v2.44.3 — TM #86 broken cross-reference fixed; BC_TEST_ISOLATION Pattern 4 added (No. Series seeding gap). |
| v1.2.39 | 2026-06-28 | Template v2.44.2 — TM quality audit: Doc Type/Source fixes for TM #90/91/92; project identifiers generalized in TM #86/88/89/91; TM_86/87 concise pairs created; metadata added to all concise pairs. |
| v1.2.38 | 2026-06-28 | Template v2.44.1 — changelog_version_update rule: added Copilot mirror + pointer line. |
| v1.2.37 | 2026-06-27 | Template v2.44.0 — TM #88/#89 concise pairs + changelog_version_update rule + manual-writer admin setup requirement + 4 duplicate concise files deleted + 3 FULL articles moved to docs/articles/. |
| v1.2.36 | 2026-06-27 | Template v2.43.0 — TM #92 (article intake must be structured) + /process-article skill + list_pending_work rule + TM_90/91/92 concise pairs. |
| v1.2.35 | 2026-06-27 | Template v2.42.0 — TM #90 (squash-merge branch detection blind spot) + TM #91 (manuals must include administrator setup) + housekeeping skill Step 6 jq dependency note. |
| v1.2.34 | 2026-06-27 | Template v2.41.0 — Knowledge MCP v3.2.0 post-merge: quality tab issue code filter; fixed Try/Copy/Dismiss onclick bug; fixed analytics HTTP 500; SQL injection fix; coverage gaps date filter. |
| v1.2.33 | 2026-06-27 | Template v2.40.0 — Knowledge MCP v3.2.0 (Analytics overhaul: per-tool tracking, coverage gaps, dead zone, date range, collapsible sections, CSV export, Suggest Tags); /note skill; .mcp.json guard. |
| v1.2.32 | 2026-06-27 | Template v2.39.0 — `/housekeeping` skill added: 8-step repo health check (git state, spec audit, version sync, worktrees); Copilot mirror; CLAUDE.md entry. |
| v1.2.31 | 2026-06-27 | Template v2.38.0 — Knowledge MCP v3.1.0: 3 new MCP tools + contextual expansion + sqlite3.Row fix; shutdown skill expanded with post-impl checklist; Copilot mirror sync. |
| v1.2.30 | 2026-06-27 | Template v2.37.0 — BC test isolation pattern + TM #88 + TM #89 (190→193 articles). Reviewed and verified. |
| v1.2.29 | 2026-06-27 | Template v2.36.0 — TM #87 + `task_assessment.md` addendum; Copilot mirror updated. |
| v1.2.28 | 2026-06-27 | Template v2.35.0 — `review_mode_selection.md`: implicit/explicit distinction added; "run a reviewer" routes by content, not skill. `CLAUDE.md` `/review` description corrected. |
| v1.2.27 | 2026-06-27 | Template v2.34.0 — TM #86: BC "Duplicate Package ID" unpublish pattern; article format corrected (metadata block, TM number, broken link removed). |
| v1.2.26 | 2026-06-26 | Template v2.33.0 — Session shutdown housekeeping: SESSION_LOG entry for PR #320 added; `docs/specs/pending/INDEX.md` Last Updated corrected to v2.33.0. |
| v1.2.25 | 2026-06-26 | Template v2.32.0 — SESSION_LOG 4 missing entries backfilled (PRs #315, #317, #318, #319); TM #85 (stale plan re-execution risk); `docs/specs/pending/INDEX.md` date corrected. |
| v1.2.24 | 2026-06-26 | Template v2.31.0 — Two new KB articles: AL LSP MCP Server complete reference + BC Docker publish guide; TM #83 formatting fix. |
| v1.2.23 | 2026-06-26 | Template v2.30.0 — TM #84 + `review_mode_selection.md` (19th rule) + Copilot mirror; CLAUDE.md `/review` pointer; copilot-instructions.md guardrail #23. |
| v1.2.22 | 2026-06-26 | Template v2.29.0 — TM #57 fixed and indexed: wrapper count Four→Five (`al_inspectpage` added), Root Cause strengthened, path placeholder neutralised; legacy file retired; TM #57 added to articles INDEX (Other 26→27, Total 183→184). |
| v1.2.21 | 2026-06-26 | Template v2.28.0 — Dedicated rule file pattern: TM #83 + `dedicated_rule_vs_amend.md` (18th rule) + Copilot mirror `dedicated-rule-vs-amend.instructions.md`. |
| v1.2.20 | 2026-06-26 | Template v2.27.0 — Dead version gate fix. All `.github/AI_INIT.md` / `.github/AI_UPDATE.md` references corrected to `docs/instructions/`; shutdown SKILL.md version-bump paths fixed. |
| v1.2.19 | 2026-06-26 | Template v2.26.0 — Dedicated AL/BC Serena rule added. New `al_bc_serena.md` (17th rule) + Copilot mirror `al-bc-serena.instructions.md`; pointer line in `SERENA_VS_EXPLORE_INVESTIGATION_PATTERN.md`. |
| v1.2.18 | 2026-06-25 | Template v2.25.0 — Cross-repo guard added. New `cross_repo_guard.md` (16th rule); `CLAUDE.md §Cross-Repo Guard` section added; guardrail #22 in `copilot-instructions.md`; escape-hatch clause removed from Copilot surfaces. TM #82. |
| v1.2.17 | 2026-06-25 | Template v2.24.0 — MCP tool selection rule replaced. KB-First loop (mcp_tools.md §KB-First Response Loop) and CLAUDE.md §Knowledge-First Response Protocol REMOVED. New agnostic check in task_assessment.md: scan tool descriptions, try best fit. See TM #81. |
| v1.2.16 | 2026-06-25 | Template v2.23.0 — knowledge-mcp-server: configurable similarity thresholds, rescan progress bar, delete-from-disk, per-doc quality scan, article dates in pair table. KB articles 187→181. |
| v1.2.15 | 2026-06-24 | Template v2.22.0 — rules count 14→15 (added `task_assessment.md`); AI_INIT rule count and report line updated. |
| v1.2.14 | 2026-06-24 | Template v2.20.0 — rules count 12→14 (added `branch_before_edit.md`, `violation_response.md`); skills count 5→6 (added `discussion/SKILL.md`). |
| v1.2.13 | 2026-06-23 | Template v2.19.0 — PR merge approval rule added to `.claude/rules/pr_merge_approval.md` and `copilot-instructions.md`. Never merge a PR without explicit user instruction. Rule count 11 → 12 (was stale at 9). Serena active-project note added to `mcp_tools.md`. |
| v1.2.12 | 2026-06-16 | Template v2.18.0 — Default Work Mode meta-rule added. After init, verify CLAUDE.md contains `## Default Work Mode` section with three-tier hierarchy (MCP → agents → inline). |
| v1.2.11 | 2026-06-16 | Template v2.17.0 — KB-first response SOP added. After init, verify `mcp_tools.md` contains `§KB-First Response Loop` and CLAUDE.md contains `## Knowledge-First Response Protocol`. |
| v1.2.10 | 2026-06-15 | Template v2.15.3 — article quality post-audit complete; article-auditor and article-writer agents available in `.claude/agents/`; 95.3% of KB articles score 80-100. |
| v1.2.9 | 2026-06-14 | Template v2.15.1 — reviewed and verified. KB articles now live in docs/articles/ subdirs; docs/knowledge/knowledge/ retains only internal meta-files. |
| v1.2.8 | 2026-06-14 | Template v2.14.0 — added AL LSP MCP detection to Step 4: if `al-lsp-mcp-server/` exists, offer to configure the bridge after `install.ps1` is run. |
| v1.2.7 | 2026-06-14 | Template v2.13.0 — added AL MCP detection to Step 2: auto-detect AL projects via `.al` files or `app.json` dependencies; opt-in offer with exact `.mcp.json` entry; opt-out writes `CLAUDE.local.md` fallback note. |
| v1.2.6 | 2026-06-14 | Reviewed and verified for template v2.12.0. AL Language Server MCP now fully documented: `docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md` (15-tool reference) and `docs/knowledge/knowledge/AL_LANGUAGE_SERVER_MCP.md` (KB article). `.claude/rules/mcp_tools.md` now includes al-language-server ToolSearch line and table row. |
| v1.2.5 | 2026-06-07 | Added discussion-first guardrail for multi-system changes. |
| v1.2.4 | 2026-06-07 | Added Required MCP Pre-flight Tools section (Sequential, Knowledge, Serena mandate). |
| v1.2.3 | 2026-06-02 | Reviewed and verified for template v2.10.1. |
| v1.2.2 | 2026-05-31 | Reviewed and verified for template v2.7.8. |
| v1.2.1 | 2026-05-31 | Reviewed and verified for template v2.7.8. No prompt changes. |
| v1.2.0 | 2026-05-28 | Added Windows callout in Step 3 for `statusLine.command` / `hooks.*.command` shape (forward slashes, `powershell` not `pwsh`, `$input \| Out-String` for PowerShell stdin). |
| v1.1.0 | 2026-05-27 | Added structured fallback questionnaire, error recovery, settings.json tuning, CLAUDE.local.md guidance, fixed skill invocation syntax. |
| v1.0.0 | 2026-05-27 | Initial Claude Code initialization prompt with placeholder population, CLAUDE.md setup, MCP configuration, and local override setup. |

> **Important:** This changelog tracks the **Claude Code initialization prompt file** itself.
> The overall template release version is tracked in `TEMPLATE_CHANGELOG.md`.

> **How to use**: In Claude Code, run:
> ```
> Read .claude/AI_INIT.md and initialize this project for Claude Code.
> ```
>
> Claude will populate CLAUDE.md placeholders, configure your local environment,
> and verify the .claude/ structure is ready for development.

## Prerequisites

- The project must already have been initialized with `docs/instructions/AI_INIT.md` (i.e., `.github/copilot-instructions.md` YAML block is populated)
- OR you must have project metadata available to provide placeholder values (see Fallback Questionnaire below)

## Safe Default Run

This initialization is **non-destructive by default**:
- Reads existing config to auto-detect values
- Populates CLAUDE.md placeholders
- Creates CLAUDE.local.md from example (if not exists)
- Reports changes without deleting anything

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
> **Canonical gate**: `.claude/rules/task_assessment.md §Trigger 1` — the single source of truth for task-start tool selection. See **TM #81** for the full diagnosis.

---

## Required MCP Pre-flight Tools (Operational Mandate)

Before any non-trivial action during and after initialization, check available specialized tools and try the best fit first. The table below shows the most common tools — new MCPs added to the project follow the same pattern: read the description, try if it fits.

| Tool | When to use | Purpose |
|------|------------|---------|
| `search_knowledge` | Before forming a response on any unfamiliar topic | Pre-flight KB check — confirms whether the KB has coverage |
| `sequential-thinking` | Before any multi-file change, spec, or implementation | Forces structured planning before acting |
| Serena (`find_symbol`, `get_symbols_overview`) | For code navigation and edits | Preferred over Grep/Read on source code |

These apply throughout every development session, not just during initialization. If the knowledge MCP server is not yet running, fall back to `docs/CONTENT_MAP.md` and `docs/articles/INDEX.md`.

Full task-start gate: `.claude/rules/task_assessment.md`. KB lookup guardrail (max 3/response): `.claude/rules/mcp_tools.md §KB Lookup Guardrail`.

---

## MCPs Configured in This Template

MCP servers registered in `.mcp.json` by default:

| MCP | Endpoint | Purpose |
|-----|----------|---------|
| `knowledge` | machine-specific — see `docs/instructions/AI_INIT.md §Knowledge MCP Server Endpoints` | KB lookup (patterns, workarounds, teachable moments, HOW_TO guides) |
| `sequential-thinking` | stdio (npx) | Structured reasoning before multi-step plans |
| `serena-<project-name>` | localhost:9128 | Project-scoped code navigation; key is `serena-` + your repo name |

As of `knowledge-mcp-server` v3.3.0, the `knowledge` server also exposes a
`propose_article(filename, content_base64)` tool — any agent with MCP access, including one
with no filesystem access to this repo, can submit a new `.md` article for admin review.
Nothing proposed is indexed or searchable until a human admin reviews and confirms it via
the dashboard's **Staging** tab. No separate MCP registration is needed — it's the same
`knowledge` entry.

AL language server MCPs (`al-language-server`, `al-lsp`) are AL/BC opt-in — Step 4 covers setup.

For per-session routing guidance and the KB lookup guardrail, see `.claude/rules/mcp_tools.md`.

---

## Claude Code Initialization Task

You are configuring Claude Code for a project created from the **New-Project-Template**.
Work through the steps below in order. Do the actual work — do not just describe what you would do.

**Error Recovery Rule**: After each step, verify it succeeded. If verification fails, report what went wrong and retry once. If it fails again, ask the user for guidance before proceeding.

---

## 🔐 Guardrails

| Guardrail | Pass Condition |
|-----------|----------------|
| Placeholder Completion | No `{{PLACEHOLDER}}` tokens remain in `CLAUDE.md` |
| Structure Integrity | All expected `.claude/` directories and files exist |
| MCP Validity | `.mcp.json` is valid JSON with at least `sequential-thinking` configured |
| No Overwrite | Do not overwrite `CLAUDE.local.md` if it already exists |
| Settings Tuned | `settings.json` allow list includes project-specific commands |
| Discussion-first | For any change touching >1 subsystem: research/discussion phase completed before spec was written. Used `search_knowledge` + `sequentialthinking` + Explore agents to trace the spine concept through all consumers. See TM #1 and `SPINE_CONCEPT_PROPAGATION_PATTERN.md`. |
| No Fabrication | No file path, function name, endpoint, or package name cited without first verifying via Read, Glob, Grep, or a symbol tool. Uncertainty → state "unverified" before citing. |

---

## Step 1: Read Project Configuration

Read these files to gather project values:
1. `.github/copilot-instructions.md` — extract the `## 📋 Project Configuration` YAML block
2. `.github/template-config.json` — cross-reference placeholder values
3. `README.md` — project name and description

Extract values for:
- `PROJECT_NAME`, `PROJECT_DESCRIPTION`, `LANGUAGE`, `FRAMEWORK`, `DATABASE`
- `ARCHITECTURE_PATTERN`, `TECH_STACK`, `GUI_FRAMEWORK`
- `TARGET_AUDIENCE`, `DEPLOYMENT_MODEL`

### If values are missing — Fallback Questionnaire

If `.github/copilot-instructions.md` still has `{{PLACEHOLDER}}` values OR the file doesn't exist, ask the user these questions **one at a time**:

1. "What is the project name?"
2. "Describe the project in one sentence."
3. "What is the primary programming language?" (suggest: Python, TypeScript, C#, Java, Go, AL, Rust)
4. "What framework are you using?" (suggest based on language, e.g., FastAPI/Django for Python, Next.js/Express for TS)
5. "What database does this project use?" (suggest: PostgreSQL, SQLite, SQL Server, MongoDB, None)
6. "What is the architecture pattern?" (suggest: Layered, Clean, MVC, Microservices, Monolith)
7. "Who is the target audience?" (e.g., developers, business users, internal team)
8. "How is this deployed?" (suggest: Docker, Cloud, Desktop, On-Premise)

**Do NOT ask all at once.** Ask one, wait for answer, then ask next. Skip questions where the answer can be reliably inferred from existing files (e.g., `package.json` → TypeScript/Node.js).

---

## Step 2: Populate CLAUDE.md

Replace all `{{PLACEHOLDER}}` tokens in `CLAUDE.md` with the values gathered in Step 1.

### Quick Commands Section

Replace the `## Quick Commands` TODO comment with actual commands based on detected language:

| Language | Build | Test | Lint |
|----------|-------|------|------|
| Python | `pip install -e .` | `pytest` | `pylint src/` or `ruff check .` |
| TypeScript | `npm run build` | `npm test` | `npm run lint` |
| C# | `dotnet build` | `dotnet test` | `dotnet format --check` |
| Java | `mvn package` | `mvn test` | `mvn checkstyle:check` |
| Go | `go build ./...` | `go test ./...` | `golangci-lint run` |
| AL | `alc.exe /project:.` | N/A | CodeCop (built-in) |

If a `Makefile`, `Taskfile.yml`, or `justfile` exists, use those commands instead.

### Project-Specific Notes Section

Replace the `## Project-Specific Notes` TODO comment with actual detected info:
- Main entry point (e.g., `src/main.py`, `src/index.ts`, `Program.cs`)
- Key directories (scan for `src/`, `lib/`, `app/`, `tests/`, etc.)
- Environment variables (check `.env.example`, `docker-compose.yml`, or config files)
- Local dev URLs (check `package.json` scripts, `docker-compose.yml` ports)

### Verification

After editing, run: `grep -c '{{' CLAUDE.md` — expect **0**. If not 0, identify remaining placeholders and ask user for values.

---

## Step 3: Tune settings.json Allow List

Read `.claude/settings.json` and add language-specific commands to the `allow` list if missing:

| Language | Commands to Allow |
|----------|-------------------|
| Python | `Bash(python *)`, `Bash(pip install *)`, `Bash(ruff *)` |
| TypeScript/JS | `Bash(npx *)`, `Bash(node *)` |
| C# | `Bash(dotnet *)` |
| Java | `Bash(mvn *)`, `Bash(gradle *)` |
| Go | `Bash(go *)` |
| Rust | `Bash(cargo *)` |
| AL | `Bash(alc.exe *)` |

**Rules:**
- Only ADD entries — never remove existing ones
- Keep the deny list unchanged
- If a command is already covered by an existing pattern (e.g., `Bash(dotnet test *)` covers `dotnet`), don't add a broader rule that weakens security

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

---

## Step 3.5: Configure Status Line (Windows — skip if already set)

Check `~/.claude/settings.json` (i.e. `C:/Users/<USER>/.claude/settings.json`) for a `statusLine` key.

**If `statusLine` is absent**, do the following — otherwise skip this step entirely.

1. **Copy the template script** from `.claude/templates/statusline-command.ps1` to `C:/Users/<USER>/.claude/statusline-command.ps1` (create the `~/.claude/` directory if needed).

2. **Add `statusLine` and `hooks.Stop`** to `~/.claude/settings.json`:

```json
{
  "statusLine": {
    "type": "command",
    "command": "powershell -NoProfile -File C:/Users/<USER>/.claude/statusline-command.ps1"
  },
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "powershell -NoProfile -Command \"[System.Media.SystemSounds]::Asterisk.Play(); Start-Sleep -Milliseconds 500\""
          }
        ]
      }
    ]
  }
}
```

Replace `<USER>` with the actual Windows username (read from `$env:USERNAME` or the home directory path).

Also mirror the same `statusLine` and `hooks` block into the project's `.claude/settings.json`.

**Windows rules (must follow — see `CLAUDE_CODE_STATUSLINE_WINDOWS_PATTERN.md`):**
- Use `powershell` not `pwsh`
- Use forward slashes in the script path
- Do NOT use `~` — write the full absolute path

### Verification
```powershell
# Run from Git Bash to test end-to-end before restarting Claude Code:
echo '{"workspace":{"current_dir":"C:/path/to/repo"},"model":{"display_name":"Sonnet 4.6"},"context_window":{"used_percentage":42},"cost":{"total_cost_usd":0.05,"total_duration_ms":120000}}' \
  | powershell -NoProfile -File C:/Users/<USER>/.claude/statusline-command.ps1
# Expected: 2-3 lines of output with emoji, colors, and correct values
```

---

## Step 3.6: (Optional) Enable Per-User Injection Hooks

**Opt-in — skip unless the user asks for it.** This template ships two `UserPromptSubmit`
injection hooks that live in gitignored `.claude/settings.local.json` and are **not** active by
default — an untouched checkout ships neither enabled. Both can be registered together as
sibling entries under one `UserPromptSubmit` group.

**Tool-routing map** — force-injects a compact "what tool for what" guide into context on every
prompt, countering the well-documented tendency (TM #73/#81/#104) to default to `Grep`/`Read`
over better-suited specialized MCP tools. To enable: run `/sync-tool-map` once to generate the
per-user map (`.claude/tool-map.local.json`), then register the `UserPromptSubmit` hook exactly
as documented in **`docs/articles/tools/TOOL_ROUTING_MAP.md`** — that article carries the
precise `settings.local.json` block, the fail-open contract, and the Windows PowerShell rules.
Do not duplicate that setup here.

**Git-state banner** — injects a one-line live git-state banner (protected branch, dirty
working tree, unpushed commits, detached HEAD, or no upstream) into context on every prompt,
silent when the branch is clean and in sync. Counters `.claude/rules/branch_before_edit.md` —
this repo's most-violated rule, by editing on `main` because the branch check was forgotten. To
enable: register the `UserPromptSubmit` hook exactly as documented in
**`docs/articles/tools/GIT_STATE_BANNER.md`** — that article carries the precise
`settings.local.json` block (shown as a sibling entry alongside the tool-map hook, not a
replacement) and the `$Protected`/`$AlwaysShowBranch` edit points. Do not duplicate that setup
here.

If the user doesn't ask for either, just note they're available and move on. (Once a tool map
exists, `/initialize` reports whether it's current or stale at every session start — see the
skill's step 6.)

---

## Step 4: Configure Local Environment

1. **Create `CLAUDE.local.md`** from `CLAUDE.local.md.example` (only if it doesn't already exist):

   Based on detected language/framework, uncomment and populate:
   - **Python**: Database URL, virtual env path, dev server port
   - **TypeScript/Node**: Package manager preference, dev server URLs
   - **C#/.NET**: Solution path, launchSettings ports
   - **Java**: Maven/Gradle preference, JDK version
   - **Any**: Editor preference, OS, current focus area

   If you cannot detect specific values, leave sections commented with a `# TODO:` marker.

2. **Verify `.mcp.json`** is valid JSON and `sequential-thinking` server is configured.

   > **⚠️ Scope**: `.mcp.json` is project-scoped (checked into source control). Modifying it here during `/initialize` is intentional one-time setup. In all future sessions, agents must NOT auto-modify `.mcp.json` without explicit user confirmation — see AI_UPDATE.md `§🔐 Guardrails → .mcp.json Guard`.

   - If `.mcp.json` is missing or invalid: create it from this template:
     ```json
     {
       "mcpServers": {
         "sequential-thinking": {
           "type": "stdio",
           "command": "npx",
           "args": ["-y", "@modelcontextprotocol/server-sequential-thinking"]
         }
       }
     }
     ```
   - If a `knowledge-mcp-server/` directory exists at the repo root, **ask the user before configuring it**:
     > "A Knowledge MCP server is included in this template. It indexes project docs for semantic search. Would you like to enable it? (y/n)"
     - **If yes**: add the entry to `.mcp.json` and remind user to run `knowledge-mcp-server/install.ps1` (first time) then `start.ps1` before using it. Claude Code must be restarted after the server starts for `mcp__knowledge__*` tools to appear.
       ```json
       "knowledge": {
         "type": "http",
         "url": "http://127.0.0.1:9130/mcp"
       }
       ```
     - **If no**: do NOT add the entry. Add a note to `CLAUDE.local.md`:
       ```
       # Knowledge MCP: opted out during init
       # Fallback: use docs/CONTENT_MAP.md and docs/articles/INDEX.md for knowledge lookups
       ```
       This way future sessions don't need to ask again — the note in CLAUDE.local.md explains the decision.

   - **AL Language Server MCP**: Check whether the repo contains `.al` source files or an `app.json` whose `"dependencies"` array contains an entry with `"name": "Application"` (the BC base app) — if so, it is an AL/Business Central project.
     - **If AL project AND `al-language-server` is missing from `.mcp.json`**:
       > "This looks like an AL/Business Central project. The AL Language Server MCP adds symbol search, compilation, diagnostics, and page inspection. Would you like to add it? (requires AL Language extension ≥ 17.0 in VS Code)"
       - **If yes**: add the entry to `.mcp.json` and restart Claude Code. No separate install — the entry works as long as the VS Code AL extension (`ms-dynamics-smb.al`) is installed.
         ```json
         "al-language-server": {
           "command": "al",
           "args": ["launchmcpserver"],
           "disabled": false,
           "alwaysAllow": []
         }
         ```
       - **If no**: skip. Add to `CLAUDE.local.md`:
         ```
         # AL Language Server MCP: opted out
         # Fallback: use Grep/Glob for AL symbol search; compile via alc.exe
         ```
     - **If already present**: confirm `"disabled": false`. No action needed.
     - **If not an AL project**: skip entirely.

   - **AL LSP MCP Bridge**: Check whether an `al-lsp-mcp-server/` directory exists at the repo root.
     - **If present AND `al-lsp` is missing from `.mcp.json`**:
       > "An AL LSP MCP bridge is included in this project. It provides go-to-definition, find-references, hover, rename, and type hierarchy via `al launchlspserver`. One-time setup: run `.\al-lsp-mcp-server\install.ps1`. Would you like to add the `.mcp.json` entry now? (y/n)"
       - **If yes**: add the entry and remind user to set `AL_LSP_PROJECTS` to their AL project path:
         ```json
         "al-lsp": {
           "type": "stdio",
           "command": ".\\al-lsp-mcp-server\\.venv\\Scripts\\al-lsp-mcp.exe",
           "args": [],
           "disabled": true,
           "alwaysAllow": [],
           "env": {
             "AL_LSP_PROJECTS": "",
             "AL_LSP_PACKAGE_CACHE": "",
             "AL_LSP_WORKSPACE_FILE": "",
             "AL_LSP_ALTOOL": "al",
             "AL_LSP_LOG_LEVEL": "Normal"
           }
         }
         ```
         Set `disabled: true` until the user sets `AL_LSP_PROJECTS` and runs `install.ps1`.
         Full reference: `docs/articles/tools/AL_LSP_MCP_SERVER.md`
       - **If no**: skip. Add to `CLAUDE.local.md`:
         ```
         # AL LSP MCP Bridge: opted out during init
         # Fallback: use al-language-server MCP (al_symbolsearch) for symbol lookup
         ```
     - **If already present**: confirm `AL_LSP_PROJECTS` is set. No action needed.
     - **If directory absent**: skip entirely.

3. **Optional — Suggest additional MCP servers** (do NOT auto-install, just suggest):
   - If `knowledge-mcp-server/` directory exists → confirm entry is in `.mcp.json` (see above); remind user to start the server with `knowledge-mcp-server/start.ps1` before using `mcp__knowledge__*` tools. On low-spec machines suggest `.\start.ps1 --no-watch --fts-only` to minimise RAM/CPU usage.
   - If `package.json` has database dependencies → suggest database MCP
   - If heavy GitHub usage → suggest adding GitHub MCP to `~/.claude.json`
   - Present suggestions as "you may want to add X" — user decides

4. **MCP server convenience scripts** (Windows only):

   Ask the user: *"Do you have Start/Stop scripts for your MCP servers (Serena, Knowledge MCP) in a convenient location like Desktop or Documents? Would you like me to create or update them?"*

   **Knowledge MCP** (if `knowledge-mcp-server/` exists in this repo):
   - Ask where they keep startup scripts (e.g. next to `Start-Serena.ps1`)
   - Create `Start-KnowledgeMCP.ps1` at that location using the in-repo `knowledge-mcp-server/start.ps1` as the template
   - Create `Stop-KnowledgeMCP.ps1` at that location using the in-repo `knowledge-mcp-server/stop.ps1` as the template
   - In both copies: set `$knowledgeDir` to the absolute path of `knowledge-mcp-server/` and `$venv` to `$knowledgeDir\.venv`
   - The in-repo scripts are the canonical source — convenience copies are just shortcuts

   **Serena** (if the user uses Serena MCP):
   - Ask where `Start-Serena.ps1` lives (if it already exists, offer to update it)
   - Both start scripts must use `-PassThru` on `Start-Process` and loop on `Get-NetTCPConnection` + process-alive check instead of a hard time cap — the server may take variable time to initialize
   - Both stop scripts must: self-elevate via `RunAs` if not already Admin, kill the port-owner AND its parent process (MCP servers often run as a parent/child pair where the child owns the port; killing only the child leaves the parent alive)

   **Script quality checklist** (apply to any new or existing start/stop script):
   - [ ] Start: uses `Get-NetTCPConnection` not `netstat` for port check
   - [ ] Start: uses `-PassThru` so the process can be monitored
   - [ ] Start: loops until port opens OR process exits (no hard time cap)
   - [ ] Stop: self-elevates if not Admin (`[WindowsPrincipal]::IsInRole(Administrator)`)
   - [ ] Stop: kills port-owner AND its parent (if parent is not a system process)

---

## Step 5: Verify Structure

Confirm all expected files exist:

```
.claude/
├── settings.json          ✅ (with project-specific allow entries)
├── agents/                ✅ (9 files)
├── rules/                 ✅ (27 files)
└── skills/                ✅ (12 directories with SKILL.md)
CLAUDE.md                  ✅ (no remaining {{PLACEHOLDER}} tokens)
CLAUDE.local.md            ✅ (created or already existed)
.mcp.json                  ✅ (valid JSON)
```

Run verification commands (use Claude Code's built-in bash, or Git Bash on Windows):
```bash
# Count agents (expect 9)
ls .claude/agents/*.md | wc -l

# Count rules (expect 27)
ls .claude/rules/*.md | wc -l

# Count skills (expect 12 SKILL.md files)
find .claude/skills -name "SKILL.md" | wc -l

# Check no placeholders remain
grep -c '{{' CLAUDE.md    # expect 0

# Validate JSON (use python3 if python is not available)
python -c "import json; json.load(open('.mcp.json')); print('✅ valid')"
```

**If any check fails:** Report which check failed, what was found vs expected, and retry the relevant step. If retry fails, ask user.

### Step 5g — Verify `.claude/rules/task_assessment.md` exists

```bash
ls .claude/rules/task_assessment.md
```

If missing: the pre-task assessment gate rule was not applied. Copy from TM #79 article or create with content from `.claude/rules/task_assessment.md` in a correctly-applied project.

---

## Step 6: Report

Provide a summary:

```markdown
## Claude Code Initialization Complete ✅

**Project**: [name]
**Language**: [language]
**Framework**: [framework]

### Files Modified
- CLAUDE.md — placeholders populated, commands configured
- .claude/settings.json — allow list tuned for [language]

### Files Created
- CLAUDE.local.md (from example template)

### Structure Verified
- ✅ 9 agents, 27 rules, 12 skills
- ✅ settings.json, .mcp.json valid
- ✅ 0 remaining placeholders

### Ready to Go
Your Claude Code environment is configured. To start working:
1. Review CLAUDE.md for accuracy — edit anything that looks wrong
2. Customize CLAUDE.local.md with your personal preferences
3. Start your first session: "Read SESSION_LOG.md and begin working on [task]"

### Optional Enhancements
- Add project-specific MCP servers to ~/.claude.json
- Tune agent models (opus for complex work, haiku for simple tasks)
- Add custom rules in .claude/rules/ for project-specific patterns
```
