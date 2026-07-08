# Session Archive — July 2026

Archived from SESSION_LOG.md on 2026-07-06.
Sessions covering July 2026 work on this project.

______________________________________________________________________

## Session 2026-07-02 UTC (v2.49.14–2.49.15 — pending notes: no-fabrication rule + MCP enforcement article + housekeeping)

**Duration**: ~120 minutes
**Objective**: Clear all 4 pending notes from `docs/notes/PENDING_NOTES.md`

### Work Completed

#### 1. Note 2 resolved — Serena §3a gap fix (PR #371, v2.49.14)
`copilot-instructions.md §3a` was missing an explicit pointer to the Serena active-project verification requirement. One-liner added: "For Serena, also verify the active project before use."

#### 2. Note 3 resolved — no-fabrication cardinal rule (PR #371, v2.49.14)
New 25th rule: `.claude/rules/no_fabrication.md` + self-contained Copilot mirror `.github/instructions/no-fabrication.instructions.md`. Rule: agents must verify file paths, function names, class names, endpoints, and package names before citing them. Triggered by user note about agent hallucination in another repo.
- `AI_INIT.md` + `AI_UPDATE.md` (both copies): "No Fabrication" guardrail row added
- `copilot-instructions.md §3.6`: existing "No hallucination rule" bullet replaced with pointer to dedicated instructions file (closing §3.6 sync surface found in review)

#### 3. Note 4 resolved — AI Agent MCP Behavioral Enforcement Patterns article (PR #372, v2.49.15)
New Pattern article `docs/articles/agents/AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md`:
- Layer A: description-based routing gate (`task_assessment.md §Trigger 1`, v2.24.0)
- Layer B: two-audience salience placement — CLAUDE.md + AI_INIT.md + Copilot mirror (v2.49.11)
- Layer C: Claude Code hooks sketch (not yet implemented; Copilot equivalent in `COPILOT_HOOKS_PATTERN.md`)
- Decision guide table: when to add each layer
- Article audited (Grade B, 4 Low findings all fixed before commit)

#### 4. Note 1 remains deferred
Config scatter (routing config duplicated across 4 files) is blocked on AI_INIT/AI_UPDATE consolidation PR. Kept in PENDING_NOTES.

#### 5. Housekeeping (PR #373)
- Session log compacted: 65 June 2026 sessions archived to `docs/session-archive/2026/SESSION_2026_06_JUN.md`
- SESSION_LOG.md: ~190 KB → ~16 KB
- 7 stale merged/closed remote branches deleted

### Files Modified
- `.claude/rules/no_fabrication.md` — new (25th rule)
- `.github/instructions/no-fabrication.instructions.md` — new Copilot mirror
- `.github/copilot-instructions.md` — §3a Serena pointer + §3.6 pointer
- `docs/articles/agents/AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md` — new article
- `docs/articles/INDEX.md` — new row
- `docs/notes/PENDING_NOTES.md` — Notes 2, 3, 4 marked resolved
- `TEMPLATE_CHANGELOG.md` — v2.49.14 + v2.49.15 entries
- All 4 version files — bumped through v2.49.14 and v2.49.15
- `SESSION_LOG.md` — compacted; this entry added
- `docs/session-archive/2026/SESSION_2026_06_JUN.md` — new (65 sessions)
- `docs/session-archive/INDEX.md` — new row

### Testing Results
- PR #371 inline review: 1 finding (§3.6 sync surface) found and fixed before merge
- PR #372 article-auditor: Grade B, 4 Low findings all fixed
- No automated tests applicable (docs-only session)

### Known Issues
- PR #368 (`docs/mcp-usage-analysis`) still open — merge decision pending

### No paused tasks this session

### New Knowledge
- KB article `AI_AGENT_MCP_BEHAVIORAL_ENFORCEMENT_PATTERNS.md` captures the MCP enforcement layers A/B/C decision framework — the main knowledge output of this session

### Next Steps
1. Decide on PR #368 (`docs/mcp-usage-analysis`) — merge or close
2. AI_INIT/AI_UPDATE consolidation PR (Note 1 deferred item) — delete `.claude/AI_INIT.md` + `.claude/AI_UPDATE.md`, keep only `docs/instructions/` copies
3. Note (discuss): explore whether Knowledge MCP server can have an upload-article tool so agents can publish articles directly after writing

### Current Status
Main is clean at v2.49.15. All pending notes resolved except Note 1 (deferred). PR #368 open.

---

## Session 2026-07-05 UTC (v2.49.32–2.49.35 — TM #103/#104, Benefits tab, tool-routing-map plan + Stage A)

**Duration**: ~long (multi-phase)
**Objective**: Ingest TM #103; refresh the Knowledge MCP Docs-tab docs + add a Benefits showcase tab; diagnose the recurring "agent won't use specialized MCP tools" failure and design a fix; begin implementing it.

### Work Completed

#### 1. TM #103 (PR #382, merged, v2.49.32)
`sequentialthinking` judged as fitting but never invoked — internal reasoning substituted for the tool call. Full + concise article; `task_assessment.md` + Copilot mirror amended (fit ≠ invocation).

#### 2. Knowledge MCP Benefits tab + docs refresh (PR #383, merged, server v3.4.0, template v2.49.33)
New "Benefits" pill in the dashboard Docs tab (`BENEFITS.md` + `/benefits` route + ui.html pill), split by audience (AI agents vs humans/teams). Brought `README.md`, `STANDALONE_SETUP.md`, and the user Manual current with the actual 10-tool/Staging inventory (they were stuck at 5–6 tools). A `reviewer` pass caught a real bug (Manual `add_note` example used lowercase `doc_type` the tool rejects) — fixed pre-merge.

#### 3. TM #104 (PR #384, merged, v2.49.34)
Same session as #103, deeper failure layer: the tool-selection check *never ran at all* — prior source-code knowledge of the Knowledge MCP tools substituted for even considering whether to invoke them. `task_assessment.md` + mirror amended (prior knowledge doesn't exempt the check), flagged honestly as unverified given the rule's 6-revision track record. Also captured a `/note` about running reviewers at a higher model tier.

#### 4. Tool-selection failure deep-dive + approved plan (plan file)
Multi-agent workflow + **three Opus adversarial reviews** produced an honest diagnosis: the failing trigger is *semantic* (no syntactic hard-gate judges it); text rules can't gate it (6 failed revisions); the strongest lever is making tool descriptions *visible at the decision point*. Designed the **tool-routing-map** feature (this is the unbuilt "session-level nudge hook" TM #104 left open): a compact per-user map force-injected each turn via a `UserPromptSubmit` hook. Plan staged A→Core→Enum→Dashboard→Ollama; Opus reviews caught a Stage-A column defect + data-loss risk and dashboard security/clobber issues (all fixed before approval).

#### 5. Tool-routing-map Stage A (PR1, branch `feature/stage-a-card-reauthoring`, v2.49.35 — this session)
Re-authored the 6 default topic cards' `when_to_use`/`description` from passive to action-triggered ("BEFORE writing/implementing X, check here FIRST…"); TM card leads. Added `_migrate_reauthor_default_cards_v1` — clobber-safe (overwrites only cards still holding the frozen old default; new text read live from `DEFAULT_TOPIC_CARDS`). Version-bumped per rule.

### Files Modified
- Merged PRs #382/#383/#384 (see above). Stage A (this branch, uncommitted→committed at shutdown): `knowledge-mcp-server/server.py` (cards + migration), `pyproject.toml` (3.4.1), `CHANGELOG.md`, `TEMPLATE_CHANGELOG.md` (v2.49.35), 4 version files.

### Testing Results
- `server.py` syntax-verified. Stage A behavior test is the user's to run: restart server → `GET /cards` shows new "BEFORE…" `when_to_use` (proves migration fired); log shows "Re-authored default topic cards: N row(s) updated". Not yet run this session.

### Known Issues
- `docs/staging/TM_101_TOOL_FIT_ASSESSED_NOT_INVOKED.md` — untracked stray draft (duplicate of TM #104 content, self-numbered #101) sitting in the Staging folder; user to reject via the Staging tab.

### Next Steps
1. Confirm Stage A via server restart + `GET /cards` (user).
2. Implement the remaining tool-routing-map stages per the approved plan: **Core** (curated `tool-map.example.json` + inject hook + `/initialize` map view), then Enum, Dashboard (opt-in), Ollama (not built).
3. No paused tasks this session — Stage A is complete-and-committed; remaining stages are planned, not halted.

### Current Status
- Branch `feature/stage-a-card-reauthoring` (PR1) — Stage A of the tool-routing-map feature, committed and opened as a PR at shutdown; not merged (awaits user). **Update**: merged as PR #385 on 2026-07-05 (this merge), together with PR #368.

---

## Session 2026-07-05 UTC (v2.49.35 — tool-routing-map Core spec + session-recovery KB article)

**Duration**: ~40 minutes
**Objective**: Resume from the prior session's baseline (Stage A shipped as PR #385); recover and formalize the tool-routing-map feature's Stage Core design (only ever written to a local, non-repo Plan Mode plan file) into a durable spec; resolve the user's concern that the prior 3-hour session's work was "lost."

### Work Completed

#### 1. Session-recovery investigation
User asked whether a prior `/shutdown` had "registered" and worried a 3-hour design session was lost. Verified via git evidence (commit `af48ff8` pushed to `origin/feature/stage-a-card-reauthoring`, PR #385 open/mergeable) that nothing was lost — the prior session's shutdown had already succeeded before this session began. Recovered the full Stage Core design detail (beyond what `SESSION_LOG.md`'s prose summary held) from the Plan Mode plan file at `~/.claude/plans/synchronous-finding-blanket.md` and cross-referenced the raw session transcript (`8b37633e-...jsonl`).

#### 2. Tool-Routing Map — Stage Core spec (docs/specs/pending/TOOL_ROUTING_MAP_CORE_SPEC.md)
Delegated to the `spec-writer` agent (per `CLAUDE.md`'s Agent Trigger Conditions — discussion already concluded last session). Transcribed the already-approved design (local `/sync-tool-map` enumeration skill, fail-open `UserPromptSubmit` injection hook, opt-in `settings.local.json` registration) without reopening any decision. Stage A correctly referenced as already-shipped context (PR #385, not in scope); Stage Optional correctly documented as deferred, not being built. Created on branch `spec/tool-routing-map-core` (off `origin/main`). Registered in `docs/specs/pending/INDEX.md` (Medium priority).

#### 3. New KB article — Claude Code session recovery pattern
`docs/articles/tools/CLAUDE_CODE_SESSION_RECOVERY_VIA_PLAN_FILES_AND_TRANSCRIPTS.md` (Doc Type: Pattern) — documents checking `~/.claude/plans/*.md` and per-session `.jsonl` transcripts under `~/.claude/projects/` before concluding work is lost, and distinguishing "not visible in this new conversation" from "actually lost" via git evidence. `article-auditor` pass caught and fixed a Critical defect (`**Category**:` instead of the required `**Doc Type**:` field — would have failed classification) and a stats-count drift in `docs/articles/INDEX.md` (corrected to Patterns 50 / Total 217). Auditor also flagged a larger, pre-existing INDEX.md stats-table drift (categories don't sum to Total) as out-of-scope for this session — left for a dedicated `/housekeeping`/recount pass.

### Files Modified
- `docs/specs/pending/TOOL_ROUTING_MAP_CORE_SPEC.md` (new), `docs/specs/pending/INDEX.md`
- `docs/articles/tools/CLAUDE_CODE_SESSION_RECOVERY_VIA_PLAN_FILES_AND_TRANSCRIPTS.md` (new), `docs/articles/INDEX.md`
- `TEMPLATE_CHANGELOG.md` (v2.49.35 entry), `.claude/AI_INIT.md`, `.claude/AI_UPDATE.md`, `docs/instructions/AI_INIT.md`, `docs/instructions/AI_UPDATE.md` (version bumps)

### Testing Results
- Not applicable — spec + documentation only, no code changed this session.

### Known Issues
- `docs/articles/INDEX.md`'s stats table has pre-existing drift unrelated to this session's changes (category counts don't sum to stated Total; `## 📚 Other` section undercounted by ~16 rows) — flagged by `article-auditor`, needs a dedicated recount pass.
- `docs/staging/TM_101_TOOL_FIT_ASSESSED_NOT_INVOKED.md` — still an untracked stray duplicate of TM #104 sitting in the Staging folder from a prior session; still awaiting user rejection via the Knowledge MCP dashboard's Staging tab.
- PR #385 (Stage A) still open, awaiting user's merge decision.

### Next Steps
1. User to commit/push this branch (`spec/tool-routing-map-core`) and decide whether to open a PR now or continue adding to it.
2. User to merge or continue reviewing PR #385 (Stage A).
3. User to reject the stray `docs/staging/TM_101...md` file via the dashboard's Staging tab.
4. Consider a `/housekeeping` pass — `docs/articles/INDEX.md`'s stats-table drift (flagged this session) plus prior-session pending notes (TM concise-pair backfill, `CONTENT_MAP.md` TM table gap, watchdog-latency doc fix) are accumulating.
5. When ready: implement Stage Core per the new spec (`.claude/skills/sync-tool-map/SKILL.md` + `.claude/hooks/inject-tool-map.ps1` + opt-in docs + Copilot mirror), capturing the measurement baseline (search_knowledge/card-tool invocation frequency) before merging.

### Current Status
- Branch `spec/tool-routing-map-core` (off `origin/main`) — spec + KB article written and audited, not yet committed/pushed.

---
