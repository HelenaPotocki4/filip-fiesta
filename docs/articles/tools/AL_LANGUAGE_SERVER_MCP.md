# AL Language Server MCP — Complete Tool Reference

**Doc Type**: AL Language
**Tags**: AL Language, Business Central, MCP, Language Server, al-language-server, Compile, Build, Diagnostics, XLIFF, Agent Tools

**Date Captured**: 2026-06-14
**Applies To**: All AI agents (Claude Code, GitHub Copilot) working on AL/Business Central projects
**Requires**: AL Language extension ≥ 17.0, .NET 8 runtime, `al` binary on PATH (also exposed as `altool`)
**MS Docs**: [AL Agent Tools Overview](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/al-agent-tools/al-agent-tools-overview)

______________________________________________________________________

## What This MCP Does

The AL Language Server MCP exposes Business Central AL development operations — symbol search,
diagnostics, compilation, page inspection, build, publish, and test execution — to any
MCP-compatible AI agent, without requiring Visual Studio Code.

**Use it to:**

- Find tables, pages, codeunits, fields, and methods across a project and its dependencies
- Inspect a page's control tree (groups, fields, tooltips, data types) without opening VS Code
- Validate AL code and retrieve filtered diagnostics
- Download symbol packages, build `.app` packages, and publish to BC environments
- Run AL unit tests against a connected BC server
- Search and write XLIFF translation entries

**Do NOT use it for:**

- Navigating or editing source code in the template project — use Serena MCP for that
- Looking up coding patterns or best practices — use `search_knowledge` for that
- Reading files directly — use `Read` / `Grep` / `Glob` for that

______________________________________________________________________

## Three Surfaces — MCP vs VS Code vs AL LSP

| Surface                          | Launch                                                                     | Best for                                                |
| -------------------------------- | -------------------------------------------------------------------------- | ------------------------------------------------------- |
| **AL MCP Server**                | `al launchmcpserver` (MS docs: `altool launchmcpserver --transport stdio`) | Headless agents, CI/CD, Claude Code                     |
| **VS Code Language Model Tools** | VS Code + AL extension                                                     | Interactive Copilot in Agent mode (`#al_build`)         |
| **AL LSP Server**                | `altool launchlspserver` (or: `al launchlspserver`)                        | Continuous code intelligence (hover, go-to-def, rename) |

The MCP and VS Code tools share the same tool names. The AL LSP Server is a separate surface for
structural navigation — not discrete task execution.

______________________________________________________________________

## Setup & Registration

### Prerequisites

The AL Language Server MCP is provided by the **AL Language VS Code extension** (`ms-dynamics-smb.al`).
No separate install is needed — the extension adds the `al` binary to PATH automatically.

| Requirement           | Minimum | Notes                                     |
| --------------------- | ------- | ----------------------------------------- |
| AL Language extension | ≥ 17.0  | VS Code marketplace: `ms-dynamics-smb.al` |
| .NET 8 runtime        | 8.x     | Bundled with the AL extension on Windows  |
| `al` binary on PATH   | —       | Added automatically on extension install  |

### Register in `.mcp.json`

Add this entry to your project's `.mcp.json`:

```json
"al-language-server": {
  "command": "al",
  "args": ["launchmcpserver"],
  "disabled": false,
  "alwaysAllow": []
}
```

> **`al` vs `altool`**: Microsoft's official docs use `altool launchmcpserver --transport stdio`.
> The binary is registered as `al` on PATH by the VS Code extension installer — both names resolve
> to the same executable. Use `"command": "al"` in `.mcp.json`.

### Verify the server is active

After adding the entry, **restart Claude Code** — the MCP server list is read at startup. Then:

1. Run `ToolSearch("select:mcp__al-language-server__al_addproject")` in a new session
1. If a schema is returned → registered and running
1. If the tool is not found → confirm `al` is on PATH: run `al --version` in a terminal

### No background process required

Unlike the Knowledge MCP (which runs as a persistent HTTP server), the AL Language Server MCP
launches on demand as a stdio process — Claude Code starts and stops it automatically.
No `start.ps1` or background service is needed.

______________________________________________________________________

## Loading Schemas (Required Before First Call)

MCP schemas are not pre-loaded. Run ToolSearch before calling any AL MCP tool:

```text
ToolSearch("select:mcp__al-language-server__al_addproject,mcp__al-language-server__al_compile,mcp__al-language-server__al_symbolsearch,mcp__al-language-server__al_getdiagnostics,mcp__al-language-server__al_getpackagedependencies,mcp__al-language-server__al_inspectpage,mcp__al-language-server__al_symbolrelations,mcp__al-language-server__al_build,mcp__al-language-server__al_publish,mcp__al-language-server__al_downloadsymbols,mcp__al-language-server__al_run_tests,mcp__al-language-server__al_searchtranslations,mcp__al-language-server__al_writetranslation,mcp__al-language-server__al_auth_login,mcp__al-language-server__al_auth_logout")
```

______________________________________________________________________

## Session Initialization — `al_addproject` (Extended — Required First Step)

**This is not in the official Microsoft MCP docs but is mandatory in this server.**

Every session, before calling any other tool, load the AL project into the workspace:

```json
{
  "projectPath": "C:\\AL\\MyProject"
}
```

Without this, every tool fails:

> `"No projects are loaded in the workspace. Use the al_addproject tool to add a project, then retry."`

**Parameters:**

| Parameter     | Type   | Required | Description                                              |
| ------------- | ------ | -------- | -------------------------------------------------------- |
| `projectPath` | string | Yes      | Absolute path to AL project folder containing `app.json` |

**Return:** `{ succeeded: true, message: "Successfully added project: ..." }`

______________________________________________________________________

## Tool Inventory

### Official Tools (Microsoft — AL ext ≥ 17.0)

| Tool                        | MCP | VS Code | Purpose                                    |
| --------------------------- | :-: | :-----: | ------------------------------------------ |
| `al_build`                  |  ✓  |    ✓    | Full build → `.app` package                |
| `al_compile`                |  ✓  |    —    | Validate without `.app` (faster)           |
| `al_publish`                |  ✓  |    ✓    | Deploy to BC cloud or on-premises          |
| `al_downloadsymbols`        |  ✓  |    ✓    | Download `.app` symbol packages            |
| `al_symbolsearch`           |  ✓  |    ✓    | Search symbols across project + deps       |
| `al_getdiagnostics`         |  ✓  |    ✓    | Retrieve filtered diagnostics              |
| `al_getpackagedependencies` |  ✓  |    —    | List declared dependencies from `app.json` |
| `al_auth_login`             |  ✓  |    —    | Entra ID sign-in (cloud ops)               |
| `al_auth_logout`            |  ✓  |    —    | Clear cached tokens                        |

### Extended Tools (this server — not in official Microsoft docs)

| Tool                    | Purpose                                                  |
| ----------------------- | -------------------------------------------------------- |
| `al_addproject`         | Session initialization — load project into workspace     |
| `al_inspectpage`        | Full page control tree with fields, tooltips, data types |
| `al_run_tests`          | Run AL unit tests by codeunit ID                         |
| `al_searchtranslations` | Search XLIFF entries in dependency `.app` packages       |
| `al_symbolrelations`    | Get outgoing/incoming symbol relations                   |
| `al_writetranslation`   | Create or update XLIFF entry in Translations/            |

______________________________________________________________________

## The `parameters` Wrapper Pattern

Five tools require all parameters nested inside a `parameters` key — unlike every other tool,
which accepts parameters at the top level. This is a critical quirk to memorize:

```json
// CORRECT — al_symbolsearch, al_inspectpage, al_symbolrelations, al_searchtranslations, al_writetranslation
{ "parameters": { "query": "Post", "filters": { "kinds": ["Codeunit"] } } }

// WRONG — the call silently fails or returns empty results
{ "query": "Post", "filters": { "kinds": ["Codeunit"] } }
```

Tools that use the wrapper: `al_symbolsearch` · `al_inspectpage` · `al_symbolrelations` · `al_searchtranslations` · `al_writetranslation`

______________________________________________________________________

## Tool Reference

### al_getpackagedependencies

Reads `app.json` and returns all declared dependencies with GUID, publisher, and version.
Run this first to understand what symbols are available before searching.

```json
{ "projectPath": "C:\\AL\\MyProject" }
```

**Example return** (sample project):

- System, System Application, Business Foundation, Base Application, Application

______________________________________________________________________

### al_symbolsearch ⚠️ Uses `parameters` wrapper

Searches AL objects and members across project + dependencies. Uses the AL Language Server —
results are workspace-aware and reflect current compilation state.

**Key filters:**

| Filter          | Values                                                                 | Effect                          |
| --------------- | ---------------------------------------------------------------------- | ------------------------------- |
| `kinds`         | `"Table"`, `"Codeunit"`, `"Page"`, `"Report"`, `"Enum"`, `"Interface"` | Restrict by object type         |
| `memberKinds`   | `"Field"`, `"Method"`, `"Key"`, `"Action"`, `"Trigger"`                | Search object members           |
| `objectName`    | Any AL object name                                                     | Search within a specific object |
| `scope`         | `"project"` / `"dependencies"` / `"all"`                               | Narrow search scope             |
| `limit`         | Integer ≤ 200                                                          | Cap results                     |
| `access`        | `"Public"` / `"Internal"`                                              | Filter by visibility            |
| `obsoleteState` | `"No"` / `"Pending"` / `"Removed"`                                     | Exclude obsolete symbols        |
| `match`         | `"name"` (default) / `"doc"` / `"all"`                                 | Where query is applied          |

```json
// Find posting codeunits in the project
{ "parameters": { "query": "Post", "filters": { "kinds": ["Codeunit"], "scope": "project" } } }

// List ALL fields on Customer table (dependency)
{ "parameters": { "query": "*", "filters": { "objectName": "Customer", "memberKinds": ["Field"] } } }

// Find public methods inside a specific codeunit
{ "parameters": { "query": "*", "filters": { "objectName": "Sales-Post", "memberKinds": ["Method"], "access": ["Public"] } } }
```

**Return fields:** `id`, `name`, `kind`, `containerName`, `signature`, `docSummary` (XML doc comment), `path`

Note: `docSummary` surfaces inline AL XML doc comments — excellent for understanding a codeunit's
responsibility without reading source.

______________________________________________________________________

### al_inspectpage (Extended) ⚠️ Uses `parameters` wrapper — Page Control Tree

Returns the full control tree of any BC page: areas, groups, fields with data types and tooltips.
Dramatically faster than reading source — no file access needed.

```json
{ "parameters": { "pageName": "Sales Order", "content": "Controls" } }
// or
{ "parameters": { "pageName": "Customer Card", "content": "Actions" } }
```

**`content` values:**

- `"Controls"` (default) — layout tree: areas → groups → fields
- `"Actions"` — action tree: action areas, groups, actionrefs (use `actionref` syntax, not legacy `Promoted` property)

**Example return:** Returns `pageId`, `pageType`, `sourceTable`, and a nested tree of areas,
groups, and fields — each field includes `detail` (data type), `caption`, and `toolTip`.
The tree mirrors the page's control hierarchy as it appears in VS Code.

______________________________________________________________________

### al_symbolrelations (Extended) ⚠️ Uses `parameters` wrapper

Gets outgoing (SourceTable, Extends, Implements) and incoming (ExtendedBy, UsedAsSourceTable)
relations for a symbol.

```json
// By name (simpler)
{ "parameters": { "symbolName": "Customer", "symbolKind": "Table", "filters": { "direction": "outgoing" } } }

// By ID from a previous al_symbolsearch result
{ "parameters": { "symbolId": "<id from al_symbolsearch>", "filters": { "direction": "both", "limit": 50 } } }
```

**Relation types:** `SourceTable`, `TableRelation`, `Implements`, `Extends`, `ExtensionOf`,
`ExtendedBy`, `ImplementedBy`, `UsedAsSourceTable`

______________________________________________________________________

### al_compile — Validate Without `.app`

Fastest validation option. No `.app` is produced. Targets the workspace default project (loaded
via `al_addproject`). **Has no `projectPath` parameter** — for multi-project workspaces use
`al_build` with `projectPath` instead.

All parameters are inside an `options` object:

```json
// Quick syntax/semantic check only
{ "options": { "onlyErrors": true } }

// Full CodeCop + AppSourceCop check (pre-commit gate)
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

Note: `ALCops.Common.dll` must be first — other ALCops DLLs depend on it (load order matters).
`${CodeCop}` etc. are tokens `al.exe` resolves internally — do not hardcode absolute paths.
`ruleSetPath` does NOT exist in this tool — apply ruleset at server startup if needed.

**Return:** `{ Succeeded: bool, Diagnostics: [{ Severity, Code, Location, Description }] }`

______________________________________________________________________

### al_getdiagnostics — Filtered Diagnostic Retrieval

Retrieves compilation diagnostics from a project, folder, or file. Run after `al_compile`.

```json
// All errors for the project
{ "projectPath": "C:\\AL\\MyProject", "severities": ["error"] }

// AppSourceCop violations only
{ "projectPath": "C:\\AL\\MyProject", "areas": ["AppSourceCop"], "limit": 500 }

// Diagnostics for a specific file
{ "filePath": "C:\\AL\\MyProject\\src\\MyCodeunit.Codeunit.al", "severities": ["error", "warning"] }
```

**Parameters (MCP):**

| Parameter     | Type     | Description                                                      |
| ------------- | -------- | ---------------------------------------------------------------- |
| `projectPath` | string   | AL project folder                                                |
| `folderPath`  | string   | Folder (recursive)                                               |
| `filePath`    | string   | Single `.al` file                                                |
| `severities`  | string[] | `"error"`, `"warning"`, `"info"`, `"hint"`                       |
| `areas`       | string[] | `"AL"`, `"AppSourceCop"`, `"CodeCop"`, `"PerTenantExtensionCop"` |
| `limit`       | integer  | Max results (default 200, max 500)                               |

Note: `severity` (singular, string) is wrong — use `severities` (array). `filterByErrorCodes` does
not exist — use `areas`. See TM #57 for the corrected canonical invocation.

______________________________________________________________________

### al_build — Full Build with `.app` Output

Produces the deployable `.app` package. Supports multi-project workspace builds.

```json
// Build active project
{ "scope": "current" }

// Build entire workspace in dependency order
{ "scope": "all" }

// Build specific project with code analysis
{
  "projectPath": "C:\\AL\\MyProject",
  "scope": "current",
  "onlyErrors": true,
  "enableCodeAnalysis": true,
  "codeAnalyzers": ["${CodeCop}", "${AppSourceCop}"]
}
```

**Key parameters:** `scope` (`"current"` / `"all"`), `projectPath`, `outputPath`, `onlyErrors`,
`maxDiagnostics`, `enableCodeAnalysis`, `codeAnalyzers`

Prerequisites: Run `al_downloadsymbols` first if build fails with symbol-not-found errors.

______________________________________________________________________

### al_downloadsymbols — Download Symbol Packages

Downloads `.app` symbol packages to `.alpackages/`. Workspace is reloaded automatically after
a successful download.

```json
// CI/CD — no BC server required, downloads from Microsoft NuGet/AppSource
{ "globalSourcesOnly": true }

// Force re-download of all cached symbols
{ "force": true }

// Target cloud environment
{ "projectPath": "C:\\AL\\MyProject", "environmentName": "sandbox", "tenant": "contoso.onmicrosoft.com" }
```

`globalSourcesOnly: true` is the recommended mode for CI pipelines without a live BC instance.

______________________________________________________________________

### al_publish — Deploy to BC

Builds and publishes the extension. On-premises Windows auth requires no sign-in; cloud requires
`al_auth_login` first (or passes `useInteractiveLogin: true` which is the default).

```json
// Publish existing .app to cloud sandbox (skip rebuild)
{
  "appPath": "C:\\AL\\MyProject\\Publisher_AppName_1.0.0.0.app",
  "environmentName": "sandbox",
  "environmentType": "Sandbox",
  "tenant": "contoso.onmicrosoft.com",
  "skipBuild": true
}

// Build and publish to on-premises with Windows auth
{
  "projectPath": "C:\\AL\\MyProject",
  "serverUrl": "https://bc-server",
  "serverInstance": "BC",
  "authentication": "Windows",
  "schemaUpdateMode": "ForceSync"
}
```

______________________________________________________________________

### al_run_tests (Extended) — Run AL Unit Tests

Executes test codeunits against a connected BC server. Requires a live BC connection.

```json
// Run all tests in codeunit 50000
{ "codeunitId": 50000, "serverUrl": "https://bc-server", "serverInstance": "BC", "authentication": "Windows" }

// Run specific test methods only
{ "codeunitId": 50000, "testMethods": ["TestDiscountCalculation", "TestReturnPolicy"], "authentication": "Windows" }

// CI/CD with environment variables (BC_SERVER_URL, BC_SERVER_USERNAME, BC_SERVER_PASSWORD)
{ "codeunitId": 50000, "authentication": "UserPassword", "useInteractiveLogin": false }
```

______________________________________________________________________

### al_searchtranslations (Extended) ⚠️ Uses `parameters` wrapper

Searches translatable text (captions, tooltips, labels, error messages) in loaded dependency
`.app` packages. Use to find trans-unit IDs before calling `al_writetranslation`.

```json
// Find all "Amount" captions
{ "parameters": { "query": "Amount", "kinds": ["Property"] } }

// Search in a specific object
{ "parameters": { "query": "*", "objectName": "Customer Card", "limit": 100 } }

// Search with a specific locale to see translated text
{ "parameters": { "query": "Invoice", "locale": "da-DK" } }
```

______________________________________________________________________

### al_writetranslation (Extended) ⚠️ Uses `parameters` wrapper

Creates or updates a translation entry in the project's `Translations/` XLIFF file.
Run `al_searchtranslations` first to get the `transUnitId`.

```json
{
  "parameters": {
    "transUnitId": "Table 550614099 - Field 3945078488 - Property 2879900210",
    "targetLanguage": "hr-HR",
    "targetText": "Ukupni iznos",
    "namedId": "Table Customer - Field Amount - Property Caption"
  }
}
```

______________________________________________________________________

### al_auth_login / al_auth_logout — Cloud Authentication

MSAL-based browser authentication. Tokens are cached on disk and reused automatically.

```json
// Authenticate to sandbox (opens browser)
{ "tenant": "contoso.onmicrosoft.com", "environmentType": "Sandbox", "environmentName": "sandbox" }

// Force re-authentication
{ "tenant": "contoso.onmicrosoft.com", "noCache": true }
```

`al_auth_logout` takes no parameters — clears all cached tokens.

For on-premises with Windows auth: no sign-in required.
For CI/CD headless: set `BC_ACCESS_TOKEN` environment variable with a pre-acquired Bearer token.

______________________________________________________________________

## Key Quirks Summary

| Quirk                                         | Detail                                                                                                    |
| --------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `al_addproject` is mandatory                  | Every session; no other tool works without it                                                             |
| `parameters` wrapper (5 tools)                | `al_symbolsearch`, `al_inspectpage`, `al_symbolrelations`, `al_searchtranslations`, `al_writetranslation` |
| `al_compile` has no `projectPath`             | Uses the session-loaded project; use `al_build` + `projectPath` for multi-project                         |
| `al_compile` has no `ruleSetPath`             | Apply ruleset at server startup; can't pass per-call                                                      |
| Session caches are warm                       | Compile → diagnose → fix → recompile reuses cached symbols; no restart needed                             |
| `globalSourcesOnly: true` on downloadsymbols  | No BC server needed; downloads from Microsoft NuGet/AppSource                                             |
| `.app` only produced on zero errors           | Warnings do not block `.app`; errors do                                                                   |
| `al_getdiagnostics` uses `severities` (array) | Not `severity` (string singular)                                                                          |
| `al_getdiagnostics` uses `areas`              | Not `filterByErrorCodes`                                                                                  |

______________________________________________________________________

## Common Workflows

### Quick Syntax Check (fastest)

```text
1. al_addproject { projectPath }
2. al_compile    { options: { onlyErrors: true } }
3. al_getdiagnostics { projectPath, severities: ["error"] }
```

### Pre-Commit Full CodeCop Gate

```text
1. al_addproject
2. al_compile with full analyzer list (see al_compile section above)
3. al_getdiagnostics { projectPath, severities: ["error", "warning"] }
   → block commit if any errors returned
```

### Symbol Discovery Before Writing Code

```text
1. al_addproject
2. al_getpackagedependencies    → confirm what packages are available
3. al_symbolsearch { query: "*", objectName: "Sales Header", memberKinds: ["Field"] }
   → understand the table before adding extension fields
4. al_inspectpage { pageName: "Sales Order" }
   → understand the page layout before adding pageextension controls
```

### CI/CD Pipeline (no VS Code, no live BC server)

```text
1. al_downloadsymbols { globalSourcesOnly: true }
2. al_compile { options: { onlyErrors: true, enableCodeAnalysis: true, codeAnalyzers: ["${AppSourceCop}"] } }
3. al_getdiagnostics { areas: ["AppSourceCop"], severities: ["error"] }
   → fail pipeline if count > 0
```

### Full Build and Publish to Sandbox

```text
1. al_auth_login { tenant, environmentType: "Sandbox" }
2. al_downloadsymbols { environmentName: "sandbox", tenant }
3. al_build { scope: "current", projectPath }
4. al_publish { appPath, environmentName: "sandbox", tenant, skipBuild: true }
```

______________________________________________________________________

## The 3-MCP Stack — How the Tools Work Together

| Question                                 | Tool                                                  |
| ---------------------------------------- | ----------------------------------------------------- |
| "What is the best practice for X in AL?" | **Knowledge MCP** — `search_knowledge`                |
| "What symbols exist in this project?"    | **AL MCP** — `al_symbolsearch`                        |
| "What does this page look like?"         | **AL MCP** — `al_inspectpage`                         |
| "Are there compilation errors?"          | **AL MCP** — `al_compile` + `al_getdiagnostics`       |
| "Navigate and edit the AL source file"   | **Serena MCP** — `find_symbol`, `replace_symbol_body` |

Typical agent flow:

1. `search_knowledge("error collection pattern AL")` → find the right pattern
1. `al_symbolsearch` → locate where to add code
1. `al_inspectpage` → understand the target page's structure
1. Serena → read and edit the source file

______________________________________________________________________

## Related

- TM #57: Canonical `al_compile` invocation (updated — corrected parameter nesting)
- `docs/articles/tools/KNOWLEDGE_MCP_SERVER.md` — Knowledge MCP reference
- `docs/articles/tools/SERENA_MCP_COPILOT_CLI_SETUP.md` — Serena setup
- [AL MCP Server — Microsoft Docs](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/al-agent-tools/al-mcp-server)
