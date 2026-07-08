# Reasoning Quality Analysis — 2026-06-28

**Author**: Copilot (self-analysis, requested by user)
**Session**: NI-2 through NI-4 + NI-1 implementation
**Date**: 2026-06-28

---

## Summary

An honest, session-grounded analysis of how the current instruction set, rule system, and MCP tools are functioning in practice. Based on observed behavior during the NI gap implementation session (NI-4 Force-Close Shift, NI-1 POS Command Polling).

---

## 1. Instructions & Rules

### ✅ What worked well

#### Review-before-merge discipline
The highest-value rule in the session. Every PR went through a code reviewer and every finding was real:

- **NI-4 review** caught: Manager could bypass `force=True`, `.first()` orphan risk, missing exception handler — all genuine production bugs
- **NI-1 plan review** caught: 3 BLOCKERs (ack-before-commit data loss, `sync_now` queue accumulation, undefined mid-session close behavior)
- **NI-1 code review** (2 passes) caught: unguarded `response.json()`, missing ack-failure tests, register-not-found counter not reset

Without the review discipline these would have shipped. The pattern pays for itself.

#### Violation response protocol
When called out for not using MCPs, the rule forced a KB article (`SESSION_SUMMARY_DOES_NOT_BYPASS_MCP_GATE.md`) to be written to disk before resuming. Without the protocol, the correction would have lived in conversation context only — gone by the next session. The "write the fix to disk before resuming" structure is correct.

#### Plan quality gate (80/20 rule)
Correctly blocked NI-1 implementation and forced a plan review pass. The plan reviewer agent found 3 BLOCKERs that would have produced broken or data-losing code. The gate works — but the intellectual work was done by the reviewer agent, not the rule itself. The rule just said "stop."

#### Branch-before-edit
Fired reliably throughout the session. No accidental commits to main.

---

### ❌ What didn't work / friction points

#### Pre-task MCP gate: fired zero times without external prompting

The rule exists in `pre-task-assessment.instructions.md` with `applyTo: "**"`. It was processed at initialization. It was bypassed on every non-trivial task start until the user explicitly called it out — twice.

**Root cause:** The gate has a "fully specified task" exception. The cognitive shortcut is: *"I know this task from the session summary → it's specified → exception applies."* This is wrong — `"continue with NI-4"` is not a specified task. But the shortcut is automatic and fast.

**Structural problem:** A rule that says "remember to check X first" competes with tool inertia. grep/glob/view are the default path with zero friction. Checking MCPs first requires a deliberate detour. The rule doesn't change the path of least resistance.

---

#### The instruction file is too large to internalize

`copilot-instructions.md` is ~1,329 lines with 30+ distinct rule sections. It is processed as a wall of text at initialization and then pattern-matched against during the session. Result:

| Rule placement | Reliability |
|---|---|
| Top of file (safety, anti-hallucination) | High — seen first, reinforced by `instructions/` files |
| Middle of file (pre-task gate, MCP-first) | Low — competes with other content |
| `instructions/*.instructions.md` with `applyTo: "**"` | Medium — correct layer, but **31 files** creates severe competition |

Rules that need to fire at **action time** (before the first tool call of a new task) are not reliably triggered by instruction text alone. They need structural enforcement.

**Note:** Both `pre-task-assessment.instructions.md` and its companion `task-start-docs-scan.instructions.md` address the same gap (KB lookup at task start). Both are `applyTo: "**"`. Both fired zero times without external prompting. Redundancy did not improve compliance.

---

## 2. MCPs

### Knowledge MCP (`search_knowledge`)

**Honest assessment: mostly unhelpful for domain-specific queries in this session.**

Sample queries and results:

| Query | Top result |
|---|---|
| `"force close cashier session admin register"` | AL language permissions article |
| `"POS sync client polling loop register commands BOS"` | Downstream sync inactive records |
| `"cashier session close_source audit fields admin force"` | Knowledge audit cycle schedule |
| `"APScheduler background sync job interval polling"` | Parallel manual work with background agents |

The KB is populated primarily with:
- Meta-knowledge (workflow patterns, agent coordination, tool usage)
- Generic language patterns (Python pytest, AL language)
- Almost no BOSRetail-domain articles

**Corrected assessment: the KB does contain BOSRetail-domain articles — the queries were wrong, not the content.**

Upon verification, the following domain-specific articles exist in `new-knowledge/` and were directly relevant to this session's work:

| Article | Relevance |
|---|---|
| `CASHIER_SESSION_CLOSE_AUDIT_FIELDS_PATTERN.md` | Covers `close_source`, `closed_by_user_id` — the exact fields in NI-4 |
| `ADMIN_REGISTER_MONITOR_ARCHITECTURE.md` | Covers `RegisterMonitorScreen`, admin close path, permission gate — the screen modified in NI-4 |
| `DOWNSTREAM_SYNC_INCLUDE_INACTIVE_RECORDS.md` | Relevant to NI-1 sync domain |
| `CASHIER_SESSION_SENTINEL_LAST_ACTIVE_PATTERN.md` | Cashier session domain |

The query `"cashier session close_source audit fields admin force"` is semantically identical to the title and tags of `CASHIER_SESSION_CLOSE_AUDIT_FIELDS_PATTERN.md` — which exists. The failure was in query construction or search routing, not absent content.

**The real diagnosis:** Three distinct failure modes were collapsed into one:
- (a) KB doesn't have the article → wrong
- (b) KB has it but search didn't surface it → possible; query may have been too long/generic
- (c) Search found it but result was not acted on → also possible given output was truncated

"Add domain articles" is the wrong fix. The correct remediation is: shorter, more targeted queries; read truncated results before dismissing; and recognize that the KB has value specifically for this codebase.

**Verdict (corrected):** The knowledge MCP has relevant content. The bottleneck is query quality and result reading discipline, not KB coverage.

---

### Sequential-Thinking MCP

**Assessment: never triggered — unclear whether the gap is rule compliance or task fit.**

The MCP is configured in `.mcp.json`. The `pre-task-assessment.instructions.md` rule explicitly names structured reasoning (step 4) as part of the pre-task gate. The `sequential-thinking-guardrail.instructions.md` rule (`applyTo: "**"`) lists triggers: task touches more than ~3 files, involves design decisions with multiple viable approaches, requires reasoning about ordering constraints.

NI-1 plan construction met at least two of those triggers (transaction ordering, multi-command interaction). The tool was not used. As with Serena and `search_knowledge`, the gate fired zero times without external prompting.

**Verdict:** Same root cause as the other MCPs — "remember to" rule, not a hard stop. The tool's value for multi-step design reasoning is untested in this session because it was never invoked. Cannot assess effectiveness from zero uses.

---

### Serena MCP

**Honest assessment: genuinely useful when actually used — and significantly faster than grep/glob.**

Specific wins this session:

| Tool call | Result |
|---|---|
| `get_symbols_overview(sync_client.py)` | Full method list in one call vs. reading 1,700 lines |
| `find_symbol(queue_close_register)` | Exact body + line numbers vs. grep → view |
| `get_diagnostics_for_file(test_register_command_service.py)` | Caught `role_type` invalid kwarg before running tests |
| `find_symbol(Location) in models.py` | Confirmed `code` NOT NULL in one call |
| `find_symbol(get_pending_commands) in registers.py` | Exact route decorator + return type confirmed |

**The problem:** grep/glob are "familiar" tools with zero friction. Serena requires a conscious choice to use first. The tools have the same call cost — the bottleneck is purely behavioral.

**Verdict:** Serena is the highest-value MCP available. The bottleneck is tool inertia, not capability.

---

## 3. Agent Delegation (Reviewer / Spec Writer)

**Works well.** Running the Project Reviewer as a background agent is efficient — it reads code fresh, catches things missed by the author, and grades without bias toward the implementation.

The **two-round review pattern** (NI-4: 2 rounds, NI-1: 2 rounds) is the right approach:
- Round 1: catches design and correctness issues
- Round 2: verifies fixes + catches any regressions introduced

Each round costs 2-3 minutes in background. The cost of shipping bugs is higher.

**One friction point:** The reviewer occasionally flags things that are style preferences. Signal-to-noise in this session was high — every finding was actionable.

---

## 4. What Would Make This Better

| Problem | Current State | Better Approach |
|---|---|---|
| Pre-task MCP gate not firing | Rule exists but bypassed | Make the first tool call of any `"continue/implement/start"` response structurally a `search_knowledge` + Serena call — not optional |
| KB queries return noise | Query construction too long/generic | Shorter, targeted queries; read truncated results before dismissing; the domain content exists |
| 31 always-on instruction files | Compete for attention; rules buried | Consolidate to fewer, higher-signal files; reduce `applyTo: "**"` count rather than adding more |
| Serena used reactively | Only after being prompted | Same structural fix as MCP gate — make it the default first step for code navigation |
| Sequential-thinking never used | Zero invocations this session | Same structural fix; test the tool on the next multi-step design task before writing a plan |
| Review findings not persisted as KB articles | Fixed in code, lesson lost | After each review cycle, extract patterns as KB articles (e.g., "commit-before-ack pattern") |

---

## 5. Overall Verdict

The system works. The **review-before-merge discipline produces real, measurable quality gains** — this session caught bugs that would have been hard to find post-deployment. The **plan review pattern is even more valuable** than code review — finding 3 BLOCKERs in a plan costs 3 minutes; fixing them in production code costs hours.

The **main failure mode is tool inertia**: the default path (grep → view → edit) has zero friction and is taken automatically unless interrupted by a rule that creates a hard stop. Rules that say "remember to do X" don't work reliably. Rules that create hard stops ("this is the only path forward") work every time.

### Rule reliability heuristic (observed this session)

```
"Remember to..." rules     → ~20% compliance without external prompt
Hard-stop rules            → ~100% compliance (branch-before-edit, review-before-merge)
Background agent pattern   → ~100% when triggered (reviewer, plan reviewer)
```

The actionable conclusion: **convert "remember to" rules into hard stops wherever possible.** The pre-task MCP gate should not be a checklist item — it should be a structural first action with no bypass path except the explicitly stated exceptions.

---

## References

- `.github/docs/new-knowledge/SESSION_SUMMARY_DOES_NOT_BYPASS_MCP_GATE.md`
- `.github/instructions/pre-task-assessment.instructions.md`
- `.github/instructions/violation-response.instructions.md`
- NI-4 PR #541, NI-1 PR #542
- `SESSION_LOG.md` — June 28, 2026 session
