# 🤖 AI Project Initialization

> **VERSION_TAG:** `AI_INIT_v2.1.99`
> **LAST_UPDATED:** `2026-07-07`

## Version Verification (Mandatory Before Running This Prompt)

Use this exact mechanism to verify whether your local initialization instructions are current:

1. Read the first 40 lines of:
   - `docs/instructions/AI_INIT.md`
   - `docs/instructions/AI_UPDATE.md`
1. Extract each tag using this regex:
   ```regex
   ^> \*\*VERSION_TAG:\*\* `(AI_(INIT|UPDATE)_v[0-9]+\.[0-9]+\.[0-9]+)`$
   ```
   Example valid line: `> **VERSION_TAG:** \`AI_INIT_v2.1.1\`\`
1. Confirm both files include:
   - A `VERSION_TAG`
   - A `## Changelog` section
1. Compare semantic versions:
   - If `AI_UPDATE` is newer than the version you previously used, run `AI_UPDATE.md` first
   - If either tag is missing or malformed, stop and report a guardrail failure

## Changelog

| Version | Date       | Changes                                                                                                                                                             |
| ------- | ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| v2.1.99 | 2026-07-07 | Template v2.49.55 — Fixed 3 below-quality-threshold KB articles (all now 100/A): TM #100/#102 each had a leftover stray metadata line before their real H1 (removed); TM #109 was missing a `## Fix Applied` section (added). No changes needed in this file itself beyond this row; no MCP config or init checklist count changes. |
| v2.1.98 | 2026-07-07 | Template v2.49.54 — `branch_before_edit.md` violated a 5th time, inside `/housekeeping` itself: its only branch check lived at the commit step, but earlier steps already write files. Added an explicit branch-check line right after Step 1 in `.claude/skills/housekeeping/SKILL.md` and its Copilot mirror; logged as the 5th occurrence in `branch_before_edit.md` + mirror. No changes needed in this file itself beyond this row; no MCP config or init checklist count changes. |
| v2.1.97 | 2026-07-07 | Template v2.49.53 — New TM #109: background-process markdown corruption (paragraph-splitting + escaped bold) caught by reading a diff's content, not just its stat, before committing. No changes needed in this file itself beyond this row; no MCP config or init checklist count changes. |
| v2.1.96 | 2026-07-06 | Template v2.49.52 — Reviewed new KB articles ported from downstream repos: rejected a duplicate TM, resolved a TM #106/#107 numbering collision, and fixed 3 live bugs the articles exposed in this repo's own `.github/hooks/` configs (bare-path command fields, deny-via-`exit 1`) and Claude Code hook docs (missing `${CLAUDE_PROJECT_DIR}`). New TM #106/#107/#108 + `COPILOT_CLI_HOOKS_SCHEMA_AND_CONTRACT.md` + `AL_TESTPAGE_MODALPAGEHANDLER_STANDARDDIALOG_PATTERN.md`. No changes needed in this file itself beyond this row; no MCP config or init checklist count changes. |
| v2.1.95 | 2026-07-06 | Template v2.49.51 — New TM #105 (fail-open fix swallowed deliberate denies, from PR #404's review). `.claude/skills/shutdown/SKILL.md` + Copilot mirror gained an inline branch-check reminder after a 4th `branch_before_edit.md` violation occurred inside that exact step. No changes needed in this file itself beyond this row; no MCP config or init checklist count changes. |
| v2.1.94 | 2026-07-06 | Template v2.49.50 — Copilot `.github/hooks/` gained a generic `block-main-commits` hook (preToolUse deny while on `main`) plus two illustrative example hooks (`localization-guard`, `test-existence-check`, shipped inert as `.json.example`) ported from a downstream project. Fixed 3 real bugs in `check-secrets.{ps1,sh}` found during that port (wrong tool-name filter, wrong deny-field names, `.sh` fail-closed on missing python3) and a `$repoRoot` off-by-one in the new example `.ps1` scripts. **Reminder**: the example hooks ship inert — copy `*.json.example` to `.json` and edit the hardcoded path patterns before they do anything; see `.github/hooks/README.md`. No changes needed in this file itself beyond this row; no MCP config or init checklist count changes. |
| v2.1.93 | 2026-07-06 | Template v2.49.49 — Knowledge MCP v3.4.2: fixed quality Scan tab Before/After always showing empty/"new" for edited documents. `build_index()`'s watchdog re-index deletes and re-inserts each changed file's `documents` row, which reset `quality_score` to `NULL` on every edit; `indexer.py` now carries the old score forward by filepath before the delete and restores it after the insert. No changes needed in this file itself; no MCP config or init checklist count changes. |
| v2.1.92 | 2026-07-06 | Template v2.49.48 — Fixed 13 below-quality-threshold KB articles (mdformat GFM pass, restructured 4 TM headers off a CommonMark Setext-heading trap, 3 code-fence language tags, one `## Use Cases` → `## When to Use` rename) and a `format_checker.py` Doc Type label parser bug. No changes needed in this file itself; no MCP config or init checklist count changes. |
| v2.1.91 | 2026-07-06 | Template v2.49.47 — New opt-in `UserPromptSubmit` hook `inject-knowledge-mcp-health.ps1`: reads probe target(s) from `.mcp.json`, probes each knowledge http server's `/about` endpoint with a 1s timeout, warns if any is unreachable (silent when healthy). No changes needed in this file itself; no MCP config or init checklist count changes. |
| v2.1.90 | 2026-07-06 | Template v2.49.46 — Two new opt-in `UserPromptSubmit` hooks: paused-task banner + version-drift detector. `compaction_stop.md` + Copilot mirror document the new `▶ RESUMED:` marker; `housekeeping/SKILL.md` + mirror updated to recognize it. No changes needed in this file itself; no MCP config or init checklist count changes. |
| v2.1.89 | 2026-07-06 | Template v2.49.45 — New KB article `docs/articles/tools/DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` (Pattern), generalizing the tool-map/git-state injection hooks. Indexed in `docs/articles/INDEX.md` (Patterns 50→51, Total 228→229) and cross-linked in `docs/CONTENT_MAP.md`. No changes needed in this file itself; no MCP config or init checklist count changes. |
| v2.1.88 | 2026-07-06 | Template v2.49.44 — Reviewer agent bumped to `model: opus`; `CLAUDE.md` Available Agents table updated; new model-tier rule section in `review_mode_selection.md` + Copilot mirror. No changes needed in this file itself; no MCP config or init checklist count changes. |
| v2.1.87 | 2026-07-06 | Template v2.49.43 — Fixed two deferred PR #378 findings in `knowledge-mcp-server`: staging folder-picker client-side empty/root guard, `propose_article` base64 whitespace-strip before decode. No changes needed in this file itself; no MCP config or init checklist count changes. |
| v2.1.86 | 2026-07-06 | Template v2.49.42 — Fixed Knowledge References Audit CI gap (27 articles added to CONTENT_MAP.md), watchdog latency docs (5 stale "~2s" instances), and INDEX.md Statistics drift (Best Practices 116→114, Other 37→53, Total 219→228). No changes needed in this file itself; no MCP config or init checklist count changes. |
| v2.1.85 | 2026-07-06 | Template v2.49.41 — Fixed `.github/copilot-instructions.md`'s stale Template Version footer (2.24.0 → 2.49.41) and added it as a 5th tracked file in `changelog_version_update.md` + Copilot mirror. No changes needed in this file itself beyond this row; no MCP config or init checklist count changes. |
| v2.1.84 | 2026-07-06 | Template v2.49.40 — Reviewed and verified; no changes needed in this file (PENDING_NOTES capture + `branch_before_edit.md` Source-section annotation; no MCP config or init checklist count changes). |
| v2.1.83 | 2026-07-05 | Template v2.49.39 — Reviewed and verified; no changes needed in this file (Knowledge MCP v3.4.1 re-authored the default topic cards' text + added a migration; no MCP config or init checklist count changes). |
| v2.1.82 | 2026-07-05 | Template v2.49.38 — TM concise-pair backfill: 20 new companion files in `docs/teachable-moments/` (TM #57, #68, #70–#85, #97, #98). No new rule/skill/agent/instruction file; no MCP config changes; no init checklist count changes. |
| v2.1.81 | 2026-07-05 | Template v2.49.37 — Git-state injection hook: new tracked, opt-in `.claude/hooks/inject-git-state.ps1` (sibling to `inject-tool-map.ps1`) + `docs/articles/tools/GIT_STATE_BANNER.md`. Step 4d's "Related optional feature" paragraph extended with a parallel short note for the git-state banner (Claude Code-only, opt-in, same honest framing). No new MCP server registration; no init checklist count changes. |
| v2.1.80 | 2026-07-05 | Template v2.49.36 — Tool-routing-map Stage Core implemented: new `sync-tool-map` skill (12th) + Copilot mirror. `/initialize` gains a read-only tool-map staleness check (new step 6, `tool_names` set-diff of `.claude/tool-map.local.json`; silent when no map exists). Step 4d gains an optional (opt-in) tool-routing-map pointer with an explicit Claude-Code-only auto-injection caveat. No new MCP server registration; no init checklist count changes otherwise. |
| v2.1.79 | 2026-07-05 | Template v2.49.35 — Reviewed and verified; no changes needed in this file (new pending spec + new KB article, no MCP config or init checklist count changes). |
| v2.1.78 | 2026-07-05 | Template v2.49.34 — Reviewed and verified; no changes needed in this file (TM #104 + `task_assessment.md`/mirror amendment don't touch MCP config or init checklist counts). |
| v2.1.77 | 2026-07-05 | Template v2.49.33 — Knowledge MCP v3.4.0: new Benefits tab in the dashboard's Docs pill bar. No new MCP server registration needed, existing `knowledge` entry covers it; no init checklist count changes. |
| v2.1.76 | 2026-07-05 | Template v2.49.32 — Reviewed and verified; no changes needed in this file (TM #103 + `task_assessment.md`/mirror amendment don't touch MCP config or init checklist counts). |
| v2.1.75 | 2026-07-05 | Template v2.49.31 — Reviewed and verified; no changes needed in this file (3 new TM articles + `list_pending_work.md`/`no_fabrication.md` amendments don't touch MCP config or init checklist counts). |
| v2.1.74 | 2026-07-05 | Template v2.49.30 — Reviewed and verified; no changes needed in this file (fix was in `.claude/rules/branch_before_edit.md` + `knowledge-mcp-server/OVERVIEW.md`). |
| v2.1.73 | 2026-07-04 | Template v2.49.29 — `§Knowledge MCP Server Endpoints` now describes the new `propose_article` MCP tool (knowledge-mcp-server v3.3.0) — any agent with MCP access, including one with no filesystem access to this repo, can submit an article for admin review via the dashboard's Staging tab. |
| v2.1.72 | 2026-07-04 | Template v2.49.28 — Reviewed and verified; no changes needed in this file (fix was in `docs/instructions/AI_UPDATE.md` Execution Checklist counts: Step 5e 6→11, Step 5f 27→38). |
| v2.1.71 | 2026-07-04 | Template v2.49.27 — AI_UPDATE.md staleness audit (see `.claude/AI_UPDATE.md`/`docs/instructions/AI_UPDATE.md` for details); no changes needed in this file. |
| v2.1.70 | 2026-07-04 | Template v2.49.26 — knowledge-local/knowledge MCP routing duplication (4 files) collapsed to one capability-level line/row each; new `§Knowledge MCP Server Endpoints` section added to this file. Migration Checklist item is recommendation-only (ask downstream user first). |
| v2.1.69 | 2026-07-04 | Template v2.49.25 — remaining stale counts in AI_INIT.md's Step 5 checklist fixed: skills 6→11 (directories + "expect N SKILL.md" comment); summary line "9 agents, 15 rules, 6 skills" → "9 agents, 27 rules, 11 skills". No Copilot-side mirror needed — checklist doesn't exist there. |
| v2.1.68 | 2026-07-04 | Template v2.49.24 — new `skill_mirror_sync.md` rule (26th→27th) + Copilot mirror: every `.claude/skills/` change must check/update its Copilot equivalent in the same commit; stale rules-count checklist in AI_INIT.md fixed. |
| v2.1.67 | 2026-07-04 | Template v2.49.23 — `/clarify` empty `allowed-tools:` fixed (broke Copilot parsing); missing Copilot mirror added (`.github/skills/clarify/`), closing a gap `focus-mode.instructions.md` already depended on. |
| v2.1.66 | 2026-07-04 | Template v2.49.22 — Copilot `session-startup.prompt.md`/`session-shutdown.prompt.md` get an additive notes-parity mirror (pending-notes read + light housekeeping check), matching Claude's `/initialize` + `/shutdown`. |
| v2.1.65 | 2026-07-04 | Template v2.49.21 — `/initialize` pending-notes wording made generic (was only naming 2 of 6 `/note` tags). |
| v2.1.64 | 2026-07-04 | Template v2.49.20 — `.github/prompts/housekeeping.prompt.md` Copilot mirror gets the Step 3a stale-notes audit that was missing since v2.49.17. |
| v2.1.63 | 2026-07-04 | Template v2.49.19 — pre-merge review fixes: `/initialize` stale step cross-references corrected; `/housekeeping` + `/shutdown` stale-notes tag match broadened to full `/note` label vocabulary. |
| v2.1.62 | 2026-07-04 | Template v2.49.18 — markdown lint formatting fix in 4 KB articles (list numbering, table alignment, blank lines); no content changes. |
| v2.1.61 | 2026-07-04 | Template v2.49.17 — housekeeping health check moved from `/initialize` to `/housekeeping` (stale notes audit) and `/shutdown` (light check); `/initialize` keeps only the pending-notes read. |
| v2.1.60 | 2026-07-04 | Template v2.49.16 — `/initialize` skill: added pending-notes read step. |
| v2.1.59 | 2026-07-02 | Template v2.49.15 — new Pattern article: AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md (Layers A/B/C decision framework). |
| v2.1.58 | 2026-07-02 | Template v2.49.14 — no_fabrication rule (25th rule); Copilot mirror; No Fabrication guardrail row added; §3a Serena active-project pointer. |
| v2.1.57 | 2026-07-02 | Template v2.49.13 — Review fixes: §Fallback renamed; sequentialthinking hyphen fixed; serena key placeholder; tree count 15→24; §3a inline server names removed; Copilot mirror offline fallback added. |
| v2.1.56 | 2026-07-02 | Template v2.49.12 — Review fixes: Serena key corrected; fallback wording fixed; duplicate guardrail removed; Copilot mirror .claude/ reference removed. |
| v2.1.55 | 2026-07-02 | Template v2.49.11 — MCP routing table fixed; AI_INIT.md awareness section added; CLAUDE.md inline MCP note; Copilot mirrors updated. |
| v2.1.54 | 2026-07-02 | Template v2.49.10 — review_findings_capture rule + Copilot mirror; TM #99 (deferred findings not captured). |
| v2.1.53 | 2026-07-02 | Template v2.49.9 — TM #98 article format fix: YAML frontmatter → inline header fields; section separators added. |
| v2.1.52 | 2026-07-02 | Template v2.49.8 — two new AL KB articles: BCPT performance toolkit guide and SQL bulk insert optimization. |
| v2.1.51 | 2026-06-30 | Template v2.49.7 — /housekeeping skill: session log compaction step (keep 5 most recent, archive the rest). |
| v2.1.50 | 2026-06-29 | Template v2.49.6 — TM #98: wrong-arg TypeError hidden by bare except in worker loop. |
| v2.1.49 | 2026-06-29 | Template v2.49.5 — Phase 3: replace 11 bare except/pass blocks with proper logging in server.py/indexer.py. |
| v2.1.48 | 2026-06-29 | Template v2.49.4 — fix Smart Reformat All undefined _QUALITY_THRESHOLD (NameError → DB not ready); move status message below toolbar. |
| v2.1.47 | 2026-06-29 | Template v2.49.3 — fix admin token validation on service restart (GET /auth/validate + initAdmin stale-token purge). |
| v2.1.46 | 2026-06-28 | Reviewed and verified for template v2.49.2. |
| v2.1.45 | 2026-06-28 | Reviewed and verified for template v2.49.1. |
| v2.1.44 | 2026-06-28 | Reviewed and verified for template v2.49.0. |
| v2.1.43 | 2026-06-28 | Template v2.48.0 — focus_mode rule + /clarify skill + Copilot mirror: mid-task interruption handling. |
| v2.1.42 | 2026-06-28 | Template v2.47.3 — TM #97 (session summary does not bypass MCP gate); task_assessment rule tightened. |
| v2.1.41 | 2026-06-28 | Template v2.47.2 — TM #04 concise pair added; completes TM #04/#11/#13 concise pair set. |
| v2.1.40 | 2026-06-28 | Template v2.47.1 — AL ApplicationArea property guide + extending application areas pattern; INDEX 206→208. |
| v2.1.39 | 2026-06-28 | Template v2.47.0 — Skill sync: 4 new GitHub Copilot skills (note, discussion, pre-commit, process-article) + debug-workflow-failures for Claude; README mapping table; housekeeping prompt updated. |
| v2.1.38 | 2026-06-28 | Template v2.46.0 — TM #93–96: combined branch workflow, review context drift, no-apology positive framing, AL codebase-first pattern; 4 companion rules + Copilot mirrors. |
| v2.1.37 | 2026-06-28 | Template v2.45.0 — 9 AL design pattern articles added (alguidelines.dev); INDEX + CONTENT_MAP updated; 3 stale cross-refs fixed. |
| v2.1.36 | 2026-06-28 | Template v2.44.6 — AL MCP articles genericized; wrong TM #64 removed; AL_LSP non-functional tool warnings + troubleshooting fixes; SESSION_LOG PAUSED marker closed. |
| v2.1.35 | 2026-06-28 | Template v2.44.5 — TM #04/11/13 Source sections added; AL_LSP Troubleshooting split (chunk_too_large fix). |
| v2.1.34 | 2026-06-28 | Template v2.44.4 — Dashboard quality fixes: TM #04/11/13 metadata + INDEX registration; AL_LSP/DOCKER doc type corrections; GITHUB_COPILOT artifact removed. |
| v2.1.33 | 2026-06-28 | Template v2.44.3 — TM #86 broken cross-reference fixed; BC_TEST_ISOLATION Pattern 4 added (No. Series seeding gap). |
| v2.1.32 | 2026-06-28 | Template v2.44.2 — TM quality audit: Doc Type/Source fixes for TM #90/91/92; project identifiers generalized in TM #86/88/89/91; TM_86/87 concise pairs created; metadata added to all concise pairs. |
| v2.1.31 | 2026-06-28 | Template v2.44.1 — changelog_version_update rule: added Copilot mirror + pointer line. |
| v2.1.30 | 2026-06-27 | Template v2.44.0 — TM #88/#89 concise pairs + changelog_version_update rule + manual-writer admin setup requirement + 4 duplicate concise files deleted + 3 FULL articles moved to docs/articles/. |
| v2.1.29 | 2026-06-27 | Template v2.43.0 — TM #92 (article intake must be structured) + /process-article skill + list_pending_work rule + TM_90/91/92 concise pairs. |
| v2.1.28 | 2026-06-27 | Template v2.42.0 — TM #90 (squash-merge branch detection) + TM #91 (manuals must include administrator setup) + housekeeping skill Step 6 jq note. |
| v2.1.27 | 2026-06-27 | Template v2.41.0 — Knowledge MCP v3.2.0 post-merge: quality issue code filter; onclick button fix; analytics HTTP 500; SQL injection fix; coverage gaps date filter. |
| v2.1.26 | 2026-06-27 | Template v2.40.0 — Knowledge MCP v3.2.0 Analytics overhaul + /note skill + .mcp.json guard. Verify: `pyproject.toml` version 3.2.0; `/analytics/coverage-gaps` endpoint exists in `server.py`; `.claude/skills/note/SKILL.md` exists; `.claude/AI_UPDATE.md` guardrails table has `.mcp.json Guard` row. |
| v2.1.25 | 2026-06-27 | Template v2.39.0 — `/housekeeping` skill added. Verify: `.claude/skills/housekeeping/SKILL.md` exists; `.github/prompts/housekeeping.prompt.md` exists; `CLAUDE.md` Available Skills table has `/housekeeping` row. |
| v2.1.24 | 2026-06-27 | Template v2.38.0 — Knowledge MCP v3.1.0: 3 new MCP tools + contextual expansion + sqlite3.Row fix; shutdown skill expanded; Copilot mirror sync. Verify: `knowledge-mcp-server/server.py` version 3.1.0; `OVERVIEW.md` lists 9 tools; `.claude/skills/shutdown/SKILL.md` has 4-point post-impl checklist. |
| v2.1.23 | 2026-06-27 | Template v2.37.0 — BC test isolation pattern + TM #88 + TM #89 (190→193 articles). Verify: `BC_TEST_ISOLATION_PER_METHOD_ROLLBACK_PATTERNS.md`, `TM_88`, `TM_89` exist; INDEX Total=193. |
| v2.1.22 | 2026-06-27 | Template v2.36.0 — TM #87 + `task_assessment.md` complementary-categories addendum; Copilot mirror updated. Verify: rule contains "For implementation and design tasks" addendum; TM_87 exists. |
| v2.1.21 | 2026-06-27 | Template v2.35.0 — `review_mode_selection.md` implicit/explicit distinction; `CLAUDE.md` `/review` corrected. Verify: rule contains `## Implicit vs Explicit Review Requests`; decision table row 1 reads "Implicit request — pure-doc PR". |
| v2.1.20 | 2026-06-27 | Template v2.34.0 — TM #86: BC "Duplicate Package ID" unpublish pattern. Verify: `TM_86_BC_DUPLICATE_PACKAGEID_UNPUBLISH_PATTERN.md` exists with `**Doc Type**: Teachable Moment`; `docs/articles/INDEX.md` Other=30, Total=189. |
| v2.1.19 | 2026-06-26 | Template v2.33.0 — Session shutdown housekeeping: SESSION_LOG entry for PR #320 added; `docs/specs/pending/INDEX.md` Last Updated corrected to v2.33.0. Verify: `SESSION_LOG.md` top entry is v2.32.0 maintenance pass; `docs/specs/pending/INDEX.md` shows v2.33.0. |
| v2.1.18 | 2026-06-26 | Template v2.32.0 — SESSION_LOG 4 missing entries backfilled; TM #85 stale plan re-execution risk; `docs/specs/pending/INDEX.md` date corrected to v2.31.0. Verify: `TM_85_STALE_PLAN_REEXECUTION_RISK.md` exists; `docs/articles/INDEX.md` Other=29, Total=188. |
| v2.1.17 | 2026-06-26 | Template v2.31.0 — Two new KB articles (AL LSP MCP Server + BC Docker publish guide); TM #83 formatting fix. Verify: `docs/articles/tools/AL_LSP_MCP_SERVER.md` and `docs/articles/al/AL_BC_DOCKER_PUBLISH_GUIDE.md` exist; `docs/articles/INDEX.md` Total=187. |
| v2.1.16 | 2026-06-26 | Template v2.30.0 — TM #84 + `review_mode_selection.md` (19th rule). Verify: `.claude/rules/review_mode_selection.md` exists; `CLAUDE.md §Available Skills /review` pointer present; `copilot-instructions.md` guardrail #23 present. |
| v2.1.15 | 2026-06-26 | Template v2.29.0 — TM #57 fixed and indexed: `parameters` wrapper count Four→Five (`al_inspectpage` added), legacy file retired, TM #57 added to `docs/articles/INDEX.md` (Other 27, Total 184). |
| v2.1.14 | 2026-06-26 | Template v2.28.0 — Dedicated rule file pattern: TM #83 + `.claude/rules/dedicated_rule_vs_amend.md` (18th rule) + `.github/instructions/dedicated-rule-vs-amend.instructions.md`. |
| v2.1.13 | 2026-06-26 | Template v2.27.0 — Dead version gate fix. All `.github/AI_INIT.md` / `.github/AI_UPDATE.md` path references corrected to `docs/instructions/`. |
| v2.1.12 | 2026-06-26 | Template v2.26.0 — AL/BC Serena rule. New `.claude/rules/al_bc_serena.md` (17th rule) + `.github/instructions/al-bc-serena.instructions.md` + pointer line in `docs/patterns/SERENA_VS_EXPLORE_INVESTIGATION_PATTERN.md`. |
| v2.1.11 | 2026-06-25 | Template v2.25.0 — Cross-repo guard. New `.claude/rules/cross_repo_guard.md` (16th rule) + `.github/instructions/cross-repo-guard.instructions.md` (guardrail #22). `CLAUDE.md §Cross-Repo Guard` added. See TM #82. |
| v2.1.10 | 2026-06-25 | Template v2.24.0 — MCP tool selection rule replaced. KB-First loop and `CLAUDE.md §Knowledge-First Response Protocol` REMOVED. New agnostic check in `task_assessment.md`. See TM #81. |
| v2.1.9  | 2026-06-25 | Template v2.23.0 — Reviewed and verified. KB article count 187→181. |
| v2.1.8  | 2026-06-24 | Template v2.22.0 — pre-task assessment gate. Verify `.claude/rules/task_assessment.md` exists (15 rules total). Six new `.github/instructions/` files: pre-task-assessment, task-start-docs-scan, content-map-guardrail, sequential-thinking-guardrail, mcp-servers-policy, stop-protocol (27 total). |
| v2.1.7  | 2026-06-23 | Template v2.19.0 — PR merge approval rule. Verify `.claude/rules/pr_merge_approval.md` exists. Serena active-project note added to `.claude/rules/mcp_tools.md`. |
| v2.1.6  | 2026-06-16 | Template v2.18.0 — Default Work Mode meta-rule. Verify CLAUDE.md contains `## Default Work Mode` with three-tier hierarchy (MCP → agents → inline).                |
| v2.1.5  | 2026-06-16 | Template v2.17.0 — KB-first SOP added. Verify `mcp_tools.md` contains `§KB-First Response Loop` and CLAUDE.md contains `## Knowledge-First Response Protocol`. |
| v2.1.4  | 2026-06-02 | Reviewed and verified for template v2.10.1.                                                                                                                         |
| v2.1.3  | 2026-05-31 | Reviewed and verified for template v2.7.8.                                                                                                                          |
| v2.1.2  | 2026-05-31 | Reviewed and verified for template v2.7.8. No prompt changes.                                                                                                       |
| v2.1.1  | 2026-05-25 | Clarified that `AI_INIT.md` / `AI_UPDATE.md` changelogs track prompt-file revisions (not the overall template release version) and refreshed prompt metadata dates. |
| v2.1.0  | 2026-05-17 | Added core-vs-optional execution profile, destructive cleanup safety token requirement, and explicit version-tag example line.                                      |
| v2.0.0  | 2026-05-17 | Added explicit version-tag verification flow; added structured changelog; added new-knowledge-system initialization checks and required validation command.         |
| v1.2.0  | 2026-02    | Expanded initialization workflow with guardrails, cleanup, scaffold, and reporting steps.                                                                           |

> **Important:** This changelog/version tag describes the **AI initialization prompt file**
> itself. The overall template release version is tracked separately in
> `TEMPLATE_CHANGELOG.md`.

> **How to use**: Paste the following command into GitHub Copilot Chat (or any AI assistant):
>
> ```
> Read `docs/instructions/AI_INIT.md` and initialize this project.
> ```
>
> The AI will analyze the repository, populate all configuration placeholders, scaffold
> the Copilot customization layer (path-specific instructions, prompt files, agent skills),
> clean up template artifacts, and suggest concrete next steps — no forms to fill in, no manual edits needed.

## Safe Default Run (Recommended First Pass)

Run in **non-destructive mode first**:

- Execute **Core scope only** (Steps 1–4, Step 5a/5b/5m, Step 6)
- Keep Step 5c–5k in **dry-run/report-only** mode
- Run destructive cleanup only after explicit approval token:
  `I_APPROVE_DESTRUCTIVE_TEMPLATE_CLEANUP`

## One-Screen Executive Summary

- **Inputs:** repository files, project metadata, README, source tree, existing `.github/` config
- **Outputs:** populated config, aligned template-config, Copilot customization scaffold, cleanup report
- **Stop conditions:** any failed guardrail, malformed/missing version tags, unresolved required placeholders
- **Approval token:** `I_APPROVE_DESTRUCTIVE_TEMPLATE_CLEANUP` (required for Step 5c–5k deletes)

## Execution Checklist (Track Your Progress Here)

Copy this checklist into your first response and tick each item (`- [x]`) as you complete it.
Do not advance past a step until its checkbox is checked. This is your guard against silent step-skipping.

**Core scope (always run)**

- [ ] Step 1 — All listed files read
- [ ] Step 2 — All placeholder values determined
- [ ] Step 3a — `copilot-instructions.md` YAML block updated
- [ ] Step 3b — `template-config.json` updated and consistent
- [ ] Step 4a — Path-specific instruction files created (or skipped with reason)
- [ ] Step 4b — Starter prompt files created
- [ ] Step 4c — `debug-ci` skill created
- [ ] Step 4d — Recommended hooks reported
- [ ] Step 5a — `SESSION_LOG.md` reset
- [ ] Step 5b — `pending-updates/INDEX.md` reset
- [ ] Step 5m — Cleanup verification gate passed
- [ ] Step 6 — Final summary and next steps reported

**Optional scope (requires token `I_APPROVE_DESTRUCTIVE_TEMPLATE_CLEANUP`)**

- [ ] Step 5c — Template spec files deleted (or dry-run reported)
- [ ] Step 5d — Irrelevant language guide files deleted
- [ ] Step 5e — Template-internal archive files deleted
- [ ] Step 5f — Template-internal cleanup reports deleted
- [ ] Step 5g — `TEMPLATE_SYSTEM_IMPLEMENTATION_SUMMARY.md` deleted
- [ ] Step 5h — AL knowledge articles deleted (non-AL only)
- [ ] Step 5h2 — Tool-specific knowledge articles deleted (if not using Serena/Ollama)
- [ ] Step 5h3 — Agent-architecture knowledge articles deleted (if not using multi-agent)
- [ ] Step 5i — AL-specific test scenarios deleted (non-AL only)
- [ ] Step 5j — AL-specific workflows and dev docs deleted (non-AL only)
- [ ] Step 5k — Template root documentation deleted
- [ ] Step 5l — All deletions logged in `SESSION_LOG.md`

______________________________________________________________________

## AI INITIALIZATION PROMPT

*Everything below this line is the prompt the AI executes. You do not need to edit this file.*

______________________________________________________________________

# Project Initialization Task

You are initializing a new software project that was created from the **New-Project-Template**.
Work through the six steps below in order. Do the actual work (read files, make edits,
delete files, create files, report results) — do not just describe what you would do.

______________________________________________________________________

## Execution Profile (Core vs Optional)

Use this execution split to reduce risk:

- **Core (always required):** Steps 1–4, Step 5a/5b/5m (non-destructive reset + verification), and Step 6
- **Optional (destructive cleanup):** Step 5c through Step 5k only after explicit cleanup safety-token approval

______________________________________________________________________

## 🔐 Guardrail Map (Mandatory — Do Not Skip)

Use this map as hard gates. Do not mark initialization complete unless every gate passes.

| Guardrail                        | Enforced In | Pass Condition                                                                                                                                                                                         |
| -------------------------------- | ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| YAML Placeholder Completion      | Steps 2–3   | No unresolved `{{PLACEHOLDER}}` tokens remain in `.github/copilot-instructions.md` YAML config block                                                                                                   |
| Template Config Consistency      | Step 3      | `.github/template-config.json` values match the resolved values written into `.github/copilot-instructions.md`                                                                                         |
| Scaffold Integrity               | Step 4      | Every file you claim to scaffold was actually created on disk at the stated path                                                                                                                       |
| Destructive Cleanup Safety Token | Step 5      | Steps 5c–5k run only with explicit safety-token confirmation; otherwise produce dry-run list only                                                                                                      |
| Cleanup Completeness             | Step 5      | `SESSION_LOG.md` and `docs/specs/pending/INDEX.md` are fully reset, and template-only artifacts targeted by your language/context are deleted                                                          |
| Keep-File Safety                 | Step 5      | Required keep files still exist (`docs/specs/pending/README.md`, `docs/specs/pending/_SPEC_TEMPLATE.md`, `docs/specs/pending/INDEX.md`, archive/cleanup `README.md` files, `docs/languages/README.md`) |
| Final Reporting Accuracy         | Step 6      | Summary matches actual file changes: populated values, assumptions, empty values, scaffolded files, and deleted files                                                                                  |
| No Fabrication                   | All steps   | No file path, function name, endpoint, or package name cited without first verifying via Read, Glob, Grep, or a symbol tool. Uncertainty → state "unverified" before citing.                          |

### Hard-Stop Rule

If any guardrail fails, **stop** and report:

1. Which guardrail failed
1. Exact file/path involved
1. What remains to fix

Do not output a success summary until all guardrails pass.

### Failure Recovery (When a Guardrail Stops Execution)

If blocked, do exactly this:

1. Report failing guardrail + exact file/path + remaining fix
1. Switch to report-only mode and provide a minimal remediation diff/plan
1. Re-run only the affected gate(s), then continue from the blocked step

______________________________________________________________________

## STEP 1 — Analyze the Repository

Read **all** of the following files that exist in this repository. Do not skip any.

### Project Metadata (read whichever exist)

| File                           | Contains                                         |
| ------------------------------ | ------------------------------------------------ |
| `package.json`                 | name, description, author, version, dependencies |
| `pyproject.toml` or `setup.py` | Python project metadata                          |
| `requirements.txt`             | Python runtime dependencies                      |
| `pom.xml` or `build.gradle`    | Java project metadata                            |
| `app.json`                     | Business Central AL project metadata             |
| `*.csproj`                     | C#/.NET project metadata                         |
| `go.mod`                       | Go module and dependencies                       |
| `Cargo.toml`                   | Rust crate metadata                              |

### Context Files (read all)

| File                                               | Purpose                                                        |
| -------------------------------------------------- | -------------------------------------------------------------- |
| `README.md`                                        | Project description, feature list, technology stack            |
| `src/` directory listing                           | Source structure → infer feature areas and distinct subsystems |
| `LICENSE`                                          | License type                                                   |
| `.github/template-config.json`                     | Current template state                                         |
| `.github/copilot-instructions.md`                  | Find every `{{PLACEHOLDER}}` that still needs a real value     |
| `docs/articles/INDEX.md`                           | Current knowledge catalog used by automation and update checks |
| `docs/CONTENT_MAP.md`                              | Knowledge-system navigation map used for references            |
| `.github/scripts/validate-knowledge-references.py` | Current audit rules for non-exempt knowledge references        |
| `.github/instructions/` directory listing          | Existing path-specific instructions (may be empty)             |
| `.github/prompts/` directory listing               | Existing prompt files (may be empty)                           |
| `.github/skills/` directory listing                | Existing agent skills (may be empty)                           |
| `.github/hooks/` directory listing                 | Existing hooks (may be empty)                                  |

______________________________________________________________________

## STEP 2 — Determine Values for All Placeholders

Using what you read in Step 1, determine a concrete value for **every** placeholder listed
below. If you cannot determine a value with confidence, use `""` (empty string) and note it
in your Step 6 report.

### Core Project Information

```
PROJECT_NAME         → package metadata `name`, or the H1 heading in README.md
PROJECT_DESCRIPTION  → package metadata `description`, or README.md first paragraph
AUTHOR               → `author` / `publisher` field in package metadata, or git config user.name
AUTHOR_EMAIL         → author email in package metadata (leave "" if absent)
GITHUB_USERNAME      → repository owner (from remote URL or GitHub context)
VERSION              → version field in package metadata (e.g. "1.0.0"); use "0.1.0" if absent
```

### Technology Stack

```bash
PRIMARY_LANGUAGE  → Detect from files present:
                    .py  + pyproject.toml/requirements.txt → "Python"
                    .cs  + *.csproj                        → "C#"
                    .java + pom.xml/build.gradle           → "Java"
                    .ts/.tsx + package.json                → "TypeScript"
                    .al  + app.json                        → "BC AL"
                    .go  + go.mod                          → "Go"
                    .rs  + Cargo.toml                      → "Rust"
                    Otherwise                              → "Other"

TECH_STACK        → Comma-separated: primary language + major frameworks + key libraries
                    (from dependencies in package metadata)

FRAMEWORK         → Main application framework
                    Python   → Django | Flask | FastAPI | (from requirements)
                    C#       → ASP.NET Core | WPF | Blazor | (from *.csproj)
                    Java     → Spring Boot | Quarkus | (from pom.xml)
                    TypeScript → React | Next.js | Express | Angular | Vue | (from package.json)
                    BC AL    → "BC Extensions v2.0"
                    Go       → Gin | Echo | Fiber | "Go standard library"
                    Rust     → Actix | Rocket | Axum

GUI_FRAMEWORK     → UI layer technology
                    Python   → PyQt6 | Tkinter | (or "N/A - API/CLI only")
                    C#       → WPF | Blazor | Windows Forms
                    Java     → JavaFX | Swing
                    TypeScript → React | Vue | Angular | Electron
                    BC AL    → "Business Central Web Client"
                    Go       → Fyne | Wails | "N/A - API/CLI only"
                    Rust     → Tauri | "N/A - API/CLI only"

DATABASE          → Infer from dependencies / config files
                    (PostgreSQL | MySQL | SQLite | SQL Server | MongoDB | Redis | etc.)
                    Use "SQLite" if nothing specific is found.

DATA_ACCESS       → ORM or data access layer
                    Python   → SQLAlchemy | Django ORM
                    C#       → Entity Framework Core | Dapper
                    Java     → Hibernate | Spring Data JPA
                    TypeScript → TypeORM | Prisma | Mongoose
                    BC AL    → "AL Tables"
                    Go       → GORM | sqlx
                    Rust     → Diesel | SQLx

ARCHITECTURE_PATTERN → Infer from src/ folder structure:
                    domain/ + application/ + infrastructure/  → "Clean Architecture"
                    controllers/ + services/ + models/        → "MVC"
                    Multiple independent service folders       → "Microservices"
                    Flat or generic src/ layout               → "Layered Architecture"
                    Default if unclear                        → "Layered Architecture"

TEST_FRAMEWORK    → From dev dependencies:
                    Python → pytest | unittest
                    C#     → xUnit | NUnit | MSTest
                    Java   → JUnit | TestNG
                    TypeScript → Jest | Vitest | Mocha
                    BC AL  → "AL Test Codeunits"
                    Go     → "testing package"
                    Rust   → "Cargo test"

AUTH_METHOD       → From dependencies (bcrypt | passlib | ASP.NET Identity | Spring Security |
                    Passport.js | jsonwebtoken | BC Authentication | JWT | OAuth2 | etc.)
                    Use "JWT" if nothing specific is found.

DEPLOYMENT        → From scripts, Dockerfiles, or config:
                    Python → PyInstaller | Docker | pip package
                    C#     → .NET Publish | Docker | ClickOnce
                    Java   → Maven JAR | Docker | Spring Boot executable
                    TypeScript → npm build | Electron Builder | Docker
                    BC AL  → "BC App Package (.app)"
                    Go     → "Go Build (single binary)"
                    Rust   → "Cargo build (single binary)"
```

### Project Context

```bash
TARGET_AUDIENCE         → Who uses this software (infer from README, e.g. "development teams",
                          "small business owners", "enterprise users").
                          Use "end users and developers" if unclear.

DEPLOYMENT_MODEL        → How the software is delivered:
                          "Self-Hosted" | "SaaS" | "Desktop App" | "Mobile App" | "Library/Package"
                          Infer from README or deployment config.

DEPLOYMENT_ENVIRONMENT  → Where it runs:
                          "Desktop" | "Server" | "Cloud" | "Business Central" | "Browser"
                          Infer from framework/deployment choices.

PRIMARY_GOALS           → 1-2 sentence summary of main objectives (from README description).
                          Use "reliability, usability, and developer productivity" if unclear.

USER_PERSONAS           → Types of users (from README or inferred from project type).
                          Use "developers and end users" if unclear.
```

### Feature Areas — identify the 4 main categories

Examine the `src/` folder structure (or README features list) and identify four distinct
feature areas. Examples of how to derive them:

- Top-level folders under `src/` often map directly to feature areas
- README sections labeled "Features" or "What it does" list them explicitly
- If fewer than 4 are clear, use sensible generic names such as:
  "Core Features" / "Data Management" / "User Interface" / "Integration & APIs"

```
FEATURE_AREA_1 + FEATURE_DESCRIPTION_1 → Primary feature category
FEATURE_AREA_2 + FEATURE_DESCRIPTION_2 → Secondary feature category
FEATURE_AREA_3 + FEATURE_DESCRIPTION_3 → Third feature category
FEATURE_AREA_4 + FEATURE_DESCRIPTION_4 → Fourth feature category
```

### Metadata

```
LICENSE  → From LICENSE file name or package metadata field
           (MIT | Apache-2.0 | GPL-3.0 | Proprietary | etc.)
           Use "MIT" if a LICENSE file exists but type is unclear.

DATE     → Today's date in "Month DD, YYYY" format (e.g. "January 15, 2026")
YEAR     → Current four-digit year (e.g. "2026")

ENTITY_NAME → Generic entity name for code examples.
              Use the core domain object if obvious (e.g. "Order", "Customer", "Task").
              Use "Entity" if unclear.
```

______________________________________________________________________

## STEP 3 — Update Configuration Files

### 3a. Update `.github/copilot-instructions.md`

1. Open `.github/copilot-instructions.md`.
1. Find the YAML block inside the `## 📋 Project Configuration` section.
   It begins with the line `# === CORE PROJECT INFORMATION ===` inside a fenced `yaml` block.
1. Replace **every** `"{{PLACEHOLDER}}"` value in that block with the real value you
   determined in Step 2.

**Rules:**

- ✅ Replace ALL `{{PLACEHOLDER}}` tokens with real values
- ✅ Keep every YAML key exactly as-is
- ✅ Wrap all string values in double quotes: `PROJECT_NAME: "MyProject"`
- ✅ Use bare `true` or `false` (no quotes) for boolean fields
- ✅ Use `""` (empty string) for any value you could not determine
- ❌ Do NOT modify any content outside the YAML configuration block
- ❌ Do NOT add or remove YAML keys
- ❌ Do NOT touch any other section of the file

### 3b. Update `.github/template-config.json`

Update the `project`, `author`, `technical`, `context`, `features`, and `metadata` fields
to match the values you just placed in `copilot-instructions.md`.

Also set:

```json
"template": {
  "initialized": true,
  "initialization_date": "YYYY-MM-DD"
}
```

Use today's date in ISO 8601 format for `initialization_date`.

______________________________________________________________________

## STEP 4 — Build Copilot Customization Layer

Using the project analysis from Steps 1–2, scaffold the Copilot customization files that
will make Copilot more useful day-to-day. Create only what's relevant — skip any section
that genuinely doesn't apply to this project.

______________________________________________________________________

### 4a. Create Path-Specific Instruction Files

**Goal**: Apply different Copilot rules to different parts of the codebase.

**Decision rule**: If the `src/` tree (or equivalent) has ≥ 2 meaningfully distinct
subsystems (e.g. `api/` + `frontend/`, `tests/` + `src/`, `domain/` + `infrastructure/`),
create one `.github/instructions/*.instructions.md` file per subsystem. Otherwise skip.

**How to create each file:**

1. Create `.github/instructions/` if it does not exist.
1. For each subsystem, create `<subsystem-name>.instructions.md` with this structure:

```markdown
---
applyTo: "src/<subsystem>/**"
---

# <Subsystem> — Coding Instructions

These instructions apply to all files under `src/<subsystem>/`.

## Standards
[Fill in based on patterns you observe in the existing code for this subsystem]

## Key Patterns
[List 2–3 architectural or design patterns used here]

## What to Avoid
[List 1–2 anti-patterns specific to this area]
```

**Example**: Project with `src/api/` and `src/ui/` → create:

- `.github/instructions/api.instructions.md` (applyTo: `"src/api/**"`)
- `.github/instructions/ui.instructions.md` (applyTo: `"src/ui/**"`)

Fill the content from what you actually observe in those directories, not generic advice.

______________________________________________________________________

### 4b. Create Starter Prompt Files

**Goal**: Give the team reusable, one-click prompt templates for the most common repetitive tasks.

1. Create `.github/prompts/` if it does not exist.
1. Always create `code-review.prompt.md`.
1. Create the language-appropriate test-generation prompt.

**`code-review.prompt.md`** (create for every project):

```markdown
---
mode: ask
---

# Code Review

Review the selected code for:
- Correctness and logic errors
- ${PRIMARY_LANGUAGE} idioms and best practices
- Security vulnerabilities (injection, auth bypass, sensitive data exposure)
- Missing or insufficient error handling
- Test coverage gaps

Provide specific, actionable feedback. Where a change is needed, show a corrected snippet.
```

**Test-generation prompt** — pick the right one based on `PRIMARY_LANGUAGE` / `TEST_FRAMEWORK`:

| Language   | Filename                           | Prompt content focus                              |
| ---------- | ---------------------------------- | ------------------------------------------------- |
| Python     | `generate-tests.prompt.md`         | pytest fixtures, parametrize, AAA pattern         |
| TypeScript | `generate-tests.prompt.md`         | Jest/Vitest mocks, describe/it blocks             |
| C#         | `generate-tests.prompt.md`         | xUnit/NUnit, Arrange-Act-Assert, mocking with Moq |
| Java       | `generate-tests.prompt.md`         | JUnit 5, Mockito, @Test annotations               |
| BC AL      | `generate-test-codeunit.prompt.md` | AL test codeunit, Initialize(), LibraryAssert     |
| Go         | `generate-tests.prompt.md`         | table-driven tests, testify                       |
| Rust       | `generate-tests.prompt.md`         | #[cfg(test)], assert_eq! macros                   |

**Template for `generate-tests.prompt.md`:**

```markdown
---
mode: ask
---

# Generate Unit Tests

Generate comprehensive unit tests for the selected code using ${TEST_FRAMEWORK}.

Requirements:
- Cover: happy path, edge cases, and error/failure conditions
- Follow AAA pattern (Arrange, Act, Assert)
- Use descriptive test names that explain the scenario being tested
- Mock external dependencies (databases, APIs, file system)
- Aim for ≥ 80% branch coverage on the selected code

Provide the complete test file, ready to run without modification.
```

Substitute `${TEST_FRAMEWORK}` with the actual test framework determined in Step 2.

______________________________________________________________________

### 4c. Create a Core Agent Skill

**Goal**: Bundle a multi-step workflow so Copilot auto-loads it when relevant, rather than
the user having to re-explain the process each time.

Create `.github/skills/debug-ci/SKILL.md` — universally useful across all project types:

```markdown
# Skill: Debug CI Failures

## When to load this skill
Load when the user asks about a failed workflow, CI error, build failure, broken pipeline,
or test suite failure in GitHub Actions.

## Steps

1. **Locate the failure**
   - Ask for the workflow run URL or run ID if not already provided.
   - Use the GitHub MCP server (if available): `list_workflow_jobs` → `get_job_logs`
   - Otherwise ask the user to paste the relevant log section.

2. **Find the root cause**
   - Scan for the FIRST line containing `error`, `Error`, `FAILED`, `exit code [^0]`
   - Ignore errors that appear after the first — they are usually cascading failures.
   - Categorise: dependency/install · test failure · permission denied · timeout · config error

3. **Diagnose and explain**
   - State what failed and why in plain language.
   - Distinguish between "broken code" and "broken CI config".

4. **Propose the minimal fix**
   - Show the specific change (code or workflow YAML) needed.
   - Explain why this fixes the root cause.
   - Suggest how to verify the fix locally before re-running CI.
```

If a `.github/skills/` folder already exists with other skills, add `debug-ci/` alongside them.

______________________________________________________________________

### 4d. Note Recommended Hooks (do not create files)

Hooks require project-specific shell commands that only the developer can fill in correctly.
Do **not** create placeholder hook files — instead, list the recommended hooks in the Step 6
report so the developer can set them up manually.

**Recommend based on what you observe in the project:**

| Project characteristic                                                             | Recommended hook trigger | Purpose                    |
| ---------------------------------------------------------------------------------- | ------------------------ | -------------------------- |
| Linter config exists (`.eslintrc`, `pyproject.toml [tool.ruff]`, etc.)             | After each file edit     | Auto-run formatter/linter  |
| Any credentials, tokens, or API keys in env/config                                 | Before commit            | Secret scanning            |
| Coverage config exists (`.coveragerc`, `jest.config.js` `coverageThreshold`, etc.) | After test run           | Enforce coverage threshold |
| `Dockerfile` or CI deploy step present                                             | Before deploy step       | Run smoke test             |

Reference: see the [official GitHub Copilot Hooks documentation](https://docs.github.com/en/copilot/concepts/agents/coding-agent/about-hooks) for the hook file JSON schema and syntax.

**Related optional feature (Claude Code only) — tool-routing-map injection.** This template also
ships an opt-in tool-routing map: a `sync-tool-map` skill enumerates the available tools into a
compact "what tool for what" guide, and a `UserPromptSubmit` hook force-injects it every prompt
to counter defaulting to plain search over specialized tools. **That per-turn auto-injection is
Claude Code-specific** — Copilot CLI has no equivalent injection mechanism, so under Copilot the
map can be generated for *manual reference only*. Do not present it as a Copilot hook. Full setup
plus the honest Copilot caveat: `docs/articles/tools/TOOL_ROUTING_MAP.md`. Opt-in — mention it in
the Step 6 report only if relevant; do not configure it unless the user asks.

**Related optional feature (Claude Code only) — git-state banner injection.** A sibling
`UserPromptSubmit` hook (`.claude/hooks/inject-git-state.ps1`) injects a one-line live git-state
banner (protected branch, dirty working tree, unpushed commits, detached HEAD, or no upstream)
into context every prompt, silent when the branch is clean and in sync. It counters editing
directly on a protected branch because the branch check was forgotten. **Claude Code only** —
Copilot CLI has no equivalent injection mechanism, and there is no manual-reference substitute
here since a git-state check is a trivial direct `git status` call. Full setup:
`docs/articles/tools/GIT_STATE_BANNER.md` (shows registering it as a sibling entry alongside the
tool-map hook, not a replacement). Opt-in — mention it in the Step 6 report only if relevant; do
not configure it unless the user asks.

______________________________________________________________________

### Step 4e — Knowledge MCP Server (Optional Feature)

If a `knowledge-mcp-server/` directory exists at the repo root, **ask the user before configuring it**:

> "A Knowledge MCP server is included in this template. It indexes project docs for semantic search across 150+ articles. Would you like to enable it? (y/n)"

**If yes:**

1. Confirm `copilot-instructions.md §3a` references the server (it should — do not rewrite it).
1. Remind user to run `knowledge-mcp-server/install.ps1` (first-time setup), then `start.ps1` before using it.
1. The MCP config for Copilot is IDE-specific (VS Code: `.vscode/mcp.json`; Copilot CLI: `~/.copilot/mcp-config.json`). If not already present, offer to add the entry:
   ```json
   "knowledge": {
     "type": "http",
     "url": "http://127.0.0.1:9130/mcp"
   }
   ```

**If no:** Add a note in `SESSION_LOG.md` under the current session:

```
Knowledge MCP: opted out during init — fallback: docs/CONTENT_MAP.md → docs/articles/INDEX.md
```

This way future sessions have context for why the server is not running.

______________________________________________________________________

### Knowledge MCP Server Endpoints

The Knowledge MCP capability (KB lookup — patterns, workarounds, teachable moments, HOW_TO
guides) is provided by a single MCP server identity per machine — this is a one-time
deployment/provisioning fact, not a runtime routing choice.

This project's `.mcp.json` registers it under the name `knowledge`, pointing at
`http://127.0.0.1:9130/mcp` (the local instance started via Step 4e above — see that step
for the exact JSON snippet).

**Optional — team/shared server.** If your team runs a shared Knowledge MCP instance on a
dedicated host (e.g., a shared hostname, port `9130`), you may point the `knowledge` entry at
that host instead, and/or additionally register a second entry — commonly named
`knowledge-local` — for your own machine's local instance. Do not assume a `knowledge-local`
entry exists unless you (or a teammate) added it yourself: check `.mcp.json` (or your
IDE-specific MCP config) directly rather than inferring it from behavioral-rule text.

**Propose an article without filesystem access.** As of `knowledge-mcp-server` v3.3.0, the
`knowledge` server also exposes a `propose_article(filename, content_base64)` MCP tool —
callable by anyone with MCP access, including an agent working in a *different* repo with no
filesystem access to this one. It writes the `.md` content into an admin-configured staging
area; nothing proposed is indexed or searchable until a human admin reviews, edits if needed,
and confirms it via the dashboard's **Staging** tab. No separate MCP registration is needed —
it's the same `knowledge` entry above.

If the configured server is unreachable, fall back to reading the KB directly:
`docs/CONTENT_MAP.md` → `docs/articles/INDEX.md`, or open
`docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` for the full article.

______________________________________________________________________

## STEP 5 — Cleanup

After populating the configuration, perform the following cleanup tasks to remove
template-specific content and irrelevant language documentation from the repository.

### Cleanup Safety Token (Required for Destructive Deletes)

Before running **any destructive cleanup operation** in Steps **5c–5k**, require this exact
explicit user confirmation token in the active instruction context:

`I_APPROVE_DESTRUCTIVE_TEMPLATE_CLEANUP`

If the token is absent:

- Run only non-destructive cleanup tasks (5a, 5b, 5m)
- For 5c–5k, produce a dry-run report listing exactly what would be deleted
- Stop before deleting files, and ask for the token

### Step 5 Decision Table (Apply vs Report-Only)

| Condition                             | Mode        | Allowed Actions                                 |
| ------------------------------------- | ----------- | ----------------------------------------------- |
| No cleanup token provided             | Report-only | Execute 5a, 5b, 5m; dry-run 5c–5k only          |
| Cleanup token provided                | Apply       | Execute full cleanup 5a–5m                      |
| Any Keep-File/Guardrail risk detected | Report-only | Stop destructive actions, report blockers first |

______________________________________________________________________

### 5a. Reset `SESSION_LOG.md`

Replace the **entire** content of `SESSION_LOG.md` with the fresh template below.
Substitute the actual values determined in Step 2 wherever single-brace placeholders appear
(e.g. `{PROJECT_NAME}` → the real project name). Note: single braces `{…}` are used here
deliberately to distinguish this template from the `{{PLACEHOLDER}}` tokens in
`copilot-instructions.md` that you already replaced in Step 3.

```markdown
# {PROJECT_NAME} Development Session Log

**AI assistants must check this file at the start of each session and update it at the end.**

---

## Current Project State

### Overview
- **Project**: {PROJECT_NAME}
- **Status**: Initialized — ready for first development session
- **Version**: {VERSION}
- **Last Updated**: {DATE}

### Technology Stack
- **Language**: {PRIMARY_LANGUAGE}
- **Framework**: {FRAMEWORK}
- **Database**: {DATABASE}
- **Testing**: {TEST_FRAMEWORK}
- **Deployment**: {DEPLOYMENT}

### What Works
- ✅ Repository initialized from New-Project-Template
- ✅ Copilot instructions configured for {PRIMARY_LANGUAGE}
- ✅ Agent configuration ready

### What Needs Doing
- ⬜ Create `src/` project source structure
- ⬜ Implement core {FEATURE_AREA_1} features
- ⬜ Implement {FEATURE_AREA_2} features
- ⬜ Write first tests with {TEST_FRAMEWORK}
- ⬜ Update README.md with project-specific content

### Known Issues
None yet — project just initialized.

---

## Session History

### Session 1 — {DATE} — Project Initialization
- ✅ Ran AI initialization from `docs/instructions/AI_INIT.md`
- ✅ Populated all configuration placeholders in `copilot-instructions.md`
- ✅ Updated `template-config.json` (initialized: true)
- ✅ Reset session log and pending-updates for new project
- ✅ Removed irrelevant language documentation

**Files Modified:**
- `.github/copilot-instructions.md` — configuration populated
- `.github/template-config.json` — initialized: true
- `SESSION_LOG.md` — reset to project-specific state
- `docs/specs/pending/INDEX.md` — cleared of template specs

---
```

**Rules:**

- ✅ Replace `{PROJECT_NAME}`, `{VERSION}`, `{DATE}`, `{PRIMARY_LANGUAGE}`, `{FRAMEWORK}`,
  `{DATABASE}`, `{TEST_FRAMEWORK}`, `{DEPLOYMENT}`, `{FEATURE_AREA_1}`, `{FEATURE_AREA_2}`
  with the actual values from Step 2
- ✅ Write the complete fresh content — do not preserve any existing SESSION_LOG.md content

______________________________________________________________________

### 5b. Reset `docs/specs/pending/INDEX.md`

Replace the **entire** content of `docs/specs/pending/INDEX.md` with the clean template
below. Substitute `{PROJECT_NAME}` and `{DATE}` with the actual values from Step 2.

```markdown
# {PROJECT_NAME} — Pending Updates Index

Last Updated: {DATE}

---

## 🔴 High Priority

| Spec File | Feature | Status | Estimated | Assigned |
|-----------|---------|--------|-----------|----------|
| (No items yet) | - | - | - | - |

## 🟡 Medium Priority

| Spec File | Feature | Status | Estimated | Assigned |
|-----------|---------|--------|-----------|----------|
| (No items yet) | - | - | - | - |

## 🟢 Low Priority / Future

| Spec File | Feature | Status | Estimated | Assigned |
|-----------|---------|--------|-----------|----------|
| (No items yet) | - | - | - | - |

---

## Recently Completed (Archived)

| Spec File | Feature | Completed | Archive Location |
|-----------|---------|-----------|------------------|
| (No items yet) | - | - | - |

---

## Legend

**Status Values:**
- `Planned` — Specification complete, ready to implement
- `In Progress` — Currently being worked on
- `Testing` — Implementation complete, testing in progress
- `Blocked` — Waiting on dependency or decision
- `On Hold` — Paused, will resume later
- `Review` — Needs review before implementation

**Priority:**
- 🔴 **High** — Critical for current release
- 🟡 **Medium** — Important but not blocking
- 🟢 **Low** — Nice to have, future enhancement
```

**Rules:**

- ✅ Write the complete fresh content — do not preserve any existing `INDEX.md` content
- ✅ Keep `docs/specs/pending/README.md` and `docs/specs/pending/_SPEC_TEMPLATE.md` unchanged

______________________________________________________________________

### 5c. Remove Template Spec Files from `docs/specs/pending/`

Delete every `.md` file in `docs/specs/pending/` that belongs to the template (not your
project). Keep only:

- `README.md` — workflow guide (keep)
- `_SPEC_TEMPLATE.md` — blank spec template (keep)
- `INDEX.md` — the one you just reset (keep)

**Delete these template-specific spec files if they exist:**

- `UPDATE_INITIALIZATION_TEMPLATE_CLEANUP_SPEC.md`
- `UPDATE_NEW_KNOWLEDGE_IMPLEMENTATION_SPEC.md`
- `UPDATE_NEW_KNOWLEDGE_IMPLEMENTATION_SPEC_ADDENDUM.md`

And any other spec files whose name starts with `UPDATE_` or `FEATURE_` that reference
template-internal work (knowledge integration, copilot instructions reorganization, etc.)
rather than your actual project features.

**Rule:** If a spec file's content describes changes to the _template itself_ (e.g.,
"reorganize copilot-instructions.md", "integrate knowledge base") it is a template artifact
and should be deleted. If it describes features of _your actual project_, keep it.

______________________________________________________________________

### 5d. Remove Irrelevant Language Guide Files

Based on the `PRIMARY_LANGUAGE` determined in Step 2, delete the guide files in
`docs/languages/` that are for **other** languages.

**Keep/delete matrix:**

| PRIMARY_LANGUAGE | Keep                                                            | Delete                                                                                                                           |
| ---------------- | --------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Python           | `PYTHON_GUIDE.md`, `README.md`                                  | `AL_LANGUAGE_GUIDE.md`, `AL_LANGUAGE_QUICK_REF.md`, `CSHARP_GUIDE.md`, `JAVA_GUIDE.md`, `TYPESCRIPT_GUIDE.md`                    |
| C#               | `CSHARP_GUIDE.md`, `README.md`                                  | `AL_LANGUAGE_GUIDE.md`, `AL_LANGUAGE_QUICK_REF.md`, `JAVA_GUIDE.md`, `PYTHON_GUIDE.md`, `TYPESCRIPT_GUIDE.md`                    |
| Java             | `JAVA_GUIDE.md`, `README.md`                                    | `AL_LANGUAGE_GUIDE.md`, `AL_LANGUAGE_QUICK_REF.md`, `CSHARP_GUIDE.md`, `PYTHON_GUIDE.md`, `TYPESCRIPT_GUIDE.md`                  |
| TypeScript       | `TYPESCRIPT_GUIDE.md`, `README.md`                              | `AL_LANGUAGE_GUIDE.md`, `AL_LANGUAGE_QUICK_REF.md`, `CSHARP_GUIDE.md`, `JAVA_GUIDE.md`, `PYTHON_GUIDE.md`                        |
| BC AL            | `AL_LANGUAGE_GUIDE.md`, `AL_LANGUAGE_QUICK_REF.md`, `README.md` | `CSHARP_GUIDE.md`, `JAVA_GUIDE.md`, `PYTHON_GUIDE.md`, `TYPESCRIPT_GUIDE.md`                                                     |
| Go               | `README.md`                                                     | `AL_LANGUAGE_GUIDE.md`, `AL_LANGUAGE_QUICK_REF.md`, `CSHARP_GUIDE.md`, `JAVA_GUIDE.md`, `PYTHON_GUIDE.md`, `TYPESCRIPT_GUIDE.md` |
| Rust             | `README.md`                                                     | `AL_LANGUAGE_GUIDE.md`, `AL_LANGUAGE_QUICK_REF.md`, `CSHARP_GUIDE.md`, `JAVA_GUIDE.md`, `PYTHON_GUIDE.md`, `TYPESCRIPT_GUIDE.md` |
| Other            | `README.md`                                                     | `AL_LANGUAGE_GUIDE.md`, `AL_LANGUAGE_QUICK_REF.md`, `CSHARP_GUIDE.md`, `JAVA_GUIDE.md`, `PYTHON_GUIDE.md`, `TYPESCRIPT_GUIDE.md` |

**Rules:**

- ✅ Only delete files listed in the "Delete" column for your language
- ✅ Always keep `README.md`
- ❌ Do NOT delete any files in `docs/domains/` — those are language-agnostic
- ❌ Do NOT delete any files in `.github/agents/` — those are language-agnostic

______________________________________________________________________

### 5e. Delete Template-Internal Archive Files

Delete all implementation archives from `docs/specs/archive/` that document the template's own
development history. These are irrelevant to your project. Keep only `README.md`.

**Delete every `*.md` file in `docs/specs/archive/` except `README.md`.** Current examples:

- `FEATURE_NEW_COPILOT_KNOWLEDGE_INTEGRATION_SPEC_IMPLEMENTED_*.md`
- `FEATURE_SESSION_LOG_COMPRESSION_SPEC_IMPLEMENTED_*.md`
- `UPDATE_COPILOT_INSTRUCTIONS_*_IMPLEMENTED_*.md`
- `UPDATE_NEW_KNOWLEDGE_*_IMPLEMENTED_*.md`
- `TESTING_GUIDE_ORIGINAL_*.md`

**Rule:** Delete any `*_IMPLEMENTED_*` or `*_ARCHIVED_*` file that describes template-internal
work. Files that describe work on _your project_ (if any exist) may be kept.

______________________________________________________________________

### 5f. Delete Template-Internal Cleanup Reports

Delete all reports from `docs/cleanup-reports/` that document the template's own development
process. These are not useful to your project. Keep only `README.md`.

**Delete every `*.md` file in `docs/cleanup-reports/` except `README.md`.** Current examples:

- `ADD_AL_APP_BUG_FIX_SUMMARY.md`
- `KNOWLEDGE_BASE_SCAN_*.md`
- `IMPLEMENTATION_*.md`
- `ANALYSIS_COMPLETE.md`
- Any other summary/scan/fix reports that describe template development work

______________________________________________________________________

### 5g. Delete Template System Summary

Delete `.github/TEMPLATE_SYSTEM_IMPLEMENTATION_SUMMARY.md`. This file documents how the
template configuration system was built — it is a template development artifact with no value
for a project using the template.

______________________________________________________________________

### 5h. Remove AL-Specific Knowledge Articles (non-AL projects only)

**Skip this step if `PRIMARY_LANGUAGE` = "BC AL".**

For all other languages, delete the entire `docs/articles/al/` subfolder. This folder
contains 13 BC AL-specific knowledge articles that are not relevant to non-AL projects.

```bash
rm -rf docs/articles/al/
```

No INDEX.md update is needed — the INDEX.md references in that section already use the
`al/` path prefix, so once the folder is deleted the links simply become inactive.
If you prefer a clean INDEX.md, also remove the rows that reference `al/AL_*.md` files.

______________________________________________________________________

### 5h2. Remove Tool-Specific Knowledge Articles (optional)

**Skip this step if you are using Serena MCP or Ollama in your project.**

If you are not using Serena (MCP AI assistant) or Ollama (local LLM), delete the
`docs/articles/tools/` subfolder to remove 5 setup guides that are not relevant:

```bash
rm -rf docs/articles/tools/
```

If you prefer a clean INDEX.md, also remove the rows that reference `tools/SERENA_*.md`
and `tools/OLLAMA_*.md` files.

______________________________________________________________________

### 5h3. Remove Agent-Architecture Knowledge Articles (optional)

**Skip this step if you are using GitHub Copilot multi-agent patterns.**

If you are NOT using the multi-agent Copilot framework (agent delegation, chain tracking,
coordinator patterns), delete the `docs/articles/agents/` subfolder to remove 15
agent-architecture articles that are not relevant:

```bash
rm -rf docs/articles/agents/
```

If you prefer a clean INDEX.md, also remove the rows that reference `agents/*.md` files.

Also check `.github/copilot-instructions.md` — the "Related Knowledge Patterns" section
in "Agent Coordination & Delegation" references several files in `agents/`. You may want
to remove that entire section if you are not using multi-agent coordination.

______________________________________________________________________

### 5i. Remove AL-Specific Test Scenarios (non-AL projects only)

**Skip this step if `PRIMARY_LANGUAGE` = "BC AL".**

For all other languages, delete the following AL-specific test scenario files from
`docs/test-scenarios/`:

- All files matching `TEST_SCENARIO_ADD_AL_APP_*.md`
- `TEST_SCENARIO_AL_INITIALIZATION.md`
- `TEST_SCENARIO_AL_TEMPLATE_UPDATE.md`
- `TEST_SCENARIO_COPILOT_AL_GUIDE_DISCOVERY.md`
- `TEST_SCENARIO_INITIALIZE_ISSUE_AL_LANGUAGE.md`
- `USER_MANUAL_ADD_AL_APP_PR_FIX.md`
- `TEST_ENHANCEMENT_MICROSOFT_LIBRARIES.md` (BC-specific test library reference)
- `SUMMARY_TEST_ENHANCEMENTS.md` (BC-specific)

After deleting these files, remove their entries from `docs/test-scenarios/INDEX.md`.

______________________________________________________________________

### 5j. Remove AL-Specific Workflows and Dev Docs (non-AL projects only)

**Skip this step if `PRIMARY_LANGUAGE` = "BC AL".**

For all other languages:

**Delete these GitHub Actions workflow files:**

- `.github/workflows/add-al-app.yml` — adds BC AL app modules (BC-only)

**Delete these documentation files:**

- `docs/development/ADD_AL_APP_USER_GUIDE.md` — AL add-app user guide
- `docs/reference/examples/al-language-patterns.md` — AL code patterns

______________________________________________________________________

### 5k. Remove Template User-Facing Root Documentation

Delete these files from the repository root. They document the project template itself and
are no longer relevant once your project has been initialized:

```bash
rm -f HOW_TO_ADD_NEW_AL_APP.md
rm -f HOW_TO_PREVENT_WORKFLOW_SPAM.md
rm -f HOW_TO_USE.md
rm -f PACKAGE_SUMMARY.md
rm -f QUICK_START.md
rm -f REPOSITORY_SETUP.md
rm -f TEMPLATE_CHANGELOG.md
rm -f TEMPLATE_FEATURES.md
rm -f TEMPLATE_README.md
rm -f TEMPLATE_UPDATE_SUMMARY.md
rm -f TEST_SCENARIO_TEMPLATE.md  # if still present in root
```

**Why**: These files describe how the template works (its features, changelog, setup guide,
and AL app workflow). Your project should have its own README.md
and its own guides. Keeping these creates confusion — contributors will read template docs
instead of project docs.

**Skip any file that doesn't exist** — not all variants of the template include every file.

______________________________________________________________________

### 5l. Document All Cleanup in the Session Log

After performing steps 5a–5k, append a brief note to the Session 1 entry in the freshly
written `SESSION_LOG.md` listing all files deleted. For example:

```markdown
**Cleanup performed:**
- Deleted `docs/languages/AL_LANGUAGE_GUIDE.md` (not Python project)
- Deleted `docs/specs/archive/UPDATE_COPILOT_INSTRUCTIONS_*.md` (template artifact)
- Deleted `docs/cleanup-reports/*.md` (template artifact)
- Deleted `docs/articles/al/` (not BC AL project)
- Deleted `docs/test-scenarios/TEST_SCENARIO_ADD_AL_APP_*.md` (not BC AL project)
- Deleted `.github/workflows/add-al-app.yml` (not BC AL project)
- Deleted `HOW_TO_USE.md`, `QUICK_START.md`, `TEMPLATE_CHANGELOG.md`, etc. (template root docs)
```

### 5m. Cleanup Verification Gate (Required Before Step 6)

Before reporting success, verify all of the following:

- `SESSION_LOG.md` contains a fresh Session 1 initialization entry with cleanup notes.
- `docs/specs/pending/INDEX.md` contains the reset "No items yet" template tables.
- No template-internal pending-update specs remain in `docs/specs/pending/`.
- Template-internal spec definition:
  - Template-internal = specs about maintaining this template repository itself.
  - Common template-internal filename patterns: `*_TEMPLATE_*`, `*_INITIALIZATION_*`,
    and specs focused on template maintenance topics (knowledge integration, prompt reorganization).
  - Project-specific = specs describing features for the initialized project.
  - Example template-internal spec: `UPDATE_INITIALIZATION_TEMPLATE_CLEANUP_SPEC.md`.
- In `docs/specs/pending/`, keep files still exist:
  - `README.md`
  - `_SPEC_TEMPLATE.md`
  - `INDEX.md`
- Required keep files still exist (Keep-File Safety guardrail):
  - `docs/specs/archive/README.md`
  - `docs/cleanup-reports/README.md`
  - `docs/languages/README.md`
- New knowledge system guardrail:
  - `docs/articles/INDEX.md` still exists
  - `docs/CONTENT_MAP.md` still exists
  - `python .github/scripts/validate-knowledge-references.py` passes after cleanup edits

______________________________________________________________________

## Final Quick Validation Checklist (Before Declaring Success)

- [ ] Version tags and changelog sections verified in `AI_INIT.md` and `AI_UPDATE.md`
- [ ] Core placeholders resolved in `.github/copilot-instructions.md` YAML block
- [ ] `.github/template-config.json` matches resolved YAML values
- [ ] Scaffolded files actually exist on disk
- [ ] Destructive deletes were either token-approved or reported as dry-run only
- [ ] Keep files still exist
- [ ] Final summary matches real file changes (no claimed but missing edits)

## Minimal Example Run Transcript

```text
User: Read .github/AI_INIT.md and initialize this project.
Agent: Running core scope first (non-destructive). Step 5c–5k will be dry-run until token is provided.
Agent: Guardrails PASS through Step 4. Cleanup dry-run prepared for 5c–5k.
User: I_APPROVE_DESTRUCTIVE_TEMPLATE_CLEANUP
Agent: Token received. Applying 5c–5k cleanup, re-running keep-file and knowledge guardrails, then final report.
```

______________________________________________________________________

## STEP 6 — Report Results and Suggest Next Steps

After completing Steps 1–5, provide the following output to the user.

### Initialization Summary

```
✅ Populated  : [list every placeholder filled with a real value]
⚠️  Assumed   : [list values you inferred/guessed, with brief reason]
❌ Left empty : [list any placeholders set to "" and why they could not be determined]

🏗️  Scaffolded : [list every Copilot customization file created in Step 4]
              e.g. ".github/instructions/api.instructions.md"
                   ".github/prompts/code-review.prompt.md"
                   ".github/prompts/generate-tests.prompt.md"
                   ".github/skills/debug-ci/SKILL.md"
🔐 Guardrails:
   - YAML Placeholder Completion [PASS/FAIL]
   - Template Config Consistency [PASS/FAIL]
   - Scaffold Integrity [PASS/FAIL]
   - Cleanup Completeness [PASS/FAIL]
   - Keep-File Safety [PASS/FAIL]
   - Final Reporting Accuracy [PASS/FAIL]
🪝  Hooks     : [list recommended hooks that the developer should configure manually]
🗑️  Deleted   : [list every file deleted across steps 5a–5k, grouped by sub-step]
🔄  Reset     : SESSION_LOG.md, docs/specs/pending/INDEX.md
```

### Current Project State

Provide a brief (3–5 sentence) description of:

- What type of project this is
- The technology stack being used
- What appears to be implemented vs. still planned
- Any notable architectural decisions observed

### Suggested Next Steps

Provide **5 concrete, project-specific** next steps. Base these on the actual state of the
repository — not generic advice. For example:

1. If placeholders remain empty → "Fill in `AUTHOR_EMAIL` in `.github/copilot-instructions.md`"
1. If no `src/` directory exists → "Create the initial project source structure for `{PRIMARY_LANGUAGE}`"
1. If no tests exist → "Add a first test using `{TEST_FRAMEWORK}`"
1. If README still has template placeholders → "Update `README.md` with real project details"
1. If `SESSION_LOG.md` has empty "What Needs Doing" items → "Start implementing `{FEATURE_AREA_1}`"
1. If hooks were recommended in Step 4d → "Configure hooks in `.github/hooks/` — see the 🪝 Hooks section above"
1. If path-specific instructions were created → "Review `.github/instructions/*.instructions.md` and fill in the `[Fill in…]` placeholders with project-specific rules"

Tailor every step to what you actually found in **this** repository.

______________________________________________________________________

*AI_INIT.md — New-Project-Template v2.1.0*
