# AI System Meta-Reflection — 2026-06-28

**Author**: Claude Sonnet 4.6 (self-assessment)  
**Context**: BE-terna Retail project · Claude Code session  
**Purpose**: Honest, analytical evaluation of how reasoning, rules, and MCPs function in practice — what helps, what creates friction, what has gaps.

---

## 1. What Actually Works Well

### 1.1 The `branch_before_edit.md` rule

The edit-boundary anchor design is the right call. Rules that fire at session start ("create a branch before work") fail because the session-start context is gone by the time the first Edit call happens. Anchoring the check to the Edit/Write tool call boundary means it fires exactly when it matters. This session: the check fired correctly before writing this file.

### 1.2 `no_apology.md`

Simple, clear, and actionable. "Root cause + fix" vs. "I'm sorry" is a genuine behavioral improvement. The rule doesn't try to change tone globally — it specifically replaces useless words with useful structure (what / why / what's next). Easy to apply consistently.

### 1.3 `tool_retry.md` (2-attempt limit)

The 2-retry circuit-breaker prevents the silent loop failure documented in TM #X. The decision tree is clear: attempt 1 fails → rephrase once → attempt 2 fails → switch strategy or surface. In practice this catches the failure mode where the model keeps retrying the same query with slightly different words, wasting context.

### 1.4 `pr_merge_approval.md`

Single-responsibility rule with a bright line: open PR ≠ merge PR. No ambiguity, no exceptions, no "unless the user said X earlier." Every PR requires its own merge instruction. Works because the rule scope is narrow and the failure cost is high (irreversible).

### 1.5 `list_pending_work.md`

Good behavior change: replacing "What's next?" with a list drawn from session context. It shifts recall burden from user to system. In practice it works because SESSION_LOG.md, open test checklist items, and git state are always readable. The rule is correct about where the data lives.

### 1.6 `violation_response.md`

The structure — stop → RCA → systemic fix → resume — is the right shape. A rule violation that gets acknowledged and ignored recurs. The key insight is that only disk-persistent fixes prevent recurrence (context doesn't survive sessions). In practice it creates good artifacts (new rule files, TM entries) that compound over time.

---

## 2. What Creates Friction

### 2.1 Serena Port Mismatch: Rules vs. Reality

**The problem**: `CLAUDE.md` and `al_bc_serena.md` say use `mcp__retail__*` (port 9122). The user's memory file (`feedback_serena_port_this_pc.md`) says: port 9121, tool prefix `mcp__retail_local__*`. These directly contradict each other.

**Effect**: Every session, the rule says one thing, the memory file says another. If the memory file isn't loaded first, the first Serena call will fail (wrong prefix → tool not found). Recovery requires checking the memory, but by the time the failure surfaces the context cost is already paid.

**Root cause**: The port map in `CLAUDE.md §MCP Servers` is a project-level default. The memory file records a machine-specific override. There's no merge strategy defined: which wins? In principle the memory should override the project default, but the project rule is more prominent.

**What should change**: The MCP server table in `CLAUDE.md` needs a "machine override" note, or the memory should be surfaced as a mandatory check before any Serena call. Currently neither mechanism enforces the override reliably.

### 2.2 `mcp_tools.md` Port References

Same problem at a different layer. `mcp_tools.md` lists `mcp__retail__*` (port 9122) as the default for this repo. The tool routing table, the Serena-first rule, and the fallback sequence all reference the wrong prefix for this machine. A new session following the rule file verbatim will fail on the first Serena tool call.

This is a single-point-of-truth violation: the same configuration exists in CLAUDE.md, mcp_tools.md, al_bc_serena.md, and the memory file, with different values. Updating one doesn't propagate.

### 2.3 `discussion_first.md` — Scope Boundary is Ambiguous

The rule says "single-line bug fixes" are exempt. In practice, the boundary between "single-line bug fix" and "non-trivial" is unclear. Examples from this session that sit on the boundary:

- Fixing `InitializeRetailSetup()` to add two lines: technically "small" but required understanding the No. Series pattern, test isolation, and `LibraryUtility.UpdateSetupNoSeriesCode`. Was this a discussion-first case? The rule says no (bug fix), the plan quality gate might say yes (touched a shared test library).
- Resolving merge conflicts in three permission set files: not a "bug fix" but also not a feature. No discussion happened, and none was needed. The rule would technically require discussion, but it added no value.

The rule works well for new features. It creates unnecessary friction for bug fixes and refactors that have a clear, bounded scope.

### 2.4 Rule Layering — Pre-Task → Discussion → Planning → Quality Gate

The sequence `task_assessment.md` → `discussion_first.md` → `plan_quality_gate.md` creates four sequential gates before any implementation begins. In theory this is correct. In practice:

- Gate 1 (task assessment): fires reliably — it has an explicit pre-edit trigger
- Gate 2 (discussion): fires inconsistently — depends on recognizing "non-trivial"
- Gate 3 (plan quality gate): fires only after a plan exists, which requires gate 2 to have produced a spec
- Gate 4 (implementation): proceeds only after a grade B or higher

For straightforward work (bug fix with a known root cause), this pipeline is too long. For architectural changes, it's appropriate. The gates don't have a "fast-track" path for work that is clearly scoped but not "single-line."

### 2.5 `compaction_stop.md` — Manual Process, Easy to Miss

The rule says: before running `/compact`, write paused tasks to disk. This is correct reasoning (halt state is conversational, compaction discards conversation). But the rule depends on me recognizing that compaction is about to happen and manually writing the state first.

In practice, context compaction is triggered by the user running `/compact` — a single command. Between "I should halt this task" and "the user compacts," there's a window where I might not have written the halt state. The rule helps but doesn't mechanically enforce the write.

---

## 3. MCP Availability Gaps

### 3.1 AL LSP MCP (`mcp__al-lsp__*`) — Structurally Broken

The AL LSP MCP requires `al launchlspserver`, a command that doesn't exist in the stable `al` tool (v17.0.34). It requires the `18.0.x-beta` prerelease of `Microsoft.Dynamics.BusinessCentral.Development.Tools`. This has been identified, documented, and the fix is known — but blocked by the `al` binary being locked while Claude Code runs.

Effect: Every session, `al_lsp_*` tools are in the deferred tools list but will fail if called. The `al_lsp_restart` tool will crash. The rule `al_bc_serena.md` lists LSP as a fallback — that fallback is non-functional on this machine.

**What's missing**: A session startup check that detects whether the LSP is actually running before any LSP tool is called. Currently there's no pre-flight gate.

### 3.2 Serena — No Explicit Offline Detection

The rules say: if Serena is unavailable, "surface to user immediately, don't fall back to grep." The procedure is correct. But there's no early detection: the offline state only becomes known when the first Serena tool call fails. In a session that starts with a large AL task, that failure happens mid-investigation, not at the beginning.

A startup check calling one cheap Serena tool (e.g., `get_project_path` or similar) would catch this before any AL work begins. This isn't currently part of the initialize sequence.

### 3.3 Knowledge MCP — `get_pattern` Routing Bug

The memory file `project_get_pattern_routing_bug.md` records: `get_pattern` mis-routes on AL-specific topics, returning the wrong article. The workaround is `search_al_language`. But the rules in `mcp_tools.md` still list `get_pattern` in the quick reference for "Known topic name" lookups. The rule and the memory file disagree, and the memory file is probably newer.

---

## 4. Context Survival — What Persists, What Doesn't

### 4.1 What survives session boundaries (reliable)
- Files on disk: rules, SESSION_LOG.md, specs, TMs
- Git history: branch, commits, PRs
- Memory files (`~/.claude/projects/.../memory/`)
- Serena memories (if written before shutdown)

### 4.2 What doesn't survive (known gaps)
- Halt/pause signals — "don't continue this task" is conversational state only
- Open investigation threads — which file was being read, which hypothesis was being tested
- Tool call results from the previous session — must be re-fetched
- Mid-compilation state — which errors were already resolved vs. newly introduced

### 4.3 What compaction loses that matters

Compaction is goal-oriented: it preserves planned tasks and stated intentions but discards constraint state. "Do X" survives. "Don't do X" often doesn't. The `compaction_stop.md` rule exists precisely because of this asymmetry. In practice, negative instructions (pauses, halts, "not this approach") are the most fragile category of conversational state.

---

## 5. Reasoning Pattern Observations

### 5.1 The violation → RCA → fix loop creates good artifacts but high interruption cost

When `violation_response.md` fires, the correct behavior is: stop the task, do RCA, write a rule, then resume. This is right for preventing recurrence. The cost is real: task A is interrupted, RCA for task B is written, then task A resumes — sometimes several turns later. For a user who wanted task A done, the interruption feels expensive even when the outcome is a better system.

The asymmetry: rule improvements compound forever; the task interruption is paid once. Long-run this is the right trade. Short-run it can frustrate a user who has a deadline.

### 5.2 Plan quality gate grading is subjective

Grades A/B/C/D are defined by conditions: "all steps concrete," "no open BLOCKERs," "1–2 small open questions." In practice, I apply these grades as self-assessments, which means a grade A plan that I rate correctly might have a different grade from a user's or reviewer's perspective. The grading rubric is useful as a checklist but not as an objective measure.

The "safe word" bypass ("just do it") is a pressure valve that works but creates a log: every safe word use means the quality gate failed to block something the user decided to push through anyway. Those are leading indicators of future problems — but they're not tracked.

### 5.3 The 80/20 rule creates pressure to over-plan simple tasks

"80% planning, 20% implementing" is the right ratio for architectural changes. For a two-line bug fix, spending 80% of effort on planning would be absurd. The rule applies "to any feature touching more than ~3 files" — but in practice, scope is ambiguous until investigation reveals it. A task that looks like a 2-file change can expand mid-investigation.

This creates a cycle: quick task → start inline → discover complexity → re-invoke task assessment → plan quality gate → back to discussion. The right behavior, but the user experiences it as repeated gear-switching.

---

## 6. Gaps Not Covered by Any Rule

### 6.1 No rule for "when to update a stale memory file"

Memory files can become wrong. `project_get_pattern_routing_bug.md` may have been fixed upstream. `feedback_serena_port_this_pc.md` records port 9121 — but what if the server was reconfigured? There's no procedure for "at session start, verify that these memory-recorded facts are still true." The memory system is write-heavy, read-assumed-correct.

### 6.2 No rule for "what to do when compilation has cascading errors"

When the AL compiler returns 40+ errors after a change, some are root causes and others are cascades. There's no rule guiding whether to fix root causes first, fix all errors in file order, or use `al_getdiagnostics` with filtering to find the spine of the issue. In practice I apply implicit heuristics — but an explicit cascade-first strategy would be faster and more consistent.

### 6.3 No rule for test isolation failures specifically

The two test failures this session were both test isolation failures (ambient DB data polluting deterministic tests). There's no rule or pattern doc for "when a test fails on a populated DB but passes on empty DB, check `Initialize()` for missing field resets." The fix was discovered through investigation, not from a procedure. This pattern will recur.

### 6.4 No systematic "session end verification" before a PR merge

The three-gate merge (Compilation ✅ → BC test execution ✅ → User confirmation ✅) is documented in CLAUDE.md. But there's no explicit check for: "are there uncommitted changes on any file that should be part of this PR?" In the PR #162 merge this session, the checklist had uncommitted changes that had to be separately committed before the merge was clean. A pre-merge `git status` check is implied but not explicitly required.

---

## 7. Summary: What the System Does Well vs. What Needs Work

| Area | State | Notes |
|------|-------|-------|
| Rule anchoring (edit boundary) | ✅ Works | `branch_before_edit.md` fires at the right moment |
| Serena port configuration | ❌ Friction | Rule says 9122, machine needs 9121; no merge strategy |
| AL LSP MCP | ❌ Broken | `al launchlspserver` absent in stable `al` tool; known fix, blocked |
| Discussion-first gate | ⚠️ Inconsistent | Works for features; over-fires on scoped bug fixes |
| Plan quality gate | ✅ Correct shape | Grading is subjective; "just do it" bypass is a pressure valve |
| Violation response | ✅ Correct | Creates durable artifacts; interruption cost is real but worth it |
| Compaction halt-state | ⚠️ Manual | Right procedure but not mechanically enforced |
| Memory freshness | ❌ Gap | No procedure to validate stale memory entries |
| Knowledge MCP routing | ⚠️ Bug | `get_pattern` mis-routes AL topics; memory workaround conflicts with rule |
| Context survival | ✅ Understood | Negative instructions are the most fragile category |
| Test isolation failures | ❌ Gap | No procedure doc; pattern will recur |
| Pre-merge uncommitted check | ⚠️ Gap | Implied but not explicit in three-gate sequence |

---

## 8. Highest-Value Fixes

In priority order:

1. **Resolve the Serena port conflict**: Either update `CLAUDE.md`/`mcp_tools.md`/`al_bc_serena.md` to reflect the machine-specific port, or add an explicit "memory overrides project default" instruction for MCP configuration. Currently three rule files and one memory file contradict each other.

2. **Add Serena startup probe to the initialize sequence**: One cheap Serena call at session start catches offline state before any AL work begins. Currently offline state is discovered mid-task.

3. **Reconcile `mcp_tools.md` quick reference with the `get_pattern` routing bug**: The table says `get_pattern` for known topics; the memory says use `search_al_language` for AL topics. One of them needs to win, and the memory is more recent.

4. **Add a test isolation failure pattern to the KB**: "Fails on populated DB, passes on empty DB → check `Initialize()` for missing field resets" is a recurring AL test pattern worth documenting.

5. **Make discussion-first scope explicit about refactors and merge conflict resolution**: These two categories create unnecessary gate-checks. A brief explicit carve-out would reduce friction without removing the gate for genuine feature work.

---

*Written as an honest self-assessment. The goal is to identify where the rule system has real gaps, not to catalog what works for documentation purposes.*
