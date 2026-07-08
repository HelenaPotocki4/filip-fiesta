---
name: sync-tool-map
description: |
  Enumerate the tools available in the current session, curate them down to the ~15-20
  worth routing among, distill each to a one-line action-triggered trigger phrase, and
  write .claude/tool-map.local.json. Use when asked to sync, regenerate, or refresh the
  tool-routing map, or when the available toolset has changed since the last run.
---

# Sync Tool Map

Enumerate the tools available in this session, curate them down to the ~15-20 worth routing
among, distill each to a one-line action-triggered trigger phrase, and write
`.claude/tool-map.local.json`. This file is machine/user-specific (gitignored) — re-run this
skill whenever the available toolset changes or on a new machine.

**Read this before running the skill — Copilot honesty note:**

This skill generates the same map file the Claude Code version does — the enumeration logic
is portable. **Copilot CLI has no `UserPromptSubmit`-equivalent auto-injection mechanism.**
Claude Code force-injects the generated map into context on every user prompt via a hook
script; nothing in Copilot re-injects this file automatically, on any cadence. Running this
skill in Copilot gives you:

- The generated `.claude/tool-map.local.json` file itself, which you can open and read manually.
- Stage A's already-shipped improved topic-card text (the source text this skill's enumeration
  reads from), which is the actual routing improvement Copilot benefits from automatically.

It does **not** give you automatic per-turn routing guidance the way the Claude Code hook does.
Do not present this skill to a Copilot user as equivalent parity with the Claude Code behavior
— it is a manual-reference tool here, not an auto-injected one.

## Why this exists

Specialized MCP tools are often **deferred** in an agent's tool roster — their descriptions
are invisible until explicitly fetched, which rarely happens in practice. Tool descriptions
read at selection time are the routing signal — a deferred tool's description simply isn't
there at the moment it matters. This skill distills those descriptions into a compact block
capped at ~15-20 entries (routing quality degrades past ~20 tools and cliffs past ~40 per this
repo's internal tool-routing research).

## Step 1 — List tools from context

List every tool visible in the current session — both fully described tools and any tools
whose full capability details haven't been fetched yet. Do not fetch full details for every
tool yet — that happens only for the subset selected in Step 2.

## Step 2 — Select the tools worth routing among (cap ~15-20)

From the full list, select the tools that are actually worth a routing entry:

- Specialized tools (knowledge-base lookup tools, code-navigation tools, structured-reasoning
  tools, language-server tools if present, delegation/sub-agent tools, etc.) — these are
  exactly the ones that suffer from the deferred-and-invisible problem.
- A few key general-purpose tools where a routing distinction matters (e.g. "use plain text
  search only for exact known strings, not for knowledge-base topic lookups").

**Cap the selection at ~15-20 entries.** Do not enumerate the full available tool roster —
selection is a deliberate curation step, not an exhaustive dump. If more than ~20 tools seem
worth including, cut the least-frequently-relevant ones rather than raising the cap.

For any tool in your selected set whose full description you haven't already loaded, fetch it
now — you need the real description text to distill an accurate trigger phrase in Step 3, not
a guess based on the tool's name alone.

## Step 3 — Distill each to a one-line trigger phrase

Write one line per selected tool in action-triggered voice:

> "BEFORE doing X, use tool Y" — not "tool Y does X."

Examples of the target voice (illustrative — write your own based on the actual descriptions
you read):

- "BEFORE searching docs for a topic by keyword guesswork, use the knowledge-base lookup tool —
  it ranks and fuses results; plain text search only finds exact matches."
- "BEFORE editing source code directly, use the code-navigation tool's symbol lookup — text
  search cannot resolve indirect/event-bound references."
- "BEFORE forming a multi-step plan, use the structured-reasoning tool — visible reasoning lets
  the user redirect mid-plan."

Keep each line short — the whole distilled block should stay compact.

## Step 4 — Cheap cache validation (do this before re-distilling)

Tool names are free to enumerate. Before doing the description fetches and distillation work
in Steps 2-3, compute a hash of the current sorted tool-name set and compare it to the
`tool_set_hash` already stored in `.claude/tool-map.local.json` (if that file exists):

1. List all current tool names, then compute the hash with this **exact, pinned recipe** so it
   is reproducible across runs: **deduplicate, sort, and SHA-256 the names with each name
   terminated by a newline (including a trailing newline after the last name)** — e.g.
   `printf '%s\n' <names> | sort -u | sha256sum`. Pin this precisely: a different join
   convention (e.g. no trailing newline) yields a different digest for the identical tool set,
   so the cache check would never match across runs and the skill would needlessly re-distill
   every time (harmless, but defeats the cache). Keep the sorted name list itself — it is
   written to the file as `tool_names` (Step 5) so a read-only consumer can detect staleness by
   a plain set-diff without recomputing the hash.
2. Read the existing `.claude/tool-map.local.json` (if present) and compare its
   `tool_set_hash` field to the freshly computed hash.
3. **If they match**: the toolset hasn't changed since the last run. Skip Steps 2-3 entirely —
   report that the map is already current (include the `generated` date from the existing
   file) and stop here.
4. **If they differ (or no file exists yet)**: proceed through Steps 2-3, then continue to
   Step 5 to write the new file with the new hash.

## Step 5 — Write `.claude/tool-map.local.json`

Write (full overwrite — this file is regenerated fresh each run, never incrementally edited)
exactly this schema:

```json
{
  "tool_set_hash": "<hash of sorted tool-name set, from Step 4>",
  "generated": "<ISO date, e.g. 2026-07-05>",
  "tool_names": ["<the full sorted set of ALL available tool names — the exact set the hash was computed over, in cleartext>"],
  "text": "<pre-rendered compact block — the concatenated trigger-phrase lines from Step 3>",
  "tools": [
    { "name": "<tool name>", "trigger": "<one-line trigger phrase>" }
  ]
}
```

- `text` is the field a Claude Code user's injection hook reads and outputs verbatim — render
  it once here.
- `tool_names` is the **full** sorted tool-name set (not the curated subset in `tools[]`) — the
  same list the hash was computed over, stored in cleartext so a read-only consumer can detect
  staleness by a plain set-diff without recomputing the hash. Keep it exhaustive.
- `tools[]` is the structured form of the curated routing subset, kept for future auditing —
  keep it in sync with `text`.

## Step 6 — Confirm to the user

Report how many tools were selected, whether this was a fresh distillation or a cache-hit
skip, and restate the honesty note above: this file is generated but not auto-injected in
Copilot.

## What this skill does NOT do

- It does not register any auto-injection mechanism — none exists for Copilot.
- It does not call any network endpoint — fully local file generation.
- It does not add a new callable tool — the map is a static file, not a tool call. Adding a new
  tool would itself worsen the routing-cliff problem this feature exists to fix.
