# AL/BC Serena Rule — Symbol Lookup via Serena MCP

## Applies When

The task involves AL or Business Central code: `.al` files, or any AL object type — including
codeunits, pages, tables, reports, queries, XMLports, enums, interfaces, and all extension
object types (TableExtension, PageExtension, ReportExtension, EnumExtension, etc.).

This rule fires in **all agent contexts without exception**: plan mode Phase 1, discussion mode
Phase 2, implementation mode.

## Rule

**For AL symbol work, use the Serena MCP — not Explore agents or Grep.**

Explore agents and Grep search text. AL event subscriptions and indirect procedure references are
not reliably findable by text search — they use string-key binding patterns that the Serena
language server resolves and that grep silently misses.

### Step 0 — Verify active Serena project (mandatory before any symbol work)

Serena is project-scoped. Before the first symbol operation, verify the active project matches
the current working directory. See `mcp_tools.md §Serena — Active Project` for the exact procedure.

If the active project does not match: activate the correct project first. Wrong active project →
Serena returns results from the wrong codebase with no error message.

### Steps 1–4 — AL investigation flow

Read Serena's tool descriptions to select the right tool for each step. Do not hardcode tool
names here — descriptions are the routing table.

1. **Locate the target symbol** — find the codeunit, method, page action, report, query,
   XMLport, enum member, or interface by name using Serena's symbol-location capability
2. **Find all direct callers** — use Serena's reference-tracing capability (LSP-accurate, not text-based)
3. **Find indirect references** — event subscribers bound by string key, procedure references
   in other compilation units that grep would miss
4. **Form the plan** — only after steps 0–3 are complete

### Serena offline

If Serena MCP is unavailable (server not running, tools not in the deferred list): surface this
to the user immediately. Do not silently fall back to Grep. Name what is blocked and wait for
the user to decide how to proceed.

## Override: SERENA_VS_EXPLORE_INVESTIGATION_PATTERN.md

`docs/patterns/SERENA_VS_EXPLORE_INVESTIGATION_PATTERN.md` contains three decision matrix rows
that recommend Explore agents for work that also applies to AL code:

- "3+ lookups across files" (Explore agents — parallel)
- "Call chain tracing" (Explore agents)
- "Root cause analysis" (2–3 explore agents)

**This rule overrides all three rows for AL/BC code.** The pattern document describes
general-purpose code investigation. AL is a named exception: Explore agents use grep and cannot
reliably find AL event subscriptions or indirect procedure references across compilation units.
The pattern document carries a pointer to this rule.

## Why Explore Agents Fail for AL

AL event subscribers are bound by string-key identifiers (event names as string literals in
attributes). Grep finds the string but cannot determine which procedure is called or whether
the binding is active across compilation units. The Serena language server resolves these at
the LSP level — the same semantic model the AL compiler uses.

## Source

Established June 2026. Root cause: plan mode Phase 1 defaulted to Explore agents on an AL task,
bypassing the Serena-first rule in `mcp_tools.md`. Three rounds of embedding the fix in
general-purpose files produced cascading sync failures — dedicated file chosen instead.

Copilot equivalent: `.github/instructions/al-bc-serena.instructions.md` — self-contained,
no cross-reference to `.claude/rules/`.
