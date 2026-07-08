# FEATURE_CENTRALIZED_AI_STACK_SPEC

**Status**: Implemented  
**Priority**: 🟡 Medium  
**Estimated**: ~4h  
**Branch**: `feature/centralized-ai-stack`  
**Created**: 2026-06-05  

---

## Overview

Provision Ollama as a persistent Windows Service alongside the existing Knowledge MCP service, with centralized model storage, explicit service-dependency ordering, and structured `NO_MATCH_FOUND` stop-signals in the MCP search tools to prevent retry loops.

### What this spec adds (genuinely new)

| Item | Current state | After this spec |
|------|---------------|-----------------|
| Ollama lifecycle | User runs tray app manually | Windows Service (`OllamaService`) via NSSM — starts with machine |
| Model storage | `%USERPROFILE%\.ollama\models` (per-user) | `C:\OllamaCentralModels` — shared, survives user account changes |
| Service ordering | KnowledgeMCP starts immediately | KnowledgeMCP depends on `OllamaService` starting first |
| Search no-result message | "Try more specific topic words" (encourages retry loop) | `NO_MATCH_FOUND` stop-signal (instructs LLM to stop searching) |
| Provisioning | Manual NSSM commands | One-shot admin script `deploy_ollama_service.ps1` |

### What is NOT changing

- `server.py` quality pipeline, smart reformat, query expansion, suggestions — fully implemented
- `format_checker.py` — fully implemented  
- No toy `mcp_server.py` is created (server.py is 5,800+ lines; spec's placeholder is discarded)

---

## Background Research

| Finding | Source | Impact on implementation |
|---------|--------|--------------------------|
| `AppEnvironmentExtra` appends to inherited env; `AppEnvironment` replaces it | GitHub NSSM #8559 | Must use `AppEnvironmentExtra` for `OLLAMA_MODELS` — otherwise PATH/SYSTEMROOT are dropped and Ollama returns empty model list |
| Kill tray app (`ollama app.exe`) FIRST, then `ollama.exe` | GitHub Ollama #14761 | Tray app respawns the server process; wrong kill order → service re-registration fails |
| `DependOnService` = start ordering only, NOT readiness guarantee | Windows SCM docs | Cannot rely on it alone; server.py already handles unavailable Ollama gracefully at startup |
| `AppDelay` is NOT a valid NSSM parameter | NSSM parameter list | Removed from plan; `DependOnService` handles ordering |
| SYSTEM account GPU on Windows 11 WDDM 2.x — works for Nvidia consumer cards | NVIDIA/community | Use SYSTEM as default; note dedicated user option for shared machines |
| `_load_ollama_config()` reads SQLite meta only — no Ollama API at startup | `server.py:341–357` | Server degrades gracefully if Ollama is briefly unavailable |
| `_OLLAMA_MODEL = ""` short-circuits all Ollama feature paths | `server.py:99` | Empty string = safe no-op; no crash on cold start |

---

## Deliverables

### D1 — NEW: `knowledge-mcp-server/deploy_ollama_service.ps1`

Admin-elevated PowerShell script (PS 5.1 compatible). Auto-elevates using the same pattern as `knowledge-mcp-server/stop.ps1:5-8`.

**Structure (in execution order):**

**Auto-elevation block:**
```powershell
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Start-Process powershell -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`""
    exit
}
```

**Config block (user-editable at top of file):**
```powershell
$ModelDir     = "C:\OllamaCentralModels"
$OllamaLogDir = "$ModelDir\logs"
$ServiceName  = "OllamaService"
$OllamaExe    = "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe"
```

**Step 1 — Create directories and set ACLs (BEFORE migration attempt):**
```powershell
New-Item -ItemType Directory -Path $ModelDir -Force | Out-Null
New-Item -ItemType Directory -Path $OllamaLogDir -Force | Out-Null
icacls $ModelDir /grant "NT AUTHORITY\SYSTEM:(OI)(CI)M" /T | Out-Null
icacls $ModelDir /grant "Authenticated Users:(OI)(CI)M" /T | Out-Null
```

**Step 2 — Detect and offer to migrate existing models:**
```powershell
$DefaultModelDir = "$env:USERPROFILE\.ollama\models"
# $ModelDir IS the OLLAMA_MODELS root — Ollama expects manifests/ and blobs/ directly inside it.
# Move contents (not into a nested \models\ subdirectory).
if ((Test-Path $DefaultModelDir) -and (Get-ChildItem $DefaultModelDir -Recurse -File -ErrorAction SilentlyContinue | Select-Object -First 1)) {
    Write-Warning "Existing models found in $DefaultModelDir."
    $migrate = Read-Host "Move existing models to $ModelDir now? [y/N]"
    if ($migrate -eq 'y' -or $migrate -eq 'Y') {
        try {
            Move-Item "$DefaultModelDir\*" "$ModelDir\" -Force -ErrorAction Stop
            Write-Host "Models moved." -ForegroundColor Green
        } catch {
            Write-Warning "Migration partially failed: $_"
        }
    } else {
        Write-Warning "Skipped. Run 'ollama pull <model>' after service starts to re-download."
    }
}
```

**Step 3 — Kill existing Ollama (tray FIRST, then server):**
```powershell
Get-Process | Where-Object { $_.Name -like "ollama*app*" } | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Get-Process -Name "ollama" -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 1
Remove-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run" -Name "Ollama" -ErrorAction SilentlyContinue
```

**Step 4 — Find ollama.exe (PS 5.1 compatible, no null-conditional):**
```powershell
if (-not (Test-Path $OllamaExe)) {
    $gcOllama = Get-Command ollama -ErrorAction SilentlyContinue
    if ($gcOllama) { $OllamaExe = $gcOllama.Source }
    else { Write-Error "ollama.exe not found. Install from https://ollama.com/download"; exit 1 }
}
```

**Step 5 — Find NSSM (explicit error if absent):**
```powershell
$gcNssm = Get-Command nssm -ErrorAction SilentlyContinue
if (-not $gcNssm) { Write-Error "NSSM not found. Install with: winget install nssm"; exit 1 }
$nssm = $gcNssm.Source
```

**Step 6 — Remove existing service if present, register fresh:**
```powershell
if (Get-Service $ServiceName -ErrorAction SilentlyContinue) {
    & $nssm stop $ServiceName
    & $nssm remove $ServiceName confirm
}
& $nssm install $ServiceName $OllamaExe serve
& $nssm set $ServiceName AppEnvironmentExtra "OLLAMA_MODELS=$ModelDir"   # NOT AppEnvironment
& $nssm set $ServiceName AppDirectory (Split-Path $OllamaExe)
& $nssm set $ServiceName AppStdout "$OllamaLogDir\ollama.log"
& $nssm set $ServiceName AppStderr "$OllamaLogDir\ollama-err.log"
& $nssm set $ServiceName AppRotateFiles 1
& $nssm set $ServiceName AppRotateBytes 10485760
& $nssm set $ServiceName AppThrottle 5000
& $nssm set $ServiceName Start SERVICE_AUTO_START
& $nssm start $ServiceName
```

**Step 7 — Poll readiness for 30s:**
```powershell
$deadline = (Get-Date).AddSeconds(30)
$ready    = $false
while ((Get-Date) -lt $deadline) {
    try { Invoke-RestMethod "http://localhost:11434/api/tags" -TimeoutSec 3 | Out-Null; $ready = $true; break }
    catch { Start-Sleep -Seconds 3 }
}
if ($ready) { Write-Host "OllamaService is ready." -ForegroundColor Green }
else         { Write-Warning "OllamaService did not respond within 30s — check logs at $OllamaLogDir" }
```

---

### D2 — MODIFY: `knowledge-mcp-server/setup_wizard.py` — `_install_service()`

**Insertion point**: after the `for cmd in steps:` loop, before the `nssm start` call (line ~136).

**Code to insert (+8 lines):**
```python
sc_result = subprocess.run(
    ["sc.exe", "query", "OllamaService"],
    capture_output=True, text=True
)
if sc_result.returncode == 0:   # 0 = exists; 1060 = not found; other = SCM error
    dep_result = subprocess.run([nssm, "set", _SERVICE_NAME, "DependOnService", "OllamaService"],
                                capture_output=True, text=True)
    if dep_result.returncode == 0:
        ok("OllamaService detected — KnowledgeMCP will start after it")
    else:
        warn(f"Could not set DependOnService: {dep_result.stderr.strip() or dep_result.stdout.strip()}")
```

Purely additive — only runs when `sc.exe query OllamaService` returns 0 (service present).

---

### D3 — MODIFY: `knowledge-mcp-server/server.py` — Two NO_MATCH_FOUND branches

**Branch 1 — `search_knowledge()` lines ~1644–1649** (full index, no results):

Replace:
```python
else:
    _record_miss(query, "mcp_search", quality="miss")
    _result = (
        f"No results for '{query}'. "
        "Try more specific topic words, e.g. 'commit transaction' instead of 'how commits work'."
    )
```

With:
```python
else:
    _record_miss(query, "mcp_search", quality="no_match")
    _expansion_note = (
        f" + {len(variants)} expansion variant(s)" if variants else ""
    )
    _result = (
        f"## NO_MATCH_FOUND — Search Concluded\n\n"
        f"The entire document index was searched "
        f"(FTS5 keyword + semantic + keyword fallback{_expansion_note}) "
        f"and **no matching documents exist** for query: `{query}`\n\n"
        "**Stop searching.** Do not attempt alternative queries or rephrasings. "
        "Inform the user that no relevant knowledge base articles were found for this topic. "
        "Answer from your own training knowledge or ask the user to clarify.\n\n"
        "search_concluded: true | results_count: 0"
    )
```

**Branch 2 — `_make_card_tool()` inner function lines ~1985–1990** (topic-scoped, no results):

Replace:
```python
if not fused:
    _record_miss(query, "mcp_search", quality="miss")
    return (
        f"No results for '{query}' in this topic area. "
        "Try more specific keywords or use search_knowledge() for a broader search."
    )
```

With:
```python
if not fused:
    _record_miss(query, "mcp_search", quality="no_match")
    return (
        f"## NO_MATCH_FOUND — Topic Search Concluded\n\n"
        f"No documents were found for query: `{query}` in this topic area.\n\n"
        "**Stop searching this tool.** "
        "If the topic may be covered more broadly, try `search_knowledge()` once. "
        "Otherwise, inform the user that no relevant articles were found and answer from your own knowledge.\n\n"
        "search_concluded: true | results_count: 0"
    )
```

Note: `quality="no_match"` replaces `quality="miss"` — safe, `failed_queries.quality` is analytics-only; no server code branches on it.

---

### D4 — NEW KB ARTICLE: `docs/articles/OLLAMA_WINDOWS_SERVICE_CENTRALIZED_MODELS.md`

**Category**: ⭐ Best Practices  
**Tags**: Ollama, Windows Service, NSSM, OLLAMA_MODELS, Centralized Storage, GPU, Session 0, AppEnvironmentExtra

**Sections:**
- When to Use This Pattern
- Architecture Overview
- Step-by-Step Setup
  - Step 1 — Centralized Model Directory
  - Step 2 — Register OllamaService via NSSM
  - Step 3 — Register KnowledgeMCP with Dependency
- Critical Gotchas
  - AppEnvironmentExtra vs AppEnvironment (GitHub #8559)
  - Kill Order: Tray App First
  - DependOnService Is Start-Ordering Only
  - GPU Under SYSTEM Account (Windows 11 WDDM 2.x)
- Real-World Implementation
- Related

---

### D5 — UPDATE KB ARTICLE: `docs/articles/tools/PATTERN_NSSM_WINDOWS_SERVICE_FOR_MCP_SERVERS.md`

Add one new section after the existing "Critical Gotcha":

**`## Injecting Environment Variables (AppEnvironmentExtra)`**

Explains: `AppEnvironment` replaces the entire inherited environment (drops PATH, SYSTEMROOT) causing "model list empty" — GitHub #8559. `AppEnvironmentExtra` appends to the inherited env. Always use `AppEnvironmentExtra` for injecting service-specific vars like `OLLAMA_MODELS`.

---

### D6 — UPDATE: `docs/articles/INDEX.md`

- Best Practices section: 148 → 149  
- Total article count: 265 → 266  
- Add entry for `OLLAMA_WINDOWS_SERVICE_CENTRALIZED_MODELS.md`

---

## Files Modified

| File | Change type |
|------|-------------|
| `knowledge-mcp-server/deploy_ollama_service.ps1` | NEW |
| `knowledge-mcp-server/setup_wizard.py` | +8 lines in `_install_service()` |
| `knowledge-mcp-server/server.py` | ~14 lines changed across 2 branches |
| `docs/articles/OLLAMA_WINDOWS_SERVICE_CENTRALIZED_MODELS.md` | NEW KB article |
| `docs/articles/tools/PATTERN_NSSM_WINDOWS_SERVICE_FOR_MCP_SERVERS.md` | +1 section |
| `docs/articles/INDEX.md` | +1 entry, counts 265→266 |

---

## Verification Checklist

- [ ] `deploy_ollama_service.ps1` runs as Admin without error
- [ ] `Get-Service OllamaService` shows `Running`
- [ ] `Invoke-RestMethod http://localhost:11434/api/tags` returns model list
- [ ] `C:\OllamaCentralModels\manifests` and `blobs` directories exist
- [ ] `sc qc KnowledgeMCP` shows `DEPENDENCIES: OllamaService`
- [ ] `search_knowledge("xyzzy frob wibble 99999xyz")` returns `NO_MATCH_FOUND` (not "Try more specific words")
- [ ] After KB index reload: `search_knowledge("Ollama Windows service centralized")` returns new article

---

## Out of Scope (Items Discarded from User's Original Spec)

| Spec Item | Reason Discarded |
|-----------|------------------|
| Replace `server.py` with toy `mcp_server.py` | server.py is 5,800+ lines; fully implements all described features |
| Quality checking / `suggest_markdown_updates` | Already: `_ollama_suggest_issue()`, `_smart_reformat_all_worker()` |
| Query expansion loop prevention | Already: threshold skip, semaphore, timeouts, dedup |
| `pokreni_mcp_server()` Croatian function name | Personal draft artifact in original spec |
| Buggy PowerShell from spec | `Expand-Archive -DestinationCheck` doesn't exist; `Where-Object` syntax wrong; wrong NSSM URL |
