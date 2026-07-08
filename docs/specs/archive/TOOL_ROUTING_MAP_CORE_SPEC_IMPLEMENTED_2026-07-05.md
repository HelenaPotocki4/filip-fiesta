# FEATURE: Tool-Routing Map — Stage Core (Local Per-User Enumeration + Per-Turn Injection)

**Status**: Implemented (2026-07-05)
**Branch**: `spec/tool-routing-map-core`
**Estimated effort**: ~6-8h
**Created**: 2026-07-05

> **Implementation note (2026-07-05)**: Stage Core built exactly as specced — see
> `.claude/skills/sync-tool-map/SKILL.md`, `.claude/hooks/inject-tool-map.ps1`,
> `.claude/tool-map.example.json`, `.github/skills/sync-tool-map/SKILL.md` (Copilot mirror),
> `docs/articles/tools/TOOL_ROUTING_MAP.md` (setup doc). Fail-open verified directly: missing
> map file, malformed map JSON, empty stdin, and malformed stdin JSON all exit 0 with the
> fallback message. No network calls in the hook. The hook is **not** registered in this
> machine's `settings.local.json` — registration remains an explicit per-user opt-in step, as
> designed. **Outstanding per the Measurement section below**: the pre-merge Analytics-tab
> baseline capture is a manual dashboard step for the user to perform before merging — it was
> not captured as part of this implementation pass.

---

## Overview

This spec covers **Stage Core** of the tool-routing-map feature — the actual MVP. It also
documents **Stage Optional** for completeness (explicitly deferred, not being built now).

**Stage A (re-authoring the 6 hardcoded Knowledge MCP topic cards + a clobber-safe DB
migration) already shipped** in PR #385 on branch `feature/stage-a-card-reauthoring` — it is
not part of this spec's implementation scope. It is referenced here only as prior context and
as the "source of truth" that Stage Core's enumeration step will read from.

This design was fully worked out in a prior session via a multi-agent workflow plus three
independent Opus 4.8 adversarial reviews, which caught and produced fixes for a Stage-A
data-loss risk and dashboard security/clobber issues before Stage A was approved and merged.
**This spec transcribes that already-approved design — it does not reopen any design
decision.** Where the source design states something is deliberately deferred or out of
scope, this spec keeps it that way.

---

## Problem Statement

AI agents reliably default to zero-friction built-in tools (`Grep`/`Read`) instead of the
specialized MCP tools that would answer better — above all the Knowledge MCP server's
`search_knowledge` / topic-card tools.

**Root cause** (this repo's own Teachable Moments — TM #73/#81/#104): specialized MCP tools
are **deferred** — the agent sees only their *names*, not their descriptions, until it
fetches schemas via `ToolSearch`, which it usually never does. Tool descriptions are read at
selection time and *are* the routing signal (TM #81), but a deferred tool's description is
invisible at exactly that moment.

Six **text-only** revisions of `.claude/rules/task_assessment.md` (TM #79, #81, #87, #97,
#103, #104) failed to fix this. TM #104 explicitly leaves "a session-level nudge hook" as the
unbuilt open intervention — **this feature is that intervention.**

## Why This Shape (Decisions Already Made — Do Not Reopen)

A multi-agent diagnosis plus an Opus adversarial review concluded:

1. The failing trigger is **semantic** ("is this question tool-shaped?"), which no syntactic
   hard-gate can judge.
2. The strongest available lever is making the right tool's description **visible at the
   decision point**.
3. Tool-description routing degrades past ~20 tools and cliffs past ~40
   (`.claude/agent-memory/researcher/project_mcp_tool_routing_research.md:14`) — the map must
   be compact and capped.

User decisions, final:
- The map lives in a **local per-user file** — tools differ per user/machine, must work
  offline, server must remain optional.
- **Ollama/dynamic routing is optional, not required** for Stage Core.
- **No new callable `which_tool` MCP tool** — adding tools worsens the routing cliff this
  feature exists to fix.

## Intended Outcome

At the start of each user prompt, a compact, per-user map of "what tool for what" is
force-injected into the agent's context — regenerated per session, re-injected on every
user-prompt submission — turning deferred-and-invisible tool descriptions into
visible-at-decision-time routing guidance. (Cadence is per user message, not per tool turn —
see C2.)

**Honestly bounded** (see [Honest Ceiling](#honest-ceiling--what-this-does-not-do)): this
forces *presence* of guidance, not *obedience*.

---

## Stage A — Already Shipped (Context Only, Not In Scope Here)

**Reference only — do not redo, do not re-open.** Shipped in PR #385,
branch `feature/stage-a-card-reauthoring`.

Rewrote the 6 default Knowledge MCP topic cards' `when_to_use`/`description` fields from
passive contents-descriptions ("Use to find lessons about error types") into action-triggered
phrases ("BEFORE implementing any pattern/posting/permission-check — check here first for a
documented incident"). The Teachable Moments card was the highest-value single edit.

- File: `knowledge-mcp-server/server.py:341-458` (`DEFAULT_TOPIC_CARDS`; TM card `:441-457`).
- A one-shot migration `_migrate_reauthor_default_cards_v1` was added to the startup block
  (`:8869-8877`, following the `_migrate_structured_description_v1:8875` pattern). It is
  clobber-safe: it only overwrites a card if its stored `when_to_use` still equals the frozen
  old default — user-customized cards are preserved. New text is read live from
  `DEFAULT_TOPIC_CARDS` (no duplicated-string drift).
- **Honest framing** (carried forward from the approved design): these cards are deferred in
  the agent's roster, so their improved text is invisible at selection time on its own.
  Stage A's real payoff is (i) dashboard text, (ii) text the agent gets if it
  ToolSearch-fetches, and (iii) improving the source text that Stage Core enumerates and
  injects. Stage A is "improve the source of truth," not "fix routing" — that is Stage Core's
  job.

---

## Stage Core — Local Enumeration Skill + Per-Turn Injection Hook (THIS SPEC'S SCOPE)

Fully local, offline, per-user. **No server dependency.**

### C1 — Enumeration/Distill Skill

New skill: `.claude/skills/sync-tool-map/SKILL.md`.

- Frontmatter: `allowed-tools: Read Write Bash` — mirrors the `.claude/skills/note/SKILL.md`
  toolset (verified: `note`'s frontmatter is `allowed-tools: Read Write Edit Bash`; sync-tool-map
  does not need `Edit` since it only writes a fresh JSON file each run, not incrementally
  editing an existing one).

**Workflow the skill instructs the agent to perform** (only the agent itself, in its own
running session, has visibility into its own full tool roster — this cannot be done by an
external script):

1. **List tools from context.** Loaded tool descriptions are free to read (already in
   context). Deferred tools show names for free too (no schema fetch needed just to see the
   name exists).
2. **Select the tools worth routing among.** Specialized/MCP tools plus a few key built-ins.
   `ToolSearch`-fetch descriptions for the deferred ones in that selected set only — not the
   full roster. **Cap at ~15-20 entries** (per the routing-cliff research cited above). Do
   **not** enumerate all ~90 available tools; selection is a deliberate curation step, not an
   exhaustive dump.
3. **Distill each to a one-line trigger phrase.** Action-triggered framing (same style as
   Stage A's card rewrites) — "BEFORE doing X, use tool Y" rather than "tool Y does X."
4. **Write the local map file** `.claude/tool-map.local.json`:
   ```json
   {
     "tool_set_hash": "<hash of sorted tool-name set>",
     "generated": "<ISO date>",
     "text": "<pre-rendered compact block for injection>",
     "tools": [
       { "name": "<tool name>", "trigger": "<one-line trigger phrase>" }
     ]
   }
   ```
5. **Cheap cache validation.** Before re-distilling, compute the hash of the current sorted
   tool-name set and compare against the stored `tool_set_hash`. If unchanged, skip all
   re-distillation work — tool names are free to read, so this check costs nothing. Only
   fetch/distill when the hash differs (toolset changed since last run).

### C2 — Injection Hook

New tracked script: `.claude/hooks/inject-tool-map.ps1`.

Behavior:
- Read stdin JSON via `$input | Out-String | ConvertFrom-Json`; take `.cwd` from the parsed
  object to locate `<cwd>/.claude/tool-map.local.json`. Using the hook payload's `.cwd` (not an
  assumed fixed path) handles multi-project setups correctly and avoids the cwd gotcha
  documented in TM #58.
- **If the file exists**: `Write-Output` its `text` field. Claude Code injects this as
  `additionalContext` on **every user-prompt submission** (this is what makes injection
  force-applied rather than something the agent must remember to fetch). Note the precise
  cadence: `UserPromptSubmit` fires once per *user message*, not once per assistant/tool turn.
  A single user prompt that drives 30 tool calls gets the map injected once, at the top of
  that turn — so the guidance is freshest at prompt start and may sit far back in context
  during a long agentic loop. Each injection also persists in the transcript, so the block
  accumulates once per user message across a long session (compact by design — the ~15-20-line
  cap keeps this cheap, but it is a real cost; see Honest Ceiling).
- **If missing or unreadable**: emit a single line — `Run /sync-tool-map to enable
  tool-routing guidance` — or emit nothing, and in both cases **always `exit 0`**. A
  `UserPromptSubmit` hook that errors can block prompt submission entirely; failing open is
  mandatory, not a nice-to-have.
- **Windows-specific rules** (per TM #39/#56, already established elsewhere in this repo):
  - Use `powershell`, not `pwsh`.
  - Use `-File` invocation, not `-Command` — stdin only forwards correctly with `-File`.
  - Use forward slashes in paths.
  - **Do NOT copy the statusline's `$USERPROFILE` path convention for this script.** The
    statusline command (`.claude/settings.local.json`, `statusLine` block) points at
    `$USERPROFILE/.claude/statusline-command.ps1` because that script lives in the user's
    *home* `.claude` directory. This hook script is **tracked in the repo** (C3), so it lives
    in the *project's* `.claude/hooks/` — a different directory. The invocation path must
    resolve to the project, not `$USERPROFILE` (see C3 for the exact resolution). `$env:`
    prefix is still avoided in PowerShell string interpolation regardless.
  - No network call of any kind — this is a pure local file read, so it is fast and carries
    no timeout risk.

### C3 — Hook Registration (Opt-In — Cannot Ship Active by Construction)

The hook configuration lives in `.claude/settings.local.json`, which is **gitignored** — so
the template literally cannot ship this hook pre-activated for every consumer. Given that
constraint, ship:

1. The `.claude/hooks/inject-tool-map.ps1` script itself — **tracked** in git, so it lives in
   the *project's* `.claude/hooks/`, not the user's home `.claude/`. The `settings.local.json`
   command that invokes it must therefore resolve to the project directory. Use a
   **project-relative path** — `.claude/hooks/inject-tool-map.ps1` — because Claude Code
   executes hook commands with the project root as the working directory. (If an absolute form
   is preferred, Claude Code exposes the project root to hooks as `$CLAUDE_PROJECT_DIR` —
   confirm the exact variable name against the running Claude Code version at implementation
   time before relying on it; the relative-path form needs no such confirmation and is the
   safe default.) **Do not use `$USERPROFILE`** — that points at the home directory, where this
   repo-tracked script does not exist, and the hook would silently fall through to its
   "run /sync-tool-map" fallback while appearing installed.
2. A tracked baseline/fallback file `.claude/tool-map.example.json` — a curated example map
   users can copy to `.claude/tool-map.local.json` as a starting point before ever running
   `/sync-tool-map`.
3. A documented opt-in setup step (see [Setup Documentation](#setup-documentation) below)
   giving the exact `settings.local.json` `hooks.UserPromptSubmit` JSON block. Schema mirrors
   the existing `Stop` hook already present in `.claude/settings.local.json` (verified in this
   repo: a `"Stop"` array of `{ "hooks": [ { "type": "command", "command": "..." } ] }`
   objects — locate it by structure, not line number; the file is gitignored and its line
   numbers differ per machine).
4. A `.gitignore` entry for `.claude/tool-map.local.json` (the generated, per-user file must
   never be committed — it is machine-specific).

**Explicitly do NOT** put this hook in tracked `.claude/settings.json` — that would run
PowerShell on every single prompt for every template consumer, most of whom have no need for
it. Opt-in is the deliberate, honest default here, not an oversight to "fix" later.

---

## Stage Optional — Server Storage + Ollama Dynamic Slice (DOCUMENT ONLY — DO NOT BUILD)

Per the user decision "Ollama is just a benefit, not needed." **This stage is documentation
only.** Nothing in this section is in scope for implementation under this spec. It is recorded
here so a future spec can pick it up without re-deriving the design, gated on the measured
results of Stage Core (see [Measurement](#measurement--so-we-know-if-its-real-not-theater)).

If ever built, the design would be:

- A server table plus an **unauthenticated-localhost** `POST /tool-routing-map` endpoint —
  the agent has no way to obtain an auth token, so this must copy the shape of the existing
  unauthenticated `GET /builtin-tools` endpoint (`knowledge-mcp-server/server.py:6459`), **not**
  the token-gated `POST` pattern used elsewhere in the server. Purpose: optional team-shared /
  centralized storage of the map, keyed by tool-set hash.
- A `POST /which-tool` plain custom route (**never** registered as an `mcp.tool()` — adding a
  new callable tool would itself worsen the routing cliff this feature exists to solve) that
  uses Ollama to return only the prompt-relevant slice of the full map. Would reuse
  `_sync_ollama_generate` (`knowledge-mcp-server/server.py:4779`) via
  `await asyncio.to_thread(...)`, following the dependency-injection parse-and-validate shape
  of `folders._classify_by_ollama` (`knowledge-mcp-server/folders.py:117`) with a `None`-based
  fallback on failure.
- The injection hook would call this endpoint and degrade to the local static map on
  timeout/offline — i.e. Stage Optional is additive on top of Stage Core, never a replacement
  for it.
- **Honest cost, stated up front**: Ollama latency on every prompt submission. Only worth
  building if the local static map is unavoidably >20 entries **and** Ollama can reliably
  return a slice in <1.5s locally. Neither condition is known to hold today — this is exactly
  why it stays documented-only pending Stage Core measurement.

---

## Obligations Triggered By This Work

Per `.claude/rules/changelog_version_update.md` and `.claude/rules/skill_mirror_sync.md`,
already-established repo rules — both fire on Stage Core's file set:

- **Changelog + version bump** (new `SKILL.md`, new hook script, new docs): add a
  `TEMPLATE_CHANGELOG.md` entry and bump all 4 version files in the same commit —
  `.claude/AI_INIT.md`, `.claude/AI_UPDATE.md`, `docs/instructions/AI_INIT.md`,
  `docs/instructions/AI_UPDATE.md`.
- **Skill mirror sync**: the new `.claude/skills/sync-tool-map/SKILL.md` requires a Copilot
  mirror in the same commit — either `.github/prompts/sync-tool-map.prompt.md` or
  `.github/skills/sync-tool-map/SKILL.md` (follow the existing convention documented in
  `.github/skills/README.md` for whether a given skill is session-lifecycle vs.
  topic-triggered) — plus a new row in `.github/skills/README.md`'s mapping table.
  - **Honest note required in the mirror itself**: Copilot has no `UserPromptSubmit`
    injection-hook mechanism. The Copilot mirror can generate the map file (C1's enumeration
    logic is portable), but Copilot will not auto-inject it every turn the way Claude Code
    does. Copilot's benefit from this feature is Stage A's improved card text plus manual
    reference to the generated map file — not automatic per-turn injection. State this
    explicitly in the mirror file so it does not overclaim parity with the Claude Code
    behavior.
- **Leave `.claude/skills/initialize/SKILL.md` untouched.** Its `allowed-tools: Read Glob Grep`
  read-only contract is a deliberate existing constraint; widening it to accommodate
  `/sync-tool-map` would drag in extra mirror obligations for a skill that doesn't need them.
  Document `/sync-tool-map` as run manually / at the start of a session by the user, not folded
  into `/initialize`'s automatic flow.

---

## Honest Ceiling — What This Does NOT Do

This section is carried forward verbatim in substance from the approved design — it is a
required part of the spec, not optional framing:

- **Forces PRESENCE, not OBEDIENCE.** Injection is mechanically reliable (a per-turn event,
  deterministic file read, fail-open). The agent can still read the injected map and ignore
  it — the same compliance step all six text-only `task_assessment.md` revisions failed at.
  This raises the *probability* of correct tool selection. It is not a hard gate, and nothing
  describable in a routing map can be. The only true gate would be removing/consolidating
  tools, not describing them better.
- **Ships opt-in, not default.** The hook lives in gitignored `settings.local.json`; an
  untouched install of this template gets Stage A's improved text only, with no injection.
- **Copilot gets almost none of Stage Core** — no injection-hook mechanism exists for it.
  Stage A text only, as stated above.
- **Enumeration selection is itself a judgment call.** Capping ~90 available tools down to
  ~15-20 entries means the skill drops most tools from the map; that selection is a
  probabilistic agent decision made at enumeration time, not a deterministic filter.
- **Staleness.** If the toolset changes and `/sync-tool-map` is not re-run, the map goes
  stale. The tool-name-hash diff (C1, step 5) mitigates the *cost* of checking for staleness
  but does not eliminate the need to actually re-run the skill.
- **Repeated injection accumulates in context.** Because the block is injected on every
  user-prompt submission and persists in the transcript, a long session carries N copies of
  the map (one per user message). The ~15-20-line cap keeps each copy small, but this is a
  real context cost, not free — and it means the guidance sits at the top of each user turn,
  not necessarily adjacent to a given tool decision deep in an agentic loop.

---

## Measurement — So We Know If It's Real, Not Theater

The Knowledge MCP server already tracks per-tool hits (`doc_hits.tool_name`, per-tool
analytics, `query_log`) — no new instrumentation is required to measure this feature's actual
effect.

**Before merging Stage Core**, capture a baseline: `search_knowledge` (and topic-card tool)
invocation frequency in the Analytics tab, over a representative recent session or set of
sessions.

**After Stage Core has been in use for a comparable period**, compare invocation frequency
again across comparable sessions:
- A real behavior change shows up as **increased** specialized-tool usage frequency relative
  to the baseline.
- **A flat result is a weak signal, not proof of anything.** This is a directional proxy, not
  a controlled experiment: invocation frequency depends heavily on the mix of tasks in each
  session, which is not held constant here. A flat before/after could mean the injection is
  being ignored (presence without obedience, per the Honest Ceiling) **or** that the compared
  sessions simply weren't tool-shaped in the same proportion. Read an *increase* as
  encouraging and a *flat/decrease* as "not demonstrated," and control for task mix as much as
  the available sessions allow before concluding either way. If the signal is genuinely flat
  across comparable task loads, reconsider Stage Optional and/or tool consolidation as the next
  move rather than repeating Stage Core's approach.

This baseline capture is a **required step before merging Stage Core**, not an optional
follow-up — see the commit sequence below.

---

## Setup Documentation (Opt-In)

A new documented setup section is required (exact location: a new subsection under the
existing Knowledge MCP / tooling setup docs, or a standalone `docs/articles/tools/` article —
implementer's choice at write time, following existing doc placement conventions) containing:

1. A one-line description of what the hook does and that it is opt-in.
2. Instructions to run `/sync-tool-map` at least once to generate
   `.claude/tool-map.local.json` before enabling the hook (otherwise the hook's fallback
   message is what gets injected instead of real routing guidance).
3. The exact JSON block to add to `.claude/settings.local.json` under
   `hooks.UserPromptSubmit`, mirroring the existing `Stop` hook's schema (the `Stop` array of
   `{ "hooks": [ { "type": "command", "command": "..." } ] }` objects already present in
   `.claude/settings.local.json` — locate it by structure, not by line number, since that file
   is gitignored and its line numbers differ per machine):
   ```json
   "UserPromptSubmit": [
     {
       "hooks": [
         {
           "type": "command",
           "command": "powershell -NoProfile -File \".claude/hooks/inject-tool-map.ps1\""
         }
       ]
     }
   ]
   ```
   The command uses a **project-relative path** (not `$USERPROFILE`) because the script is
   repo-tracked in the project's `.claude/hooks/` and Claude Code runs hook commands from the
   project root — see C3. (Exact command string to be finalized at implementation time against
   the actual `-File`-invocation requirement noted in C2 — the form above is illustrative of
   the required shape, not a guaranteed-final string.)
4. A note that `.claude/tool-map.local.json` is gitignored and machine-specific — re-run
   `/sync-tool-map` on a new machine or after the available toolset changes.
5. A pointer to `.claude/tool-map.example.json` as a copyable starting point for users who
   want to enable the hook before ever running the skill.

---

## Verification / Test Strategy

### Stage Core

- Run `/sync-tool-map` → confirm `.claude/tool-map.local.json` is written with a compact
  `text` block, capped at ~20 entries, and a populated `tool_set_hash`.
- Re-run `/sync-tool-map` with an unchanged toolset → confirm the skill detects the hash match
  and skips re-distillation (no wasted `ToolSearch` fetches on a no-op run).
- With the `settings.local.json` hook block installed, submit a prompt → confirm the injected
  map text appears in context as `additionalContext`.
- **Fail-open test (most important test in this spec)**: delete or rename the map file, then
  submit a prompt → confirm the hook exits `0` and prompt submission is **not** blocked.
  Repeat the same check with a malformed/corrupt JSON file in place of the map — same expected
  result (exit 0, no block).
- Confirm the hook makes no network call and adds no perceptible latency to prompt
  submission (this is a pure local file read).

### Stage Optional (only if a future spec builds it)

- `curl -s -X POST http://localhost:9130/which-tool -d '{"question":"..."}'` returns a
  relevant slice of the map.
- Killing the Ollama process mid-session → the endpoint falls back gracefully and the hook
  degrades to serving the local static map, with no hard failure.

---

## Critical Files

### To create (Stage Core)

| File | Role |
|---|---|
| `.claude/skills/sync-tool-map/SKILL.md` | C1 — enumeration/distill skill |
| `.github/prompts/sync-tool-map.prompt.md` or `.github/skills/sync-tool-map/SKILL.md` | Copilot mirror (skill_mirror_sync obligation) |
| `.claude/hooks/inject-tool-map.ps1` | C2 — injection hook script (tracked) |
| `.claude/tool-map.example.json` | Curated baseline/fallback map (tracked) |
| Setup documentation (new section/article) | Opt-in `settings.local.json` instructions |

### To modify

| File | Change |
|---|---|
| `.gitignore` | Add `.claude/tool-map.local.json` |
| `.github/skills/README.md` | Add mapping-table row for `sync-tool-map` |
| `TEMPLATE_CHANGELOG.md` | New entry per `changelog_version_update.md` |
| `.claude/AI_INIT.md` | Version bump |
| `.claude/AI_UPDATE.md` | Version bump |
| `docs/instructions/AI_INIT.md` | Version bump |
| `docs/instructions/AI_UPDATE.md` | Version bump |

### Reference only — do not edit

| File | Why referenced |
|---|---|
| `.claude/skills/initialize/SKILL.md` | Its read-only tool contract is deliberately left untouched (see Obligations section) |
| `.claude/settings.local.json` (`Stop` hook block) | `Stop` hook — schema template for the new `UserPromptSubmit` block; locate by structure (gitignored, line numbers vary per machine) |
| `.claude/rules/task_assessment.md` | Frame this feature as the enforcement mechanism for this rule — the rule itself is not edited by this spec |
| TM #39, TM #56, TM #104 | Prior art for Windows PowerShell hook gotchas and the original diagnosis this feature answers |
| `knowledge-mcp-server/server.py:341-458` | Stage A's `DEFAULT_TOPIC_CARDS` — the source text Stage Core's enumeration step reads from (already shipped, PR #385) |
| `knowledge-mcp-server/server.py:6459` | `GET /builtin-tools` — unauthenticated-endpoint shape reference for Stage Optional (not built now) |
| `knowledge-mcp-server/server.py:4779` | `_sync_ollama_generate` — reference for Stage Optional (not built now) |
| `knowledge-mcp-server/folders.py:117` | `_classify_by_ollama` — parse/validate shape reference for Stage Optional (not built now) |

---

## Out of Scope (This Spec)

- **Stage Optional in its entirety** — server-side storage table, `POST /tool-routing-map`,
  `POST /which-tool`, and any Ollama-backed dynamic slicing. Documented above for a future
  spec; explicitly not being built now, gated on Stage Core's measured results.
- Any change to `.claude/skills/initialize/SKILL.md` or its tool permissions.
- Any new callable MCP tool (e.g. a `which_tool` tool) — ruled out by the original design
  decision that adding tools worsens the routing cliff this feature exists to fix.
- Re-opening or redoing any part of Stage A (PR #385) — it is shipped.
- Editing `.claude/rules/task_assessment.md` itself — this feature is framed as that rule's
  enforcement mechanism, not a rewrite of the rule's text.

---

## Recommended Commit Sequence

1. **PR 1 — Stage A**: already shipped as PR #385. Not part of this spec's work.
2. **PR 2 — Stage Core** (this spec): skill + hook script + example map + `.gitignore` entry
   + opt-in setup doc + Copilot mirror + `.github/skills/README.md` row + changelog/version
   bumps, all in one PR. **Capture the measurement baseline (Analytics tab tool-usage
   frequency) before merging this PR** — see Measurement section above.
3. **Stage Optional**: not built now. Recorded as a future enhancement in
   `knowledge-mcp-server/CHANGELOG.md` or an equivalent note, explicitly gated on Stage Core's
   measured results per the Measurement section.

---

## Implementation Checklist

- [ ] Create `.claude/skills/sync-tool-map/SKILL.md` (C1 — enumeration/distill logic, capped
      at ~15-20 entries, hash-based cache validation)
- [ ] Create `.claude/hooks/inject-tool-map.ps1` (C2 — fail-open, `-File` invocation, no
      network call)
- [ ] Create `.claude/tool-map.example.json` (curated baseline map)
- [ ] Add `.claude/tool-map.local.json` to `.gitignore`
- [ ] Write opt-in setup documentation (exact `settings.local.json` block + prerequisites)
- [ ] Create Copilot mirror for `sync-tool-map` (per `skill_mirror_sync.md`) with the explicit
      honest note that Copilot has no auto-injection mechanism
- [ ] Add `sync-tool-map` row to `.github/skills/README.md` mapping table
- [ ] Add `TEMPLATE_CHANGELOG.md` entry
- [ ] Bump all 4 version files (`.claude/AI_INIT.md`, `.claude/AI_UPDATE.md`,
      `docs/instructions/AI_INIT.md`, `docs/instructions/AI_UPDATE.md`)
- [ ] Capture measurement baseline (Analytics tab tool-usage frequency) **before** merging
- [ ] Run through the full Verification / Test Strategy section above, including the fail-open
      test with a deleted and a malformed map file
- [ ] Move this spec to `docs/specs/archive/` with `_IMPLEMENTED_YYYY-MM-DD` suffix after merge

