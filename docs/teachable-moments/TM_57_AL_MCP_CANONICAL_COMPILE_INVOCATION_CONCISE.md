# TM #57 — AL Language Server MCP — Canonical Compile Invocation (Concise)

**Doc Type**: Teachable Moment
**Tags**: AL Language, Business Central, MCP, al-language-server, al_compile, al_getdiagnostics, parameters wrapper, wrong params, API shape
**Date Added**: 2026-06-14

## What Happened

An agent session called `al_compile` and `al_getdiagnostics` with a stale parameter shape:
top-level `projectPath`/`ruleSetPath` (neither exists), `severity: "Error"` instead of
`severities: ["error"]`, `filterByErrorCodes` instead of `areas`, and the old tool prefix
`mcp__al__*` instead of `mcp__al-language-server__*`. Result: silent failures and empty
diagnostics.

## Root Cause

The AL Language Server MCP API changed between versions with no canonical reference in the
Knowledge MCP. `al_compile` silently ignored unknown top-level params, and wrong filter names
on `al_getdiagnostics` returned an empty result set rather than an error — so agents had no
signal that diagnostics were incomplete.

## Fix

Use prefix `mcp__al-language-server__*`. All `al_compile` params go inside an `options` object
(no `projectPath`/`ruleSetPath` at top level). For `al_getdiagnostics`, use `severities`
(array, lowercase) and `areas` (not `filterByErrorCodes`). Five tools —
`al_symbolsearch`, `al_inspectpage`, `al_symbolrelations`, `al_searchtranslations`,
`al_writetranslation` — require params wrapped in a `parameters` object; passing them at the
top level silently returns nothing.

## Links

- 🔗 Full article: `docs/articles/teachable-moments/TM_57_AL_MCP_CANONICAL_COMPILE_INVOCATION.md`
