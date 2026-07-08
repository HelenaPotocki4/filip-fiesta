---
description: Enumerate and curate available tools into a compact per-user routing map for the tool-map injection hook
allowed-tools: Read Write Bash
model: inherit
effort: medium
---

# Sync Tool Map

Enumerate the tools available in **this session**, curate them down to the ~15-20 worth
routing among, distill each to a one-line action-triggered trigger phrase, and write
`.claude/tool-map.local.json`. This file is machine/user-specific (gitignored) — re-run this
skill whenever the available toolset changes or on a new machine.

This is **Stage Core** of the tool-routing-map feature
(`docs/specs/archive/TOOL_ROUTING_MAP_CORE_SPEC_IMPLEMENTED_2026-07-05.md`). The companion hook
`.claude/hooks/inject-tool-map.ps1` reads the file this skill writes and force-injects its
`text` field into context on every `UserPromptSubmit` event — but only if a user has opted in
via `.claude/settings.local.json` (see the setup doc pointer at the bottom of this file). This
skill only ever writes the map file; it never registers the hook.

## Why this exists

Specialized MCP tools are **deferred** in the agent's roster — their descriptions are
invisible until `ToolSearch`-fetched, which rarely happens in practice (this repo's TM
#73/#81/#104). Tool descriptions read at selection time ARE the routing signal — a deferred
tool's description is simply not there at the moment it matters. This skill's job is to
distill those descriptions into a compact block small enough to force-inject on every turn
without itself becoming the next routing-cliff problem
(`.claude/agent-memory/researcher/project_mcp_tool_routing_research.md:14` — routing degrades
past ~20 tools, cliffs past ~40).

## Step 1 — List tools from context

List every tool visible in the current session — both loaded (full description already in
context) and deferred (name only, no schema fetch needed just to see the name exists). Do
**not** call `ToolSearch` yet — that is step 2, and only for the subset selected in that step.

## Step 2 — Select the tools worth routing among (cap ~15-20)

From the full list, select the tools that are actually worth a routing entry:

- Specialized/MCP tools (Knowledge MCP, Serena, `sequentialthinking`, AL Language Server /
  AL LSP if present, Agent, Workflow, `ToolSearch` itself, etc.) — these are exactly the ones
  that suffer from the deferred-and-invisible problem.
- A few key built-ins where a routing distinction matters (e.g. "Grep is for source code, not
  KB lookups").

**Cap the selection at ~15-20 entries.** Do not enumerate the full roster (this session alone
may expose ~90 tools) — selection is a deliberate curation step, not an exhaustive dump. If
more than ~20 tools seem worth including, cut the least-frequently-relevant ones rather than
raising the cap; the cap exists because routing quality degrades past it, not because of a
formatting limit.

For any deferred tool in your selected set (and only that set), fetch its full description now
via `ToolSearch` — you need the real description text to distill an accurate trigger phrase in
Step 3, not a guess based on the tool's name alone.

## Step 3 — Distill each to a one-line trigger phrase

Write one line per selected tool in **action-triggered** voice — the same style as the Stage A
topic-card rewrites (`knowledge-mcp-server/server.py:341-458`, `DEFAULT_TOPIC_CARDS`):

> "BEFORE doing X, use tool Y" — not "tool Y does X."

Examples of the target voice (illustrative, not literal — write your own based on the actual
descriptions you read):

- "BEFORE grepping docs/articles for a topic, call `search_knowledge` — it ranks and fuses
  keyword + semantic results; Grep only does exact text match."
- "BEFORE editing AL source directly, use Serena's `find_symbol`/`get_symbols_overview` — grep
  cannot resolve AL's string-key event-subscriber bindings."
- "BEFORE forming a multi-step plan, call `sequentialthinking` — reasoning in the open lets the
  user redirect mid-plan."

Keep each line short — the whole `text` block must stay compact (target: fits comfortably as
injected context on every turn, roughly one line per tool).

## Step 4 — Cheap cache validation (do this BEFORE re-distilling — reorder for efficiency)

Tool names are free to read (Step 1 costs nothing). Before doing the `ToolSearch` fetches and
distillation work in Steps 2-3, compute a hash of the current sorted tool-name set and compare
it to the `tool_set_hash` already stored in `.claude/tool-map.local.json` (if that file
exists):

1. List all current tool names (Step 1), then compute the hash with this **exact, pinned
   recipe** so it is reproducible across runs: **deduplicate, sort, and SHA-256 the names with
   each name terminated by a newline (including a trailing newline after the last name)** —
   i.e. `printf '%s\n' <names> | sort -u | sha256sum`, or equivalently pipe the sorted name
   file through `sha256sum`. Pin this recipe precisely: a different join convention (e.g. *no*
   trailing newline) produces a different digest for the identical tool set, so the Step-2/3
   cache check would never match across runs and the skill would needlessly re-distill every
   time (harmless — never a wrong map — but it defeats the whole point of the cache).
   **Keep the sorted name list itself** — it is written to the file as `tool_names`
   (Step 5) so read-only consumers that lack `Bash` (notably the `/initialize` skill, which is
   `Read Glob Grep` only and cannot recompute the hash) can detect staleness by a plain
   set-diff instead.
2. Read the existing `.claude/tool-map.local.json` (if present) and compare its
   `tool_set_hash` field to the freshly computed hash.
3. **If they match**: the toolset hasn't changed since the last run. Skip Steps 2-3 entirely —
   report to the user that the map is already current (include the `generated` date from the
   existing file) and stop here.
4. **If they differ (or no file exists yet)**: proceed through Steps 2-3, then continue to
   Step 5 to write the new file with the new hash.

(This step is numbered 4 for spec-section-ordering reasons — C1 step 5 in the spec — but
execute the hash check first in practice, before spending effort on Steps 2-3, since the whole
point is to skip that work on a no-op run.)

## Step 5 — Write `.claude/tool-map.local.json`

Write (via `Write`, full overwrite — this file is regenerated fresh each run, never
incrementally edited) exactly this schema:

```json
{
  "tool_set_hash": "<hash of sorted tool-name set, from Step 4>",
  "generated": "<ISO date, e.g. 2026-07-05>",
  "tool_names": ["<the full sorted set of ALL available tool names — the exact set the hash was computed over, in cleartext>"],
  "text": "<pre-rendered compact block for injection — the concatenated trigger-phrase lines from Step 3, formatted as you want them to appear in injected context>",
  "tools": [
    { "name": "<tool name>", "trigger": "<one-line trigger phrase>" }
  ]
}
```

- `text` is what the injection hook actually outputs — render it once here so the hook does
  zero formatting work at injection time (pure file read + field extraction).
- `tool_names` is the **full** sorted tool-name set (not the curated ~15-20 subset in `tools[]`)
  — the same list the hash in Step 4 was computed over, stored in cleartext. It exists so the
  `/initialize` skill (read-only, no `Bash`) can detect staleness with a plain set-diff against
  the session's current tools without recomputing the hash. Keep it exhaustive; it is not
  injected into context (only `text` is), so its length carries no per-turn cost.
- `tools[]` is the structured form of the curated routing subset, kept for future
  tooling/auditing — it is not read by the hook directly, but keep it in sync with `text`.

## Step 6 — Confirm to the user

Report: how many tools were selected, whether this was a fresh distillation or a cache-hit
skip, and remind the user this map is only force-injected if they've opted in per
`docs/articles/tools/TOOL_ROUTING_MAP.md` (the hook is not registered by this skill).

## What this skill does NOT do

- It does not register the `UserPromptSubmit` hook in `.claude/settings.local.json` — that is
  a separate, explicit opt-in step the user performs themselves (see the setup doc).
- It does not call any network endpoint — this is Stage Core, fully local. (Stage Optional's
  server-side/Ollama dynamic slicing is documented-only and out of scope for this skill.)
- It does not add a new callable MCP tool — the map is a static file, not a `which_tool`
  tool call. Adding a new tool would itself worsen the routing cliff this feature exists to fix.
