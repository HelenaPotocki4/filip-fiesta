# Ollama as a Windows Service with Centralized Model Storage

**Doc Type**: Knowledge
**Tags**: Ollama, Windows Service, NSSM, OLLAMA_MODELS, Centralized Storage, GPU, Session 0, AppEnvironmentExtra
**Date Added**: 2026-06-05

## When to Use This Pattern

Use this pattern when Ollama must start automatically on boot, survive user logouts, or serve multiple applications or users from a single model cache. It is the recommended setup for any machine where Ollama is a persistent infrastructure dependency (e.g. running alongside a Knowledge MCP server or a local AI pipeline).

## Architecture Overview

```text
Windows Boot
  └── SCM (Service Control Manager)
        ├── OllamaService (NSSM)
        │     └── ollama.exe serve
        │           OLLAMA_MODELS=C:\OllamaCentralModels (via AppEnvironmentExtra)
        └── KnowledgeMCPService (NSSM)
              DependOnService=OllamaService   ← start ordering only
              └── python server.py
```

All model data lives in `C:\OllamaCentralModels` — shared across services and user sessions. The directory contains `manifests\` and `blobs\` directly (Ollama's model store layout).

## Step-by-Step Setup

### Step 1 — Centralized Model Directory

Create the directory and grant SYSTEM + authenticated users modify access:

```powershell
New-Item -ItemType Directory -Path "C:\OllamaCentralModels" -Force | Out-Null
icacls "C:\OllamaCentralModels" /grant "NT AUTHORITY\SYSTEM:(OI)(CI)M" /T | Out-Null
icacls "C:\OllamaCentralModels" /grant "Authenticated Users:(OI)(CI)M" /T | Out-Null
```

If you have existing models in `%USERPROFILE%\.ollama\models`, move the **contents** (not the folder itself) into the new path:

```powershell
Move-Item "$env:USERPROFILE\.ollama\models\*" "C:\OllamaCentralModels\" -Force
```

`OLLAMA_MODELS` is the model store root — Ollama reads `manifests\` and `blobs\` directly from it. Do not create a nested `\models\` subdirectory.

### Step 2 — Register OllamaService via NSSM

```powershell
$nssm    = (Get-Command nssm).Source
$exe     = "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe"
$logDir  = "C:\OllamaCentralModels\logs"
$svcName = "OllamaService"

& $nssm install $svcName $exe serve
& $nssm set $svcName AppEnvironmentExtra "OLLAMA_MODELS=C:\OllamaCentralModels"
& $nssm set $svcName AppDirectory        (Split-Path $exe)
& $nssm set $svcName AppStdout           "$logDir\ollama.log"
& $nssm set $svcName AppStderr           "$logDir\ollama-err.log"
& $nssm set $svcName AppRotateFiles      1
& $nssm set $svcName AppRotateBytes      10485760
& $nssm set $svcName AppThrottle         5000
& $nssm set $svcName Start               SERVICE_AUTO_START
& $nssm start $svcName
```

The one-shot script `knowledge-mcp-server/deploy_ollama_service.ps1` automates all steps including auto-elevation, migration prompt, process cleanup, and readiness polling.

### Step 3 — Register KnowledgeMCP with Dependency

Run `knowledge-mcp-server/setup_wizard.py`. After registering the service it automatically checks for `OllamaService` via `sc.exe query` and sets `DependOnService=OllamaService` if found.

To verify:

```text
sc qc KnowledgeMCP
```

Look for `DEPENDENCIES: OllamaService` in the output.

## Critical Gotchas

### AppEnvironmentExtra vs AppEnvironment (GitHub #8559)

**Never use `AppEnvironment` to inject env vars into an NSSM service.**

`AppEnvironment` **replaces** the entire inherited environment — `PATH`, `SYSTEMROOT`, `TEMP`, and all Windows defaults are wiped. Ollama loses access to its libraries and returns an empty model list.

`AppEnvironmentExtra` **appends** to the inherited environment. Only the vars you specify are added or overridden. This is always the correct choice.

```powershell
# Wrong — wipes entire env:
& $nssm set OllamaService AppEnvironment "OLLAMA_MODELS=C:\OllamaCentralModels"

# Correct — appends to inherited env:
& $nssm set OllamaService AppEnvironmentExtra "OLLAMA_MODELS=C:\OllamaCentralModels"
```

### Kill Order: Tray App First

When stopping Ollama before re-registering the service, always kill the tray app before the server process.

The Ollama tray app (`ollama app.exe` / `ollama-app.exe`) monitors the server process and **automatically respawns it** if it exits. If you kill the server first, the tray relaunches it before you can register the service — leaving a stale foreground process competing with the service.

```powershell
# Correct kill order:
Get-Process | Where-Object { $_.Name -like "ollama*app*" } | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Get-Process -Name "ollama" -ErrorAction SilentlyContinue | Stop-Process -Force
```

Also remove the startup registry entry added by the GUI installer to prevent the tray from restarting on next login:

```powershell
Remove-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run" -Name "Ollama" -ErrorAction SilentlyContinue
```

### DependOnService Is Start-Ordering Only

`DependOnService=OllamaService` tells the SCM to start `OllamaService` before `KnowledgeMCPService`, but it does **not** wait for Ollama to be ready (i.e. accepting HTTP on port 11434). It only waits for the service status to transition to `Running`.

Implications:

- KnowledgeMCP may start before Ollama is ready to serve requests.
- `server.py` handles this gracefully: `_load_ollama_config()` reads from the SQLite `meta` table only — no Ollama API calls are made at startup. `_OLLAMA_MODEL = ""` short-circuits all Ollama feature paths when unconfigured, preventing any crash.
- `AppDelay` is NOT a valid NSSM parameter — do not add it.

### GPU Under SYSTEM Account (Windows 11 WDDM 2.x)

Running the service as `LocalSystem` (the NSSM default) works for GPU acceleration on Windows 11 with consumer Nvidia cards under WDDM 2.x. Session 0 isolation does not block GPU access for inference workloads.

On shared or server machines, a dedicated local user account is recommended:

1. Create `OllamaUser` with a strong password
1. Grant modify access to `C:\OllamaCentralModels`
1. Set in NSSM: `& $nssm set OllamaService ObjectName ".\OllamaUser" "<YourStrongPassword>"`

## Real-World Implementation

The `knowledge-mcp-server/deploy_ollama_service.ps1` script in this repository implements all of the above:

- Auto-elevation via `Start-Process -Verb RunAs`
- PS 5.1 compatible (no `?.` or `??` operators)
- Tray-first kill with `Where-Object { $_.Name -like "ollama*app*" }`
- Migration prompt for existing `%USERPROFILE%\.ollama\models`
- Explicit error if NSSM is not found (instead of silently falling back to `nssm` on PATH)
- 30-second readiness poll against `http://localhost:11434/api/tags`

## Related

- `docs/articles/tools/PATTERN_NSSM_WINDOWS_SERVICE_FOR_MCP_SERVERS.md` — general NSSM service pattern for MCP servers
- `knowledge-mcp-server/deploy_ollama_service.ps1` — one-shot provisioning script
- `knowledge-mcp-server/setup_wizard.py` — Knowledge MCP service registration (sets `DependOnService` automatically)
