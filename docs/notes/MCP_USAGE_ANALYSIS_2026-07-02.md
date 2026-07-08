# MCP Usage Analysis — New-Project-Template

**Date**: 2026-07-02  
**Trigger**: Discussion on persistent compliance gap — MCP-first routing rules exist but Explore
agents and inline tools fire instead, even when the KB holds the exact answer.  
**Status**: Analysis only — implementation options presented for user decision.

______________________________________________________________________

## 1. Executive Summary

Three root causes confirmed:

- **Too little**: `knowledge-local` (the local KB server) is completely absent from the routing
  table. Serena is absent from the routing table. Two knowledge MCPs are configured but only one
  is documented.
- **Too much**: 24 rules files all loaded at equal weight — no hierarchy, no salience distinction.
  MCP routing table lives in `mcp_tools.md` (1 of 24), not in CLAUDE.md (the highest-salience
  file). Critical routing instructions are diluted in the noise.
- **Colliding**: AL-only MCPs (`al-language-server`, `al-lsp`) are listed unconditionally in the
  routing table, but they are only present in AL/BC project sessions. A non-AL agent reads a table
  that includes tools that aren't loaded in its environment.

The underlying behavioral cause is separate from all three: **behavioral inertia**. Built-in tools
(Explore, Grep, Read) have zero friction. MCP calls require a conscious routing decision that gets
skipped under task pressure. Rules are instructions, not mechanical gates. Compliance doesn't
follow from instruction placement alone — this has been proven across five documented TM failures.

______________________________________________________________________

## 2. MCP Inventory — Configured vs. Documented

### What `.mcp.json` Actually Has (4 servers)

| Key | Transport | Endpoint | Purpose |
|-----|-----------|----------|---------|
| `sequential-thinking` | stdio (npx) | `@modelcontextprotocol/server-sequential-thinking` | Structured reasoning before multi-step plans |
| `knowledge-local` | HTTP | `localhost:9130` | Local KB server — same machine as dev session |
| `knowledge` | HTTP | `betzagbcdev04:9130` | Remote/team KB server |
| `serena-new-project-template` | HTTP | `localhost:9128` | Project-scoped symbol navigation (AL/BC) |

### What `mcp_tools.md §Available MCPs` Documents

| MCP listed | Actually in `.mcp.json`? | Issue |
|------------|--------------------------|-------|
| `knowledge` | Yes (remote) | Missing: no mention of `knowledge-local` (local) |
| `sequential-thinking` | Yes | Correct |
| `al-language-server` | **No** | Listed unconditionally; AL/BC init-only |
| `al-lsp` | **No** | Listed unconditionally; AL/BC init-only |
| `knowledge-local` | Yes | **Completely absent from table** |
| `serena-new-project-template` | Yes | **Absent from routing table** (appears only in usage-guidance section) |

### Gap Summary

4 servers configured. The routing table documents 2 correctly, lists 2 that are AL-conditional
without a scope qualifier, and omits 2 entirely.

______________________________________________________________________

## 3. Rules Architecture Audit

### Volume and Weight

- **24 rules files** in `.claude/rules/` — all auto-loaded at equal weight every session
- No hierarchy, no tiering, no distinction between "must follow" and "reference material"
- CLAUDE.md references `mcp_tools.md §KB Lookup Guardrail` but does not inline the routing table

### Salience Problem

The MCP routing table requires a conscious file-open to read. In the documented failure pattern,
the routing decision is skipped before the first tool call is made — the file never gets opened.

Rules that fire at the moment of action must be visible without requiring a secondary open.
CLAUDE.md is auto-loaded and read first; `mcp_tools.md` is auto-loaded but is 1 of 24 with
equal weight.

### No Mechanical Enforcement

- `.claude/hooks/` does not exist
- `.claude/settings.json` has no `hooks` key
- No pre-tool hook intercepts Explore agent calls before they fire
- All enforcement is instruction-based — depends on the agent applying rules before acting

Note: global user-level Stop hooks exist (`~/.claude/settings.json` — audio notification on
session end). These are not tool-selection enforcement hooks and serve a different purpose.

### Stale Count in AI_INIT.md

`AI_INIT.md` Step 5 has a verification command: `ls .claude/rules/*.md | wc -l` with
`# expect 15`. Current count is 24. Same category of drift as the routing table — a
human-maintained number that hasn't tracked additions. Minor but part of the drift pattern.

______________________________________________________________________

## 4. Compliance Gap Analysis

The persistent failure: agent reads the instruction "scan specialized tools first," then calls
an Explore agent or Grep instead. Documented five times across separate TMs. Each time, a new
rule was written. The next session produced the same failure.

**Why rules alone don't work:**

Built-in tools (Explore, Grep, Read, Edit) have zero friction — they are the default response
to any task. MCP calls require:
1. Recognizing that a specialized tool might exist
2. Identifying which one fits
3. Loading its schema via ToolSearch (deferred tools)
4. Calling it

Under task pressure, step 1 gets skipped. The routing check never fires. The automatic response
is already in motion.

This is not a comprehension failure — the agent has read and applied the rule correctly in the
same session where it later violated it. It is a behavioral inertia problem: the wrong path has
zero friction and fires automatically; the right path requires a conscious interruption.

**What instruction-based rules can and cannot do:**

Instructions can specify what should happen. They cannot block what automatically happens.
Only a mechanical gate (a hook that fires before the tool call) can interrupt the automatic path.

______________________________________________________________________

## 5. Failure Pattern Catalog

Five TMs document specific MCP-compliance failures in this project:

| TM | Failure | Outcome |
|----|---------|---------|
| TM #73 | Explore agent used instead of knowledge MCP at task start | New rule written — no change in compliance |
| TM #75 | Same failure, second session | Rule moved to higher-salience location — no change |
| TM #79 | Same failure, third session | Rule rewritten with behavioral gate framing |
| TM #81 | Root cause diagnosed: behavioral inertia; description-based routing introduced | Compliance improved but not solved |
| TM #87 | KB lookup and code navigation treated as alternatives; only one fired | Rule updated: both must apply to implementation tasks |
| TM #94 | Agent read wrong files during review (built-in tool inertia on file reads) | Ground-truth diff check added to review rule |
| TM #97 | Session summary tasks described as known → task_assessment gate skipped | Gate clarified: session summaries never bypass it |

Pattern: each fix addresses the specific symptom. The next session finds a new expression of
the same underlying cause. No fix has addressed the zero-friction path that fires automatically.

______________________________________________________________________

## 6. Core Insight: Description-Based Routing

TM #81 established: **"descriptions ARE the routing table."** When MCPs are loaded, their tool
descriptions tell the agent what each tool does and when to use it. Enumerating them by name in
a rules file creates a parallel routing table that drifts from reality — as the phantom entries
in `mcp_tools.md` demonstrate.

The correct model: MCP tool descriptions are the primary routing signal. Rules files add
guidance that can't live in a description (e.g., usage guardrails, project-specific constraints).

**Two-audience placement model:**

For MCPs that need explicit usage guidance beyond their description (knowledge MCP has the
3-lookup guardrail and local vs. remote distinction), that guidance belongs in two places
serving different audiences:

| File | Audience | Content | Fires when |
|------|----------|---------|-----------|
| `AI_INIT.md` | Someone initializing a new repo from this template | Awareness: what MCPs are configured, what each does, what the knowledge MCP is for | Once, on `/initialize` |
| `CLAUDE.md` | Every agent in every daily session | Operational: 3-lookup guardrail, prefer knowledge-local when on-machine, offline fallback | Every session (auto-loaded) |

Note: `AI_INIT.md` already carries enforcement language ("Required MCP Pre-flight Tools —
these apply throughout every development session"). The issue is not what the file can carry
but when it fires. AI_INIT.md is rarely re-read after the first session — its rules only
take effect if a developer consciously re-reads it. CLAUDE.md fires automatically every
session and is the reliable enforcement surface.

**Analyst's conclusion**: The two-audience model is the recommended direction. Both files
should be updated. `mcp_tools.md` should lose its unconditional MCP enumeration — AL MCPs
get a scope qualifier, `knowledge-local` and Serena get routing-table entries, Serena's
active-project check stays. Operational guardrails move inline to CLAUDE.md. The offline
fallback path (`docs/articles/tools/KNOWLEDGE_MCP_SERVER.md`) survives unchanged.

______________________________________________________________________

## 7. Options

### Option A: Accuracy fix only
Fix `mcp_tools.md` without changing architecture: add scope qualifier to AL MCPs, add
`knowledge-local` row, add Serena row. Minimal effort. Doesn't fix behavioral inertia.
**Note: Option A is subsumed by Option B** — if B is chosen, the table is replaced entirely
and A's fixes become irrelevant. Only choose A if B is deferred.

### Option B: Description-based routing + two-audience placement (Recommended)
- Remove unconditional MCP enumeration from `mcp_tools.md`
- Add knowledge-MCP awareness block to `AI_INIT.md` (one-time init orientation)
- Add knowledge-MCP operational block to CLAUDE.md (3-lookup guardrail, local vs. remote,
  offline fallback) — inline, not requiring a secondary file open
- AL MCPs keep their entry in `mcp_tools.md` with a `(AL/BC projects only)` qualifier
- Serena gets a routing-table row in `mcp_tools.md`
- Let tool descriptions handle routing for everything else

Addresses accuracy, salience, and the two-audience gap. Moderate effort.

### Option C: Add Claude Code hooks
Pre-tool hook on the Agent tool surfaces a stop before an Explore agent fires.
**The only mechanical option** — addresses behavioral inertia directly, not just salience.
Shell command: can surface a message and require acknowledgment; cannot silently redirect.
No project-level hooks currently exist — infrastructure needs to be built from scratch.
Higher effort; highest expected impact on the compliance gap.

### Option D: Consolidate rules
Reduce 24 equal-weight files to a tiered structure (must-follow / reference / AL-specific).
Addresses attention dilution. High effort, risk of losing context during consolidation.
Does not address behavioral inertia.

______________________________________________________________________

## 8. Recommended Next Steps

Options B and C address different layers of the problem and are not mutually exclusive:
- **B** fixes the accuracy and salience problems (what the routing table says, where it lives)
- **C** adds mechanical enforcement (blocks the wrong path rather than just instructing against it)

Running B without C leaves behavioral inertia intact — a better-placed rule that still doesn't
fire at the moment of action.

Running C without B means the hook fires against a routing table that's still stale.

Suggested sequence: B first (lower effort, removes stale state), then C (mechanical gate).
