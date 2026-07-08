# {{PROJECT_NAME}} Development Session Log

**AI assistants must check this file at the start of each session and update it at the end.**

**Session Archive**: Older sessions are archived in `docs/session-archive/`. See [Archive Index](docs/session-archive/INDEX.md) for history.

## Session 2026-07-07 (cont.) UTC — PENDING_NOTES scope bundling, PR #411

**Duration**: ~short
**Objective**: Answer "what is next" from aggregated pending-work sources, then bundle two related PENDING_NOTES.md entries into one combined fix/addon per user direction.

### Work Completed
- Resumed from a prior compacted conversation; verified `main` clean at `ca2123a` (PR #410 merged).
- Answered "what is next" by aggregating `docs/notes/PENDING_NOTES.md` (10 open entries), `docs/specs/pending/INDEX.md` (none pending), and `SESSION_LOG.md` (no paused/active work) — cross-checked a stale `SESSION_LOG.md` claim ("PR #400 still open/unmerged") against `git log`, which showed it was in fact merged.
- Flagged a `review_findings_capture.md` gap: a 4th below-quality-threshold KB article from an earlier session (a DB-only, remote-server-only `_uploaded/` note) was never captured to `PENDING_NOTES.md` — surfaced, not yet actioned.
- Per user instruction, merged two separate `PENDING_NOTES.md` entries — the broken `add_note` remote-server bug and the "make notes visible in dashboard" idea — into one combined `[bug/idea]` entry, since both share the same root gap: notes captured via `add_note` are DB-only with no dashboard surface, which is also why the bug took extra rounds to correctly diagnose.
- Opened PR #411 for the `PENDING_NOTES.md` scoping edit; not yet merged.
- Per further instruction ("continue to work"), captured the previously-missing 4th below-threshold-article finding into `PENDING_NOTES.md` (commit `c72e7a5`) — closes the `review_findings_capture.md` gap.

### Files Modified
- `docs/notes/PENDING_NOTES.md` — two entries merged into one combined entry, plus a new entry for the 4th below-threshold article (branch `docs/notes-addon-scope-2026-07-07`).

### Testing Results
- N/A — docs-only scoping edits, no code touched.

### Known Issues
- PR #411 open, awaiting explicit merge instruction.
- The 4th below-threshold remote-only article is now *noted* but still not *fixed* — it's a DB-only `_uploaded/` note on the remote server, not reachable via git or the (currently broken) `add_note` tool; needs the user's dashboard.
- `add_note` remains broken on the remote (`betzagbcdev04`) server; dashboard notes-visibility is not yet built — both now tracked as one combined item.

### Paused Tasks
- No paused tasks this session.

### Next Steps
1. Merge PR #411 when ready.
2. Before implementing the combined add_note-fix + dashboard-notes-visibility item, run it through `discussion_first.md` — it's non-trivial (touches server code + dashboard UI), not a single-file fix.
3. Fix the 4th below-threshold article directly via the Knowledge MCP dashboard (user-side; not reachable from this repo).
4. **Session log now exceeds 5 blocks (6 including this one) — `/housekeeping` compaction is due.**

### Current Status
- Branch `docs/notes-addon-scope-2026-07-07`, PR #411 open; working tree otherwise clean.

---

## Session 2026-07-07 UTC (v2.49.52–2.49.53 — hook contract bug fixes, TM renumbering, PR #407)

**Duration**: ~long (plan review + implementation + merge + housekeeping)
**Objective**: Review new KB articles ported from downstream repos, resolve numbering conflicts, and fix the live bugs those articles exposed in this repo's own Copilot CLI hooks and Claude Code hook docs.

### Work Completed
- **Plan quality gate exercised twice**: first reviewer pass graded the plan C (a structural gap — `DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` directly contradicted the new TM's finding about hook subprocess cwd — plus an undercounted occurrence, an inconsistent archived-file policy, and two unresolved verification details). Plan revised; second reviewer pass caught one more concrete gap (an entire article missing from the INDEX/CONTENT_MAP step, wrong count) before the plan was graded A-ready and approved.
- **Rejected a duplicate KB article**: `TM_101_TOOL_FIT_ASSESSED_NOT_INVOKED.md` (approved out of the Knowledge MCP Staging tab) was a re-telling of the already-existing TM #103 — deleted rather than integrated.
- **Resolved a TM #106/#107 numbering collision**: two new articles both claimed `TM #106`; renumbered to keep `TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md` at #106, moved the AL asserterror TM to #107, and the Claude Code hook-path TM to #108. Updated all cross-references.
- **Fixed 3 live bugs the new articles exposed in this repo's own tracked files (PR #407, merged)**:
  - Bug A — all 4 `.github/hooks/*.json(.example)` configs used a bare relative path in the `powershell` field, which silently no-ops (fail-open) under Copilot CLI's `-Command` invocation on Windows. Fixed to explicit `powershell -NoProfile -File "..."` / `bash "..."` invocation.
  - Bug B — `check-secrets.{ps1,sh}` and `block-main-commits.{ps1,sh}` denied via `exit 1`; per a live-verified Copilot CLI session, non-zero exit (except 2) is the fail-closed *crash* channel that discards stdout. Fixed all 4 scripts to deny via `exit 0` + stdout JSON.
  - Bug C — 4 tracked docs showing personal Claude Code hook registration examples were missing `${CLAUDE_PROJECT_DIR}` anchoring; fixed, plus corrected a false claim in `DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` that asserted hook subprocess cwd is guaranteed to be project root.
- **Article-auditor pass**: all 6 reviewed files (5 new + 1 corrected) graded A after fixes (missing concise-TM companion files, frontmatter convention gaps).
- **Independent reviewer pass on the full PR diff**: graded A — exit-code contract fix confirmed complete and internally consistent across both script implementations (PowerShell `exit` semantics verified, bash command-substitution isolation verified), JSON/doc fixes uniform, numbering/arithmetic/version bookkeeping all reconciled.
- **Post-merge quality fix**: 2 articles (TM #107, #108) flagged below the Knowledge MCP quality threshold for 3 unlabeled code fences — tagged `text`, fixed.
- **Caught and reverted a real data-corruption incident** (documented as TM #109): while committing the quality fix, `git status` showed several other recently-added articles modified by an unattended background process. Most were harmless (list renumbering, hr-style normalization) but `TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md` had every wrapped line split into its own paragraph and mid-sentence `**bold**` escaped to `\*\*bold\*\*` — still valid Markdown, still passed the quality gate, caught only by reading the diff content (not just the stat) before committing. Restored via `git restore`.
- **Housekeeping pass**: git/specs/notes/session-log/version-files/worktrees/remote-branches all clean; the 2 branches initially flagged as stale-but-undeleted were confirmed to be lagging local remote-tracking refs, resolved by `git fetch --prune`.

### Files Modified
- Hook fixes: `.github/hooks/{security,block-main-commits}.json`, `.github/hooks/{localization-guard,test-existence-check}.json.example`, `.github/hooks/README.md`, `.github/hooks/scripts/{check-secrets,block-main-commits}.{ps1,sh}`.
- New/renumbered articles: `docs/articles/agents/COPILOT_CLI_HOOKS_SCHEMA_AND_CONTRACT.md`, `docs/articles/al/AL_TESTPAGE_MODALPAGEHANDLER_STANDARDDIALOG_PATTERN.md`, `docs/articles/teachable-moments/TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md`, `TM_107_AL_ASSERTERROR_ROLLS_BACK_UNCOMMITTED_SETUP.md`, `TM_108_CLAUDE_CODE_HOOK_RELATIVE_PATH_CWD.md` (+ concise pairs), corrected `docs/articles/tools/DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md`.
- This pass: `docs/articles/teachable-moments/TM_109_AUTOREFORMAT_CORRUPTED_MARKDOWN_CAUGHT_BY_DIFF_REVIEW.md` (+ concise pair).
- `docs/articles/INDEX.md`, `docs/CONTENT_MAP.md`, `docs/specs/pending/INDEX.md`, `docs/specs/archive/FIX_HOOK_CONTRACT_BUGS_AND_TM_RENUMBERING_SPEC_IMPLEMENTED_2026-07-06.md` (new spec, archived same-session).
- Version/changelog files bumped twice this session (v2.49.52 → v2.49.53) per `changelog_version_update.md`.

### Testing Results
- All hook script fixes verified via grep (zero remaining bare-path/`exit 1` occurrences) and JSON-validity checks on all 4 edited config files.
- Two independent reviewer passes on the plan (C→A) and one on the final PR diff (A) — all findings addressed before merge.
- Quality-gate check via direct HTTP calls to the running Knowledge MCP server confirmed 2→0 below-threshold articles after the code-fence fix (score recompute requires the user's dashboard session — flagged, not actioned by the agent).

### Known Issues
- `block-main-commits`'s exit-0-on-deny contract (and the whole Bug A/B fix) is verified against a live Copilot CLI session per the source article, but not independently re-verified in *this* sandbox (external docs unreachable here) — flagged in the PR body.
- `verified_date` sibling bug (from an earlier session's quality-score fix) remains deliberately deferred — real product decision, not yet made.
- PR #400 (`docs: session shutdown 2026-07-06`, from an earlier session) is still open/unmerged.
- TM #107/#108's quality score will show stale (94/97) in the dashboard until the user runs "Scan Below Threshold" — the rescan endpoint requires dashboard session auth the agent doesn't have.

### Paused Tasks
- No paused tasks this session.

### Current Status
Main is clean at v2.49.53, PR #407 merged. Second housekeeping pass this session found nothing to fix.

---

## Session 2026-07-06 UTC (v2.49.42–2.49.51 — injection hooks + pending-notes cleanup, quality-score fix, housekeeping, Copilot hooks port)

**Duration**: ~long (multi-PR, review-heavy; two work threads across the same day)
**Objective**: Enable the tool-routing-map hook for this machine, then work through the pending-notes backlog: ship the ready items (KB Pattern article, reviewer→opus tier, two PR #378 bug fixes), then discuss/plan/build three new `UserPromptSubmit` hooks (paused-task banner, version-drift detector, Knowledge-MCP health check). Later the same day: fix a quality-scan continuity bug, run housekeeping, port Copilot CLI agent hooks from a downstream project (with bug fixes found along the way), and close out with a second housekeeping/shutdown pass.

### Work Completed
- **Enabled the tool-routing-map hook** on this machine (`/sync-tool-map` → `.claude/tool-map.local.json` + registered the `UserPromptSubmit` hook in `.claude/settings.local.json`). Its banner has injected on every prompt since.
- **PR #395 (v2.49.43)** — two deferred PR #378 bug fixes in `knowledge-mcp-server`: staging folder-picker empty/root client-side guard (`ui.html`), and `propose_article` base64 whitespace-strip before decode (`server.py`). Review added an empty-content guard.
- **PR #396 (v2.49.44)** — reviewer agent bumped `sonnet`→`opus`; new "Model Tier for Independent Review Passes" section in `review_mode_selection.md` + Copilot mirror. Smoke-tested the opus reviewer.
- **PR #397 (v2.49.45)** — new KB Pattern article `DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN.md` (via article-writer, audited grade A). Review fixed stale mid-PR changelog descriptions.
- **PR #398 (v2.49.46)** — two new opt-in hooks: `inject-paused-task-banner.ps1` (per-task, last-marker-wins detection of unresolved `⏸ PAUSED:` via a new `▶ RESUMED:` marker) + `inject-version-drift-banner.ps1` (drift check across the 5 tracked version files). Amended `compaction_stop.md` + `housekeeping/SKILL.md` (+ both Copilot mirrors). New combined KB doc `HALT_STATE_AND_VERSION_DRIFT_BANNERS.md`.
- **PR #399 (v2.49.47)** — new opt-in hook `inject-knowledge-mcp-health.ps1` reading probe target(s) from `.mcp.json` (not a hardcoded address), probing each knowledge http server's `/about` with a 1s timeout. New KB doc `KNOWLEDGE_MCP_HEALTH_CHECK.md`.
- **Knowledge MCP v3.4.2 — quality Scan "Before" always empty/"new" (PR #402, merged)**: root-caused to `build_index()`'s delete+insert re-index cycle wiping `quality_score` to `NULL` on every edit (documents.id is AUTOINCREMENT). Fixed by carrying the score forward by filepath, mirroring the existing `doc_hits` relink idiom. Plan-agent reviewed before approval; reviewer agent caught a missing changelog row + a chunk-count-vs-row-existence gating bug pre-merge. `verified_date` sibling bug deliberately deferred (product decision, not a clear bug).
- **Housekeeping pass (PR #403, merged)**: removed 7 `[resolved]` PENDING_NOTES entries (each independently re-verified against live repo state before deletion), added 1 new `[pending]` entry for the deferred `verified_date` bug.
- **Copilot agent hooks port (PR #404, merged)**: ported 3 hooks from a downstream project — `block-main-commits` (preToolUse, generic, mirrors `branch_before_edit.md` as a hard Copilot-side deny) plus two example hooks shipped inert as `.json.example` (`localization-guard`, `test-existence-check` — project-specific paths, copy+adapt to activate). Fixed 3 real bugs found in the pre-existing `check-secrets` hook during that port (wrong tool-name filter, wrong deny-field names, `.sh` fail-closed on missing python3). **Two independent reviewer passes**: the first caught a Critical regression the fail-open fix itself introduced (the `|| RESULT=""` fallback silently swallowed genuine secret denies too, proven empirically), plus a `$repoRoot` off-by-one, a deny-via-exit-0 bug in `block-main-commits`, and 3 low-severity nits — all fixed. The second pass re-verified every fix empirically (including the load-bearing "does `exit` inside a PowerShell `try` get swallowed by `catch`" question) and returned grade A.
- **Second housekeeping pass**: git/specs/notes/session-log/version-files/worktrees/remote-branches all clean; pruned 2 stale local remote-tracking refs already deleted on GitHub.
- **TM #105 written** (this session's own review findings): documents the fail-open-fix-swallows-denies incident as a general, reusable lesson.
- **`branch_before_edit.md` violated a 4th time, caught and fixed inline**: `/shutdown`'s own knowledge-capture step wrote the TM #105 files directly on `main`, carrying forward a "main is clean" conclusion from the housekeeping pass just before it. Fixed by adding an explicit inline branch-check to that exact step in `.claude/skills/shutdown/SKILL.md` and its Copilot mirror `session-shutdown.prompt.md` (a rule-text-only fix had already failed 3 prior times for this category) — see the rule's Source section for full details.

### Files Modified
- New: `.claude/hooks/inject-paused-task-banner.ps1`, `inject-version-drift-banner.ps1`, `inject-knowledge-mcp-health.ps1`; `docs/articles/tools/{DETERMINISTIC_CONTEXT_INJECTION_HOOK_PATTERN,HALT_STATE_AND_VERSION_DRIFT_BANNERS,KNOWLEDGE_MCP_HEALTH_CHECK}.md`.
- Injection-hooks thread: `knowledge-mcp-server/{ui.html,server.py}`, `.claude/agents/reviewer.md`, `CLAUDE.md`, `.claude/rules/{review_mode_selection,compaction_stop}.md`, `.claude/skills/housekeeping/SKILL.md`, three `.github/` mirrors, INDEX/CONTENT_MAP, changelog + version files (2.49.43→2.49.47).
- Quality-score fix: `knowledge-mcp-server/indexer.py`, `pyproject.toml`, `CHANGELOG.md`.
- Housekeeping: `docs/notes/PENDING_NOTES.md`.
- Copilot hooks: `.github/hooks/` (new `block-main-commits.json` + 2 `.json.example`, 5 new script pairs, `README.md` rewrite), `check-secrets.{ps1,sh}` (bug fixes).
- TM #105: `docs/articles/teachable-moments/TM_105_...md` (+ concise pair), `docs/articles/INDEX.md`, `docs/CONTENT_MAP.md`, `.claude/skills/shutdown/SKILL.md`, `.github/prompts/session-shutdown.prompt.md`, `.claude/rules/branch_before_edit.md`, `.github/instructions/branch-before-edit.instructions.md`.
- Version/changelog files bumped repeatedly across the day (v2.49.43 → 2.49.47 → 2.49.49 → 2.49.50 → 2.49.51) per `changelog_version_update.md`.

### Testing Results
- All three new hooks manually invoked against crafted stdin-JSON fixtures — every scenario per each plan's verification section passed, all fail-open (exit 0).
- Two review passes per PR caught real bugs before merge: a global-marker-wins bug then a set-membership-vs-position bug in the paused-task hook (Plan reviewer + article-auditor, successively); an em-dash parse asymmetry (opus review); and the `.mcp.json`-vs-hardcoded-address flaw in the health hook (user insight).
- Merge-time reconciliation fixed a stats-table undercount (both #398/#399 added a Best Practices doc from the same base → 116/231, validator-confirmed) and a stale INDEX.md header version left over from #397's rebase.
- Quality-score fix verified live by the user after server restart ("restarted, tested and it works").
- Copilot hooks: every fix empirically tested (piped JSON through each script, checked exit codes/output), `bash -n` and JSON-validity clean on everything touched, both reviewer passes independent and empirical rather than read-only.
- `python .github/scripts/validate-knowledge-references.py`: 0 missing references (232 total articles by end of day). Script's own exit code is 1 due to a pre-existing, unrelated Windows console emoji-encoding bug — not a real failure.

### Known Issues
- `docs/notes/PENDING_NOTES.md` `[pending]`: `AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md`'s "Layer C — not yet implemented" section is stale (both hooks it describes as hypothetical have shipped) — flagged, not fixed.
- `block-main-commits`'s exit-1-on-deny contract is aligned to `check-secrets`'s documented convention but not independently verified against a live Copilot session (external docs unreachable from this sandbox) — flagged in both scripts' headers.
- `verified_date` sibling bug (from the quality-score fix) remains deliberately deferred — real product decision, not yet made.
- PR #400 (this doc: `docs: session shutdown 2026-07-06`) was still open/unmerged as of end of day — later updated to fold its detail into this combined entry per a follow-up review.

### Paused Tasks
- No paused tasks this session.

### Next Steps
1. Two new `[knowledge]` notes queued in PENDING_NOTES for article-writing next session: the PowerShell generic-Dictionary/`::new()` + fail-open-masks-test-failure gotcha, and the "probe the real target from the client's own config source" principle.
2. Update the stale Layer C section in `AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md`.
3. Several `[discuss]`/`[idea]` notes remain (auto-pull+restart, staging folder-suggest, "what else could we inject").
4. Confirm `block-main-commits`'s deny contract against a live Copilot CLI session.
5. Decide on the deferred `verified_date` bug (product decision).

### Current Status
- All PRs from this day (#395–#399, #402–#404) merged and synced to `main` at v2.49.51. `validate-knowledge-references.py`: 232 total, 0 missing. Working tree clean on branch `docs/tm105-shutdown-2026-07-06` at end of day.

## Session 2026-07-05 UTC (v2.49.36–2.49.37 — tool-map follow-ups + git-state injection hook)

**Duration**: ~long (multi-feature)
**Objective**: Finish the tool-routing-map feature (follow-ups), then design/build/ship a second injection hook (git-state banner) end-to-end.

### Work Completed
- **Tool-routing map (v2.49.36) follow-ups** — merged in **PR #386**:
  - `/initialize` gained a read-only tool-map staleness check (new step 6); map schema gained a cleartext `tool_names` field so the read-only skill can set-diff without recomputing the hash.
  - Pinned the `/sync-tool-map` cache-hash recipe (`sort -u | sha256sum`) after in-session testing found a trailing-newline ambiguity.
  - Option-B opt-in discoverability pointers added to all four AI init/update docs (honest Claude-Code-only caveat in the generic Copilot docs).
  - Full end-to-end test of the tool-map hook incl. **live injection** (registered in `settings.local.json` + restart) — the banner has injected on every prompt since.
- **Git-state injection hook (v2.49.37)** — full cycle discussion → plan → implement → review → merge, **PR #387 merged**:
  - `.claude/hooks/inject-git-state.ps1` — opt-in, fail-open `UserPromptSubmit` hook; one `git status --porcelain=v2 --branch` call bounded by a hard ~2s subprocess timeout; injects a one-line banner only when noteworthy (protected/dirty/ahead/behind/detached/no-upstream), silent when clean. Counters `branch_before_edit.md`.
  - Spec + `GIT_STATE_BANNER.md` setup doc + INDEX/CONTENT_MAP indexing + `[2.49.37]` changelog + all four version files.
  - Two review passes caught real issues before merge: **plan review** → added the subprocess timeout (a hung git would otherwise block prompts); **impl review** → fixed a behind-only emission gap.
  - Post-merge spec archival in **PR #388** (this branch, open at shutdown).

### Files Modified
- Tool-map follow-ups: `.claude/skills/{sync-tool-map,initialize}/SKILL.md`, `.claude/tool-map.example.json`, `.github/{skills/sync-tool-map,prompts/session-startup}`, `docs/articles/tools/TOOL_ROUTING_MAP.md`, 4 AI init/update docs, changelog.
- Git-state: `.claude/hooks/inject-git-state.ps1`, `docs/specs/.../GIT_STATE_INJECTION_HOOK_SPEC.md`, `docs/articles/tools/GIT_STATE_BANNER.md`, INDEX/CONTENT_MAP, changelog, 4 version files.

### Testing Results
- Both hooks verified end-to-end against throwaway repos; git-state: all fail-open paths exit 0, 2.1s timeout kill confirmed, every git state banner matches spec, clean-in-sync silent.
- Tool-map: live auto-injection confirmed after restart (visible every prompt this session).

### Known Issues
- `docs/articles/INDEX.md` Statistics table drift (stated counts ≠ actual row count) — **pre-existing**, captured to PENDING_NOTES, not introduced this session.

### Paused Tasks
- No paused tasks this session.

### Next Steps
1. **Merge PR #388** (archive cleanup + this session log) — awaiting explicit approval.
2. **Optional**: register the git-state hook in `settings.local.json` + restart for live auto-injection (verified by direct invocation; live path needs restart).
3. Continue the "what else to inject" thread (Knowledge-MCP health, paused-task banner) — see PENDING_NOTES `[knowledge]` entry with the reusable pattern + subprocess-timeout gotcha worth a KB Pattern article.

### Current Status
- `main` at v2.49.37 with both injection hooks (tool-map + git-state) shipped. Branch `docs/archive-git-state-spec` open as PR #388.

## Session 2026-07-05 UTC (Stage Core implementation — tool-routing-map)

**Duration**: ~1.5 hours
**Objective**: Implement Stage Core of the tool-routing-map feature exactly per the approved
`TOOL_ROUTING_MAP_CORE_SPEC.md` (delegated to the Developer agent) — the `/sync-tool-map`
enumeration skill, the fail-open `UserPromptSubmit` injection hook, and all supporting docs/mirrors.

### Work Completed
- `.claude/skills/sync-tool-map/SKILL.md` (C1) — enumeration/distill skill with the
  hash-based cache-skip check and ~15-20-entry cap.
- `.claude/hooks/inject-tool-map.ps1` (C2) — fail-open injection hook. Reads `.cwd` from stdin
  JSON, outputs the local map's `text` field or a fallback line, always exits 0. Fixed an
  encoding bug found during verification (non-BOM UTF8 map file was being misdecoded by
  Windows PowerShell's default `Get-Content` codepage) by forcing `-Encoding UTF8` on read and
  `[Console]::OutputEncoding` on write.
- `.claude/tool-map.example.json` — curated ~18-entry baseline map (Knowledge MCP, Serena,
  sequential-thinking, AL Language Server/LSP, Agent/Workflow, Grep).
- `.gitignore` — added `.claude/tool-map.local.json`.
- `docs/articles/tools/TOOL_ROUTING_MAP.md` — setup doc (opt-in nature, exact
  `settings.local.json` block, gitignored/machine-specific note, example-map pointer, Honest
  Ceiling). Indexed in `docs/articles/INDEX.md` (Best Practices 114→115, Total 217→218) and
  `docs/CONTENT_MAP.md`.
- Copilot mirror `.github/skills/sync-tool-map/SKILL.md` + `.github/skills/README.md` mapping
  row + directory-tree update — explicit honesty note that Copilot has no
  `UserPromptSubmit`-equivalent auto-injection mechanism.
- Changelog (`TEMPLATE_CHANGELOG.md` v2.49.36) + all 4 version files bumped, including live
  skill-count checklists in `.claude/AI_INIT.md`/`.claude/AI_UPDATE.md`/
  `docs/instructions/AI_UPDATE.md` (11→12 skills — these are load-bearing checklists, not just
  changelog prose, and were updated in place).
- Spec archived: `docs/specs/pending/TOOL_ROUTING_MAP_CORE_SPEC.md` →
  `docs/specs/archive/TOOL_ROUTING_MAP_CORE_SPEC_IMPLEMENTED_2026-07-05.md` (`git mv`), with an
  implementation-note banner added. `docs/specs/pending/INDEX.md` updated (Medium priority row
  removed, Recently Completed row added).
- **Not registered**: the `UserPromptSubmit` hook was intentionally NOT added to this machine's
  `.claude/settings.local.json` — the feature ships opt-in by design; only the setup
  instructions were written.

### Files Modified
See `git status` on branch `spec/tool-routing-map-core` for the full list — created:
`.claude/skills/sync-tool-map/SKILL.md`, `.claude/hooks/inject-tool-map.ps1`,
`.claude/tool-map.example.json`, `.github/skills/sync-tool-map/SKILL.md`,
`docs/articles/tools/TOOL_ROUTING_MAP.md`, `docs/specs/archive/TOOL_ROUTING_MAP_CORE_SPEC_IMPLEMENTED_2026-07-05.md`;
modified: `.gitignore`, `.github/skills/README.md`, `TEMPLATE_CHANGELOG.md`,
`docs/articles/INDEX.md`, `docs/CONTENT_MAP.md`, `docs/specs/pending/INDEX.md`,
`.claude/AI_INIT.md`, `.claude/AI_UPDATE.md`, `docs/instructions/AI_INIT.md`,
`docs/instructions/AI_UPDATE.md`.

### Testing Results
- Fail-open verified directly (not just read): missing map file, malformed map-file JSON,
  empty stdin, and malformed stdin JSON — all four cases produced the fallback message and
  `exit 0`.
- Valid-map case verified: `.text` field output correctly, including the UTF8 encoding fix
  (em dashes rendered correctly after the fix; were mangled before it).
- Confirmed no network calls in the hook script (pure local file read).
- **Not yet done**: the spec's pre-merge Measurement baseline (Analytics tab tool-usage
  frequency) — this is a manual dashboard step for the user, not something this session could
  perform.

### Known Issues
- Same pre-existing items carried forward: PR #385 (Stage A) still open awaiting merge
  decision; stray `docs/staging/TM_101...md` still awaiting dashboard rejection;
  `docs/articles/INDEX.md` stats-table drift (pre-existing, unrelated to this session).

### Next Steps
1. User to review the implementation (commits are local only — no PR opened per instruction).
2. If approved: open a PR; capture the Analytics-tab baseline before merging per the spec's
   Measurement section.
3. Prior-session items still open: PR #385 merge decision, staging-tab TM #104 duplicate
   rejection, `/housekeeping` for INDEX.md drift + pending notes.

### Current Status
- Branch `spec/tool-routing-map-core`; Stage Core fully implemented, verified, and committed
  locally. Awaiting user review before PR creation.

⏸ No paused tasks this session.

---

## Session 2026-07-05 UTC (spec refinement — TOOL_ROUTING_MAP_CORE_SPEC review + fixes)

**Duration**: ~20 minutes
**Objective**: Analyze the prior session's `TOOL_ROUTING_MAP_CORE_SPEC.md` for correctness/completeness gaps and fold the findings back into the spec.

### Work Completed
- Read the full 446-line spec and verified its load-bearing factual claims against the repo (`note`/`initialize` SKILL frontmatter, `Stop`-hook + statusline schema in `settings.local.json`, absence of any existing `UserPromptSubmit` hook or `.claude/hooks/` dir, `.gitignore` state). All verified claims held.
- Surfaced four findings and folded all four into the spec:
  1. **(must-fix) Script-location contradiction** — the hook script is repo-tracked in the project's `.claude/hooks/`, but C2/C3/setup-doc invoked it via `$USERPROFILE/.claude/hooks/...` (the home dir, where it does not exist) — would have silently no-op'd while appearing installed. Corrected C2 (dropped the statusline `$USERPROFILE` convention), C3 (project-relative path decision, `$CLAUDE_PROJECT_DIR` noted as unverified alternative), and the setup-doc JSON command string.
  2. **"every turn" imprecision** — reframed to "every user-prompt submission" with the per-message-not-per-tool-turn cadence note; added a Honest Ceiling bullet on injected-block accumulation across a session.
  3. **Gitignored line-number citations** — replaced `settings.local.json:179-189` / `:192` refs with structural references (file is machine-specific).
  4. **Measurement overread** — reframed "no change = ignored" as a weak, task-mix-confounded directional signal.

### Files Modified
- `docs/specs/pending/TOOL_ROUTING_MAP_CORE_SPEC.md` (refinements only)

### Testing Results
- Not applicable — spec/documentation only, no code changed.

### Known Issues
- None introduced this session. Pre-existing items carried from the prior session below still stand (PR #385 open, stray `docs/staging/TM_101...md`, INDEX.md stats drift).

### Next Steps
1. User to commit/push this branch and decide whether to open a PR for the refined spec now or continue.
2. Prior-session items still open: merge/review PR #385 (Stage A); reject stray `docs/staging/TM_101...md` via dashboard; `/housekeeping` for accumulating INDEX.md drift + pending notes.

### Current Status
- Branch `spec/tool-routing-map-core`; spec refined and ready to commit. No changelog/version bump (pending-spec edit is outside the template-behavior trigger set).

⏸ No paused tasks this session.

---

## Session Template

Copy this template for each development session:

```markdown
## Session: [Date] - [Title]

### Date/Time
- **Started**: [Date/Time]
- **Completed**: [Date/Time]

### User Request
"[What the user asked for]"

### What Was Implemented

#### 1. [Feature/Component Name]
[Description of what was done]

Files created/modified:
- `[file path]` - [what changed]

#### 2. [Another Feature]
[Description]

### Testing Results
- [ ] Unit tests passed
- [ ] Integration tests passed
- [ ] Manual testing completed

### Files Modified
- `[file path]` - [description]
- `[file path]` - [description]

### Next Steps
1. [What needs to be done next]
2. [Another task]

### Notes
- [Any important observations]
- [Decisions made]
- [Issues encountered]

---
```
