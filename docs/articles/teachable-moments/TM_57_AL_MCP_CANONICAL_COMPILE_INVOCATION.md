# TM #57: AL Language Server MCP — Canonical Compile Invocation

**Doc Type**: Teachable Moment
**Tags**: AL Language, Business Central, MCP, al-language-server, al_compile, al_getdiagnostics, parameters wrapper, wrong params, API shape
**Date Added**: 2026-06-14

______________________________________________________________________

## What Happened

An agent session used wrong parameter shapes for `al_compile` and `al_getdiagnostics`, referencing
a stale version of the AL Language Server MCP API:

- Called `al_compile` with `projectPath` and `ruleSetPath` as top-level params (neither exists on this tool)
- Called `al_getdiagnostics` with `severity: "Error"` (singular string) instead of `severities: ["error"]` (array, lowercase)
- Called `al_getdiagnostics` with `filterByErrorCodes` instead of `areas`
- Used the old tool prefix `mcp__al__*` instead of `mcp__al-language-server__*`

Result: silent failures, empty diagnostics, and compile calls that didn't apply code analyzers.

## Root Cause

The AL Language Server MCP API changed between versions. No single canonical reference existed in
the Knowledge MCP (`search_knowledge`), so agents working from memory or stale docs used the old
shape without any failure signal — the calls returned results but not the expected ones. Crucially,
`al_compile` silently ignored unknown top-level params, and `al_getdiagnostics` with wrong filter
names returned an empty result set rather than a parameter error, so agents had no indication that
diagnostics were incomplete.

## Fix

**Correct prefix**: `mcp__al-language-server__*` (not `mcp__al__*`)

**Canonical `al_compile` — all params go inside `options`, no `projectPath`, no `ruleSetPath`**:

```json
{
  "options": {
    "onlyErrors": false,
    "enableCodeAnalysis": true,
    "codeAnalyzers": [
      "ALCops.Common.dll",
      "${CodeCop}",
      "${AppSourceCop}",
      "${UICop}",
      "${PerTenantExtensionCop}",
      "ALCops.ApplicationCop.dll",
      "ALCops.DocumentationCop.dll",
      "ALCops.FormattingCop.dll",
      "ALCops.LinterCop.dll",
      "ALCops.PlatformCop.dll",
      "ALCops.TestAutomationCop.dll"
    ]
  }
}
```

`ALCops.Common.dll` must be first — other ALCops DLLs depend on it.

**Canonical `al_getdiagnostics` — parameter corrections**:

| Old (wrong)                        | Correct                                             |
| ---------------------------------- | --------------------------------------------------- |
| `"severity": "Error"`              | `"severities": ["error"]` (array, lowercase values) |
| `"filterByErrorCodes": ["AA0137"]` | `"areas": ["AppSourceCop"]`                         |

```json
{ "projectPath": "C:\\...\\YourProject", "severities": ["error"] }
```

**Five tools require a `parameters` wrapper** — passing params at top level silently returns nothing:

`al_symbolsearch` · `al_inspectpage` · `al_symbolrelations` · `al_searchtranslations` · `al_writetranslation`

```json
// CORRECT
{ "parameters": { "query": "Post", "filters": { "kinds": ["Codeunit"] } } }

// WRONG — silently returns nothing
{ "query": "Post", "filters": { "kinds": ["Codeunit"] } }
```

## Related

- Full tool reference (all 15 tools, session setup, workflows): `docs/articles/tools/AL_LANGUAGE_SERVER_MCP.md`
- `docs/articles/al/AL_ALCOPS_ANALYZER_COMPILATION.md` — ALCops.Common.dll ordering rule

## Source

2026-06-14 — AL Language Server MCP schema analysis session.
