# Agent Usage Meta-Reflection — 2026-06-28

**Author**: Claude Sonnet 4.6 (self-assessment, this project's Claude instance)
**Context**: New-Project-Template repository · Claude Code session
**Purpose**: Honest, analytical evaluation of how agents are working in practice — what's helping, what creates friction, what has gaps. Companion to `META_REFLECTION_RULES_MCP_ANALYSIS.md`, `REASONING_QUALITY_ANALYSIS_2026_06_28.md`, and `AI_SYSTEM_REFLECTION_2026_06_28.md`.

---

## Available Agents (Current Definition)

| Agent | Purpose | Model |
|-------|---------|-------|
| developer | Implementation, testing, bug fixes | sonnet |
| reviewer | Code review, quality, security | sonnet |
| spec-writer | Technical specifications, planning | sonnet |
| workflow | GitHub Actions, CI/CD | sonnet |
| researcher | Deep research, multi-source analysis | sonnet |
| localization | Translation management, i18n | haiku |
| manual-writer | User documentation | haiku |
| article-auditor | KB article review — duplicate check, doc_type compliance, thin sections | sonnet |
| article-writer | Create new KB article from topic + doc_type | sonnet |

In practice: **reviewer**, **article-auditor**, and **article-writer** account for the overwhelming majority of observed agent invocations. Developer, spec-writer, workflow, and researcher exist in the agent registry but are almost never spawned as subagents — their work happens inline in the main session. Manual-writer and localization are rarely used at all.

---

## 1. What Works Well

### 1.1 Reviewer Agent — Independent Perspective

The reviewer agent's blank-slate context is its primary asset. It reads the diff without knowing the implementation intent, which makes it catch assumptions the author made without noticing. Examples from this session:

- Focus mode review: caught "yes" listed as both a continuation signal and a stop signal in the same rule — a logical contradiction that was invisible to the author because the two bullets were written in different phases.
- Focus mode review: caught `allowed-tools: Read Write Edit Bash` on a purely behavioral skill (no tool calls needed).
- Focus mode review: caught "multi-step task" in the preamble contradicting "at least one tool call" in the definition.

All three findings were genuine, not style preferences. Signal-to-noise was high.

The reviewer also benefits from running after the implementation is complete. Reviewing something you just wrote requires deliberately forgetting what you intended it to do. A fresh agent doesn't have to forget — it never knew.

### 1.2 Inline Review Routing for Pure-Doc PRs

The `review_mode_selection.md` rule routes pure-doc PRs (`.md`, config, version files) to inline review instead of the multi-agent workflow pipeline. This works well. The focus mode PR was correctly classified as pure-doc and reviewed inline — which found the same quality of findings at a fraction of the cost.

The decision table is clear enough to apply correctly without deliberation: check `git diff origin/main...HEAD --stat`, if all files are `.md` or version files → inline. One ground-truth check, then a deterministic route.

### 1.3 article-auditor + article-writer Pipeline

The `/process-article` skill creates a sequential pipeline:

```
write article → audit → fix → implement → cross-link → index → commit
```

The auditor's output is structured enough (section titles, explicit violations) that the follow-on fix step requires no interpretation. The pipeline works because each stage's output is machine-readable for the next stage. This is the only agent workflow in the repo that actually chains agents rather than running them independently.

### 1.4 Discussion Mode (Behavioral, Not Agent-Based)

The `/discussion` skill enforces discussion-first behavior in the main session rather than delegating to an agent. This is the right call. A discussion is a conversation — it requires real-time steering, follow-up questions, and the ability to change direction mid-sentence. An agent can't do this: it returns a result, then waits. The skill correctly keeps discussion in the main context.

Evidence from this session: the focus mode design changed shape three times during the discussion (same safe word vs. separate skill, ESC as fallback, "can it be both?"). None of those pivots would have happened if the discussion had been delegated to a subagent that returned a summary.

---

## 2. What Creates Friction

### 2.1 Most Named Agents Don't Actually Get Spawned

The CLAUDE.md registry lists nine agent types. In observable sessions, developer, spec-writer, workflow, researcher, and localization are implemented as subagents but their work is done inline instead. The developer and spec-writer especially — both represent work that happens in the main session context with full history, not in an isolated subagent.

**The gap**: there's no rule or skill that says when to delegate to a developer agent vs. implementing inline. The current implicit behavior is: always implement inline, unless `/review` is explicitly invoked or `/process-article` runs its pipeline. The registry entries have no corresponding trigger conditions.

### 2.2 Agent Routing Is User-Initiated, Not Automatic

Reviewer runs when the user says "run a review" or types `/review`. The article-auditor runs when `/process-article` is invoked. No agent invocation happens automatically at task completion.

Compare to the hard-stop rules (`branch_before_edit`, `pr_merge_approval`) that fire at observable events without being asked. Those work reliably at ~100%. Agent invocations that depend on being requested work at whatever rate the user remembers to ask.

There's no equivalent of "before opening a PR, always run reviewer" as a structural gate. The `review_mode_selection.md` rule decides which *kind* of review to run — but it only fires when a review is already being requested.

### 2.3 Context Isolation Is the Wrong Default for Follow-On Tasks

Agents start with a blank context window. This is the right default for reviews (fresh perspective, no author bias). It is the wrong default for follow-on implementation tasks.

Pattern that breaks: main session investigates a codebase, builds up rich understanding of file X, Y, Z. Then delegates implementation to developer agent. Developer agent starts fresh, re-investigates files X, Y, Z from scratch, potentially reaches different conclusions, returns. Main session receives a result without knowing what the agent understood or misunderstood.

The `/process-article` pipeline avoids this by keeping all context in structured documents (article file, auditor finding, index). The article is the shared state. When agents operate on shared file-state rather than conversational state, the isolation stops being a problem.

**Lesson**: delegation works well when the task is self-contained (review a diff, audit a file). It creates compounding errors when the delegated task depends on understanding built up in the main session.

### 2.4 Explore Agent Breadth Miscalibration

The Explore agent requires a breadth parameter: "quick", "medium", "very thorough." The caller has to correctly predict how hard the target is to find. This is almost always wrong in the first pass:

- Call with "quick" → agent doesn't find it → retry with "medium" → found, but wasted a round trip
- Call with "very thorough" → agent finds it in the first file it reads → wasted 80% of the compute budget

The parameter means the caller is choosing how much to spend before seeing what's there. There's no adaptive breadth — the agent commits to a search breadth upfront. The right design would be: start quick, escalate if nothing found. The current design requires the caller to predict the answer before getting it.

### 2.5 Multi-Agent Review Overhead on Simple Changes

The full Workflow review pipeline spawns multiple parallel reviewers, then a synthesis agent. For a PR touching one new `.md` rule file, this is expensive and returns mostly noise (security findings on documentation, performance findings on markdown text).

The `feedback_workflow_review_overkill.md` memory captures this. The fix (inline review for pure-doc PRs) is in place. For code PRs, the same memory records an informal threshold: "single-file following established patterns = inline; multi-file/novel patterns = workflow." But that threshold lives in a memory file, not in a rule file — it will not survive to a session that doesn't load that memory. There is no formally documented code-PR threshold in any `.claude/rules/` file.

### 2.6 No Plan Agent vs. Plan Mode Disambiguation

The agent registry includes a `Plan` agent type. Plan mode also exists (`/plan` command, Shift+Tab). Both produce plans. There's no rule or documentation on when to use which.

Observable difference: plan mode is session-scoped (no subagent, same context, Shift+Tab toggles it), Plan agent is isolated (fresh context, returns a result). Plan mode is correct when context from earlier in the session is necessary for the plan. Plan agent is correct when the plan needs an independent perspective (like reviewer does for code).

Neither rule file says this. The two are available in parallel with no routing guidance.

---

## 3. Structural Gaps

### 3.1 No Agent for TM / KB Article Writing in Main Flow

The article-writer agent is invoked via `/process-article` or explicitly by name. But when a TM article is needed after a session failure, the workflow is: main session writes the article manually, then (sometimes) audits it, then commits.

The article-writer agent would produce better-formatted output because it enforces template structure and checks for duplicates first. But there's no rule that says "when writing a new TM or KB article, invoke article-writer." The agent exists but the trigger is absent.

### 3.2 No Post-Review Finding Tracker

The reviewer returns a list of findings as markdown text. There's no structured output: no severity field, no "fixed/not fixed" field, no run-to-run comparison. After a two-round review, findings from round 1 that were fixed in round 2 exist only in conversation history. If the session compacts, that history is gone — but the code changes are on disk. There's no way to know after the fact what was found and what was deferred.

Compare to the article-auditor's output, which is structured enough to action mechanically. The reviewer's output requires the human (or main session) to parse findings, classify severity, and track which were fixed.

### 3.3 No Handoff Protocol Between spec-writer and developer

The spec-writer creates a specification in `docs/specs/pending/`. The developer agent (or inline implementation) should pick it up. In practice: nothing in the spec-writer's output says "here is the path to the spec." Nothing in the developer's prompt says "read the most recent spec in docs/specs/pending/." The handoff is implicit and depends on the caller providing the spec path explicitly.

The `/process-article` pipeline demonstrates the right pattern: every stage leaves an artifact (the article file) that the next stage reads by path. The spec-writer → developer pipeline needs the same explicit artifact-passing contract.

### 3.4 manual-writer Agent Exists With No Entry Point

The CLAUDE.md registry lists manual-writer for docs/manuals/. There's no `/create-manual` skill. There's no rule that says "when writing a user manual, use the manual-writer agent." The docs/manuals/ directory contains three manuals (`USER_MANUAL_PLAN_B_INITIALIZATION.md`, `USER_MANUAL_TEMPLATE.md`, `KNOWLEDGE_MCP_SERVER_MANUAL.md`) — all written without the manual-writer agent. There's no workflow connecting the existing content to the agent.

The agent is a dead branch in the registry: defined, routable in theory, unreachable in practice because no trigger exists.

### 3.5 reviewer Agent Has No Baseline Configuration

The reviewer agent is invoked with whatever prompt the calling skill generates. There's no canonical "what the reviewer always checks" that's agent-level rather than caller-level. The reviewer quality depends entirely on the prompt quality — which varies between the `/review` skill invocation and an ad-hoc "run a reviewer" request.

The article-auditor by contrast has a structured checklist baked into its agent definition. It always checks: duplicate coverage, doc_type compliance, thin sections. The output is consistent run to run.

---

## 4. Honest Assessment of Agent Reliability

| Agent | Registry | Reliability | Notes |
|-------|---------|------------|-------|
| reviewer | CLAUDE.md | High when invoked | Invocation is user-gated, not automatic |
| article-auditor | CLAUDE.md | High | Clear checklist, structured output |
| article-writer | CLAUDE.md | High | Enforces template; works well in pipeline |
| Explore | System-level | Medium | Breadth miscalibration creates retry waste |
| developer | CLAUDE.md | Not measured | Work happens inline; agent is never spawned |
| spec-writer | CLAUDE.md | Not measured | Same |
| workflow | CLAUDE.md | Not measured | Same |
| researcher | CLAUDE.md | Not measured | Same |
| Plan | System-level | Not measured | Overlap with plan mode unresolved |
| manual-writer | CLAUDE.md | Not measured | No entry point |
| localization | CLAUDE.md | Not measured | No invocations observed |

"Not measured" agents are a reliability unknown. They might be excellent — the agent definitions exist and the model capability is there. But they've never been tested in this project's context, which means the first real invocation is also the first quality check.

---

## 5. What Would Improve Agent Usage

### 5.1 Convert "reviewer should be run" to a structural gate

Add a pre-PR gate equivalent to `branch_before_edit`. Before any `gh pr create` call, a reviewer invocation should be required (or explicitly waived). The `pr_merge_approval.md` rule stops merges without approval. There's no equivalent rule stopping PR creation without a review step.

The `review_mode_selection.md` rule decides which kind of review. It needs a trigger that fires at PR creation time, not only when a review is explicitly requested.

### 5.2 Explicit trigger conditions for each agent

For each agent in CLAUDE.md, add a "fires when" column:

| Agent | Fires When |
|-------|-----------|
| reviewer | Before any PR creation; after any implementation completes |
| article-auditor | After writing any new KB article or TM |
| article-writer | When user requests a new KB article (not when writing inline) |
| developer | When spec exists and implementation is delegatable |
| manual-writer | When user requests a doc in docs/manuals/ |

Without "fires when" conditions, agents are a menu the user has to consciously order from. With them, they become automated pipeline stages that run without being asked.

### 5.3 Structured reviewer output format

Define a schema for reviewer findings:

```markdown
## Finding #N — [Severity: Critical/Moderate/Minor]
**File**: path/to/file.md:line_N
**Issue**: [what]
**Fix**: [how]
```

This makes it possible to: filter by severity, track fixed vs. deferred findings across rounds, and extract findings as TM candidates automatically. Unstructured prose makes all of this manual.

### 5.4 Spec-writer → developer artifact contract

Spec-writer skill should end with: `Spec written to docs/specs/pending/SPEC_NAME.md`. Developer invocation should begin with: `Read docs/specs/pending/SPEC_NAME.md and implement`. The spec path should be explicit in both directions.

### 5.5 Document Plan agent vs. plan mode in task_assessment

Add a row to the task_assessment decision:

| Condition | Action |
|-----------|--------|
| Plan needs session context | Use plan mode (Shift+Tab) — same context window |
| Plan needs independent perspective | Use Plan agent — fresh context, no author bias |

The distinction matters: architectural planning where you have already investigated the codebase → plan mode. Initial scoping where you want an unbiased breakdown → Plan agent.

---

## 6. Systemic Observation

**The most effective agents are the ones with explicit pipeline positions.** article-auditor and article-writer succeed because `/process-article` defines exactly when they run, what their input is, and what their output should be. They're not "available to use" — they're "required steps in a named pipeline."

The reviewer agent is nearly as effective because `/review` is a clear skill invocation, and `review_mode_selection.md` defines the routing logic. It's not quite a pipeline position because the invocation is still user-initiated — but the route from "user says review" to "reviewer agent fires" is short and unambiguous.

Every other agent in the registry lacks this. They exist as capability definitions without pipeline positions. Capability without a trigger is latent value — present in theory, absent in practice.

**The actionable conclusion**: define pipelines, not agent menus. For each agent that should be used regularly, write the skill that triggers it and the rule that says when the skill fires. Without that chain, the agent capability is irrelevant.

---

*Written as honest self-assessment. Goal: identify where agent architecture has real gaps, not catalog agents for documentation purposes.*
