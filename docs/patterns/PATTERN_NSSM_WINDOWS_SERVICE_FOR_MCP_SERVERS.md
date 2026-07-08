# Pattern: NSSM Windows Service for Persistent Local Servers

**Category**: 🔧 Pattern
**Tags**: NSSM, Windows Service, MCP Server, Python, Auto-Start, Task Scheduler, Boot, Headless, setup_wizard
**Date Added**: 2026-05-31

______________________________________________________________________

## When to Use This Pattern

Use a **Windows Service** (via NSSM) instead of a **Task Scheduler job** when:

- Other software (AI clients, IDEs, CLIs) needs to connect to your server **on demand** without a user being logged in
- The server must **survive reboots** and be available immediately at boot
- You want **automatic restart** if the server crashes
- The server should run **headlessly** — no terminal window, no active user session required

Use Task Scheduler only for: user-space scripts, periodic jobs that run while you're logged in, or scheduled reports.

**Decision rule**: If anything connects to your server rather than you manually starting it, use a Windows Service.

______________________________________________________________________

## Why Not Task Scheduler?

Task Scheduler's `AtLogon` trigger only fires when a specific user logs in interactively. This means:

- Server is unavailable after a reboot until someone logs in
- Server stops when the user logs out or the session disconnects
- Remote/headless use cases break silently — the server just isn't there
- Services manager (`services.msc`) doesn't show it; harder to diagnose

NSSM wraps any executable as a proper Windows Service: starts at boot, runs under the SYSTEM account by default, auto-restarts on crash, appears in `services.msc` and responds to `sc` commands.

______________________________________________________________________

## The Pattern (Python CLI app → Windows Service)

### Step 1: Install NSSM

```powershell
winget install --id=nssm -e --source winget
```

Verify: `nssm version`

### Step 2: Register the service

```powershell
$nssm   = (Get-Command nssm -ErrorAction SilentlyContinue)?.Source ?? "nssm"
$python = "C:\path\to\.venv\Scripts\python.exe"
$script = "C:\path\to\server.py"
$name   = "MyServiceName"

# Register
& $nssm install $name $python

# CRITICAL: forward CLI flags as AppParameters — they are NOT auto-forwarded
& $nssm set $name AppParameters "$script --no-watch --fts-only"

# Set working directory
& $nssm set $name AppDirectory "C:\path\to\server-dir"

# Configure logging (rotate at 10 MB)
& $nssm set $name AppStdout "C:\path\to\logs\service.log"
& $nssm set $name AppStderr "C:\path\to\logs\service-err.log"
& $nssm set $name AppRotateFiles 1
& $nssm set $name AppRotateBytes 10485760

# Start the service
& $nssm start $name
```

### Step 3: Verify

```powershell
Get-Service -Name $name        # should show Running
sc.exe query $name             # alternative
```

### Step 4: Unregister

```powershell
& $nssm stop $name
& $nssm remove $name confirm
```

______________________________________________________________________

## Critical Gotcha: AppParameters Are Not Auto-Forwarded

When NSSM wraps `python.exe`, it runs `python.exe` with no arguments by default. **CLI flags your app reads (like `--no-watch`, `--fts-only`, `--port`) are silently absent unless you explicitly set them via `nssm set AppParameters`.**

Symptoms of missing parameters: service starts successfully but behaves as if defaults were applied — which may be functionally wrong (e.g., embedding model loads when `--fts-only` was intended).

Always build `AppParameters` from your config and set it explicitly — even if it's just the script path:

```powershell
# Minimum — script path only
& $nssm set $name AppParameters "server.py"

# With flags
& $nssm set $name AppParameters "server.py --no-watch --fts-only"
```

______________________________________________________________________

## Injecting Environment Variables (AppEnvironmentExtra)

Use `AppEnvironmentExtra` — never `AppEnvironment` — when injecting service-specific environment variables.

| NSSM parameter        | Behaviour                                                                                                                                      |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| `AppEnvironment`      | **Replaces** the entire inherited environment. `PATH`, `SYSTEMROOT`, `TEMP`, and all Windows defaults are wiped. **Breaks most applications.** |
| `AppEnvironmentExtra` | **Appends** to the inherited environment. Only the variables you specify are added or overridden. Always correct.                              |

```powershell
# Wrong — wipes entire env (Ollama returns empty model list, GitHub NSSM #8559):
& $nssm set $name AppEnvironment "OLLAMA_MODELS=C:\OllamaCentralModels"

# Correct — appends to inherited env:
& $nssm set $name AppEnvironmentExtra "OLLAMA_MODELS=C:\OllamaCentralModels"
```

This affects any service that depends on env vars being inherited (PATH for finding executables, SYSTEMROOT for Windows APIs, TEMP for scratch files). When symptoms are "service starts but behaves as if the env is empty", the cause is almost always `AppEnvironment` instead of `AppEnvironmentExtra`.

______________________________________________________________________

## Check nssm start Result

`nssm start` returns a non-zero exit code if the service fails to start. Check it:

```python
result = subprocess.run([nssm, "start", service_name])
if result.returncode != 0:
    print(f"[WARNING] Service installed but failed to start — check logs or run: nssm start {service_name}")
```

A service can install successfully but fail to start (wrong Python path, port already in use, etc.). A silent non-zero return leaves the user thinking the service is running when it isn't.

______________________________________________________________________

## Real-World Implementation

See `knowledge-mcp-server/setup_wizard.py` — functions `_install_service()` and `_remove_service()` implement this pattern for the Knowledge MCP server. The `_install_service()` function accepts `enable_watch` and `fts_only` flags and builds `AppParameters` dynamically.

______________________________________________________________________

## Related

- `SERENA_SERVER_DEPLOYMENT_GUIDE.md` — NSSM usage for Serena MCP in multi-project deployments
- `TM_27_POWERSHELL_STOP_KILLS_EXTERNAL_PROCESS_CHECK.md` — PowerShell footgun when scripting the install
- `tools/KNOWLEDGE_MCP_SERVER.md` — Knowledge MCP server that uses this pattern
