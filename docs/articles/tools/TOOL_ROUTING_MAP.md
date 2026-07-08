# Tool-Routing Map — Local Per-User Enumeration + Per-Turn Injection (Stage Core)

**Doc Type**: Guide
**Tags**: Tool Routing, MCP, Claude Code, UserPromptSubmit, Hooks, Fail-Open, sync-tool-map, Behavioral Enforcement, Opt-In
**Date Added**: 2026-07-05

______________________________________________________________________

## What this is

A fully local, per-user, opt-in mechanism that force-injects a compact "what tool for what"
routing map into Claude Code's context on every user-prompt submission. It exists because
specialized MCP tools are **deferred** in the agent's tool roster — their descriptions are
invisible until fetched via `ToolSearch`, which usually never happens — so the agent defaults
to zero-friction built-ins (`Grep`/`Read`) instead of a better-suited specialized tool. Six
text-only revisions of `.claude/rules/task_assessment.md` (TM #73/#81/#87/#97/#103/#104) failed
to fix this; this feature is the mechanical intervention TM #104 named as still missing.

**This is opt-in, not automatic.** An untouched checkout of this template ships none of this
active — the hook only runs if you register it yourself in your personal, gitignored
`.claude/settings.local.json` (Step 3 below).

Full design rationale: `docs/specs/archive/TOOL_ROUTING_MAP_CORE_SPEC_IMPLEMENTED_2026-07-05.md`.

______________________________________________________________________

## Honest ceiling — read this before enabling

- **Forces presence, not obedience.** The map is reliably injected every turn; nothing forces
  the agent to act on it. This raises the probability of correct tool selection — it is not a
  hard gate.
- **Per-user-message cadence, not per-tool-call.** `UserPromptSubmit` fires once per user
  message, not once per assistant/tool turn. A prompt that drives 30 tool calls gets the map
  injected once, at the top of that turn.
- **Accumulates in the transcript.** Because it's injected on every user message and persists
  in context, a long session carries one copy per user message. The ~15-20-entry cap keeps
  each copy small, but this is a real (if modest) context cost.
- **Staleness.** If your available toolset changes and you don't re-run `/sync-tool-map`, the
  map goes stale. The hash-based cache check (see the skill) only makes checking for staleness
  cheap — it does not eliminate the need to re-run the skill after a real toolset change.
  `/initialize` surfaces staleness for you at session start (see "`/initialize` tells you when
  it's stale" under Step 4), but re-running the skill is still a manual step.

______________________________________________________________________

## Step 1 — Generate your local map

Run `/sync-tool-map` at least once. This enumerates the tools available in your current
session, curates them down to ~15-20 worth routing among, and writes
`.claude/tool-map.local.json` (gitignored — see Step 4).

Skip this step only if you're happy starting from the tracked baseline example
(`.claude/tool-map.example.json` — see Step 5) copied as-is.

**If you skip this step and enable the hook anyway**, the hook's fallback message —
`Run /sync-tool-map to enable tool-routing guidance` — is what gets injected instead of real
routing guidance, on every prompt, until you run the skill.

______________________________________________________________________

## Step 2 — What the hook does

`.claude/hooks/inject-tool-map.ps1` (tracked in the repo) is registered as a `UserPromptSubmit`
hook. On every user prompt:

1. Reads the hook payload from stdin, extracts `.cwd`.
1. Looks for `<cwd>/.claude/tool-map.local.json`.
1. If found and valid: outputs its `text` field — Claude Code injects this as
   `additionalContext` for that turn.
1. If missing or malformed: outputs the one-line fallback message instead.
1. **Always exits 0** — a `UserPromptSubmit` hook that errors can block prompt submission
   entirely, so failing open is mandatory. No network call is made; this is a pure local file
   read.

______________________________________________________________________

## Step 3 — Register the hook (opt-in — you do this yourself)

Add this block to your personal `.claude/settings.local.json` under `hooks` (alongside any
existing `Stop`/other hook blocks — do not replace them, add this as a sibling key):

```json
"hooks": {
  "UserPromptSubmit": [
    {
      "hooks": [
        {
          "type": "command",
          "command": "powershell -NoProfile -File \"${CLAUDE_PROJECT_DIR}/.claude/hooks/inject-tool-map.ps1\""
        }
      ]
    }
  ]
}
```

The command uses a **project-relative path** (`.claude/hooks/inject-tool-map.ps1`), not
`$USERPROFILE` — Claude Code executes hook commands with the project root as the working
directory, and this script is tracked in the project's own `.claude/hooks/`, not your home
directory. (This differs from the statusline script, which does live under
`$USERPROFILE/.claude/` — don't copy that convention here.)

`.claude/settings.local.json` is gitignored and machine-specific — this registration step is
never shipped active by the template; you opt in per machine.

______________________________________________________________________

## Step 4 — `.claude/tool-map.local.json` is gitignored and machine-specific

The generated map is added to `.gitignore` (`.claude/tool-map.local.json`) because available
tools differ per user/machine. Re-run `/sync-tool-map`:

- On a new machine, before first enabling the hook there.
- After the available toolset changes (new MCP server registered/removed, etc.) — the skill's
  hash check makes detecting staleness cheap, but you still have to re-run it.

### `/initialize` tells you when it's stale

You don't have to remember to check. The `/initialize` session-startup skill performs a
**read-only** staleness check: if `.claude/tool-map.local.json` exists, it diffs the map's
stored `tool_names` (the full tool-name set captured at generation time) against the tools
available in the current session and reports `Tool-map: current` or `⚠ Tool-map STALE — run /sync-tool-map` in its baseline summary. If no map file exists, it stays silent (it won't nag
you about an opt-in feature you haven't enabled).

This is why the map file stores `tool_names` in cleartext in addition to `tool_set_hash`:
`/initialize` is a read-only skill (`Read Glob Grep`, no `Bash`), so it cannot recompute the
hash — the cleartext name set lets it detect staleness by a plain set-diff instead.
`/initialize` never writes the file, never runs `/sync-tool-map`, and never registers the hook;
regenerating the map is always your explicit call.

______________________________________________________________________

## Step 5 — Starting point without running the skill

`.claude/tool-map.example.json` (tracked) is a curated, realistic baseline map — not a
placeholder stub — covering Knowledge MCP, Serena, sequential-thinking, AL Language
Server/LSP, `Agent`/`Workflow`, and a couple of built-ins. Copy it to
`.claude/tool-map.local.json` as a starting point if you want to enable the hook before ever
running `/sync-tool-map`:

```bash
cp .claude/tool-map.example.json .claude/tool-map.local.json
```

Prefer running `/sync-tool-map` for your own actual toolset once you can — the example file is
a realistic illustration, not tailored to your session's real tool roster.

______________________________________________________________________

## Copilot parity — what you get and don't get

Copilot CLI has no `UserPromptSubmit`-equivalent auto-injection mechanism. Its mirror
(`.github/skills/sync-tool-map/SKILL.md`) can generate the same map file — the enumeration
logic is portable — but nothing in Copilot re-injects it automatically every turn the way
Claude Code's hook does. Copilot's benefit here is Stage A's already-shipped improved topic-card
text plus manual reference to the generated map file, not automatic per-turn injection.

______________________________________________________________________

## Stage Optional (not built)

A future, documentation-only stage covers server-side storage of the map plus an
Ollama-backed dynamic per-question slice, gated on measuring whether Stage Core's static map
actually moves specialized-tool usage. See the spec's "Stage Optional" section — nothing there
is implemented.

______________________________________________________________________

**Related**: `docs/specs/archive/TOOL_ROUTING_MAP_CORE_SPEC_IMPLEMENTED_2026-07-05.md` ·
`.claude/skills/sync-tool-map/SKILL.md` · `.claude/hooks/inject-tool-map.ps1` ·
`.claude/tool-map.example.json` · `.claude/rules/task_assessment.md`
