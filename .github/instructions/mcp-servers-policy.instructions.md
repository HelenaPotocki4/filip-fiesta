---
applyTo: "**"
---

# MCP Servers Policy (Copilot-Specific)

## Rule

When MCP tools or language server tools are configured and available, prefer them over
inline search (file reads, grep, glob). Inline tools are the last resort, not the default.

## Tool priority order

1. **Knowledge MCP** (when available) — for KB lookups, pattern search, established workarounds, teachable moments, HOW_TO guides; endpoint is machine-specific, see `docs/instructions/AI_INIT.md §Knowledge MCP Server Endpoints`
2. **Language server tools** (Serena, AL LSP, or equivalent) — for code navigation, go-to-definition,
   find-references, rename; prefer over Grep for symbol lookups in known codebases; for Serena,
   verify the active project matches the working directory before using (call `get_current_config`,
   check "Active project:" line; call `activate_project` if it does not match)
3. **Sequential thinking** — for multi-step plans and design decisions before acting
4. **Inline tools** (Read, Grep, Glob) — only when no MCP or language server covers the need

## Why

Inline tools operate on text. Language servers operate on semantics. For code navigation,
semantic tools find correct results that text search misses (overloads, inheritance, imports).

For knowledge lookup, the KB MCP returns structured, project-specific answers. Training data
is generic and may not reflect project conventions.

## KB Offline Fallback

If the Knowledge MCP server is unavailable, navigate the KB directly:

1. `docs/CONTENT_MAP.md` → find the relevant article link
2. `docs/articles/INDEX.md` — full flat catalog
3. Grep/Glob for specific filenames in `docs/articles/`

## Note on Claude Code

This is the Copilot-adapted version of the Claude Code MCP-first rule. The Claude Code
equivalent carries the same intent with additional Claude Code-specific fallback procedures.

## Source

TM #80 — June 2026. Guardrail #20.
