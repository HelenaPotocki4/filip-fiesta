# Teachable Moment #24: Serena Loads Wrong Project + AL Symbols Use Display Names

**Date**: February 25, 2026\
**Context**: Serena MCP + AL Language Server symbol resolution\
**Impact**: 🔴 **BLOCKER** — symbols never found, LSP crashes, hours of debugging

______________________________________________________________________

## 🚨 PROBLEM 1: `--project-from-cwd` Loads Wrong Project

**Symptom**: `serena-find_symbol` returns empty `[]` or times out. AL LSP crashes with `LanguageServerTerminatedException`.

**Root Cause**: `uv --directory C:\serena` changes the working directory to `C:\serena`. When combined with `--project-from-cwd`, Serena detects `C:\serena` (its own source code) as the project — NOT your target project.

```cmd
# ❌ WRONG — loads Serena's own source code as the project
uv run --directory C:\serena serena start-mcp-server --transport streamable-http --port 9121 --context agent --project-from-cwd

# ✅ CORRECT — always specify project path explicitly
uv run --directory C:\serena serena start-mcp-server --transport streamable-http --port 9121 --context agent --project "C:\path\to\your\project"
```

**How to verify which project Serena loaded**:

```powershell
# Check Serena's process command line
$pid = (Get-Process -Name "serena").Id
Get-CimInstance Win32_Process -Filter "ProcessId = $pid" | Select-Object -ExpandProperty CommandLine
# Should show: --project "C:\your\project" (NOT --project-from-cwd)
```

______________________________________________________________________

## 🚨 PROBLEM 2: AL Symbols Use Display Names (With Spaces)

**Symptom**: `serena-find_symbol("StandardPostingRetBET")` returns empty `[]` even when the file exists and LSP is healthy.

**Root Cause**: The AL Language Server returns **display names** (with spaces from the AL object name), not the file identifier.

```
File name:    StandardPostingRetBET.Codeunit.al
Code name:    codeunit 90150 "Standard Posting-RetBET"
Symbol name:  Standard Posting-RetBET     ← This is what Serena uses
```

```al
# ❌ WRONG — uses file/code identifier
serena-find_symbol("StandardPostingRetBET")  → []

# ✅ CORRECT — uses AL display name (with spaces and hyphen)
serena-find_symbol("Standard Posting-RetBET")  → [found]
```

**How to discover the correct symbol name**:

```
# Step 1: Use get_symbols_overview to see what names the LSP returns
serena-get_symbols_overview(relative_path="path/to/File.al")
# Returns: {"Class": ["Standard Posting-RetBET"]}

# Step 2: Use that exact name in find_symbol
serena-find_symbol("Standard Posting-RetBET", relative_path="path/to/File.al")
```

**Pattern for all AL objects**:

| AL Declaration                             | Symbol Name               |
| ------------------------------------------ | ------------------------- |
| `codeunit 90150 "Standard Posting-RetBET"` | `Standard Posting-RetBET` |
| `table 90008 "Retail Header-RetBET"`       | `Retail Header-RetBET`    |
| `enum 90010 "Retail Doc. Type-RetBET"`     | `Retail Doc. Type-RetBET` |

**Rule**: Always use the **quoted name** from the AL object declaration, not the filename.

______________________________________________________________________

## ✅ DO's

1. ✅ **Always use `--project "<path>"`** — never `--project-from-cwd` with `uv --directory`
1. ✅ **Use `get_symbols_overview` first** — discover AL display names before `find_symbol`
1. ✅ **Include `relative_path`** — dramatically speeds up symbol searches
1. ✅ **Verify project loaded** — check Serena's command line after start
1. ✅ **Monitor AL LSP indexing** — wait for CPU to go idle before querying symbols

## ❌ DON'Ts

1. ❌ **DON'T use `--project-from-cwd`** with `uv --directory` — CWD is Serena's dir, not yours
1. ❌ **DON'T use file names for symbol search** — AL LSP uses display names with spaces
1. ❌ **DON'T query symbols immediately after start** — AL LSP needs ~30-60s to index

______________________________________________________________________

## 📋 QUICK DIAGNOSIS

```
Symbol search returns [] ?
  ├─ Check: Is correct project loaded? (verify command line)
  │    └─ NO → Restart with --project "<path>"
  ├─ Check: Is AL LSP running and idle? (CPU = 0)
  │    └─ NO → Wait for indexing to complete
  └─ Check: Are you using display name with spaces?
       └─ NO → Use get_symbols_overview to find correct name
```

______________________________________________________________________

## 🔗 RELATED

- **Serena setup**: `docs/SERENA_SETUP.md`
- **Complete guide**: `docs/SERENA_COPILOT_CLI_COMPLETE_GUIDE.md`
- **TM #23**: Copilot CLI stdio leading newline bug
- **Agnostic**: `.github/Agnostic Instructions/SERENA_MCP_COPILOT_CLI_SETUP.md`
