# Serena MCP Server — Remote & Server Deployment Guide

**Doc Type**: Knowledge
**Tags**: Serena, MCP, Remote Deployment, Auto-Start, Multi-Project, Server Configuration, Boot

> **Scope**: Setting up Serena on a remote server, auto-start on boot, multi-project hosting, and knowledge portability.
> **Applies to**: Any project using Serena MCP with Copilot CLI, Cursor, or other MCP clients.
> **Last Updated**: June 24, 2026 (updated for v1.5.3)

______________________________________________________________________

## Table of Contents

1. [Architecture Overview](#1-architecture-overview)
1. [Server Prerequisites](#2-server-prerequisites)
1. [Server Installation](#3-server-installation)
1. [Clone Repo & Configure Project](#4-clone-repo--configure-project)
1. [Starting Serena on Server](#5-starting-serena-on-server)
1. [Auto-Start on Boot](#6-auto-start-on-boot)
1. [Multi-Project Setup](#7-multi-project-setup)
1. [Client Configuration](#8-client-configuration)
1. [Knowledge Portability](#9-knowledge-portability)
1. [Security](#10-security)
1. [Monitoring & Maintenance](#11-monitoring--maintenance)
1. [Troubleshooting](#12-troubleshooting)

______________________________________________________________________

## 1. Architecture Overview

```text
Developer PC                    Remote Server
┌──────────────────┐           ┌─────────────────────────────┐
│ Copilot CLI      │──HTTP────▶│ Serena Instance 1 (:9121)   │
│ mcp-config.json  │           │   ├── Language Server (LSP)  │
│ url: server:9121 │           │   ├── git clone: Project A   │
│                  │           │   └── .serena/ (knowledge)   │
│                  │           │                               │
│                  │──HTTP────▶│ Serena Instance 2 (:9122)   │
│                  │           │   ├── Language Server (LSP)  │
│                  │           │   ├── git clone: Project B   │
│                  │           │   └── .serena/ (knowledge)   │
└──────────────────┘           └─────────────────────────────┘
```

**Key facts**:

- One Serena instance = one project (single-tenant)
- Multiple instances on different ports = multiple projects
- HTTP transport works over network (no localhost requirement)
- ~500MB RAM per instance (Language Server memory)

______________________________________________________________________

## 2. Server Prerequisites

### Windows Server

| Requirement                 | Version                  | Check Command                   |
| --------------------------- | ------------------------ | ------------------------------- |
| Windows Server              | 2019+                    | `winver`                        |
| Python                      | 3.11+ (3.13 recommended) | `python --version`              |
| uv (Python package manager) | Latest                   | `uv --version`                  |
| Git                         | 2.x+                     | `git --version`                 |
| Network                     | Port 9121+ open          | `Test-NetConnection -Port 9121` |

> ⚠️ **AL Language Server requires Windows.** For AL/Business Central projects, you MUST use a Windows server.

### Linux Server

| Requirement        | Version                  | Check Command       |
| ------------------ | ------------------------ | ------------------- |
| Ubuntu/Debian/RHEL | 20.04+                   | `lsb_release -a`    |
| Python             | 3.11+ (3.13 recommended) | `python3 --version` |
| uv                 | Latest                   | `uv --version`      |
| Git                | 2.x+                     | `git --version`     |

> ⚠️ **AL projects**: Linux works for non-AL languages (Python, Java, TypeScript, C#, Go, etc.).\
> AL Language Server is Windows-only — use Windows Server or WSL2 for AL projects.

______________________________________________________________________

## 3. Server Installation

### Install uv (Package Manager)

```bash
# Windows (PowerShell)
irm https://astral.sh/uv/install.ps1 | iex

# Linux/macOS
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Install Serena

**Option A: From Git (recommended — pin to a release tag)**

```bash
# Linux
git clone --branch v1.5.3 --depth 1 https://github.com/oraios/serena.git /opt/serena
# Windows
git clone --branch v1.5.3 --depth 1 https://github.com/oraios/serena.git C:\serena
```

> Remaining sections use `uv --directory /opt/serena run serena ...` which assumes this git clone path.

**Option B: From PyPI (no clone needed)**

```bash
uvx --python 3.13 serena start-mcp-server --transport streamable-http --port 9121 --context agent ...
```

> If using Option B, skip the `--directory /opt/serena` flag in subsequent commands — `uvx` handles the environment automatically.

### Verify Installation

```bash
# Check version
uv --directory /opt/serena run serena --version

# Check available startup options
uv --directory /opt/serena run serena start-mcp-server --help
```

> **Note (v1.5.2)**: `fortls` and `pyright` are installed on-the-fly when first needed — they no longer need to be pre-installed on the server.

______________________________________________________________________

## 4. Clone Repo & Configure Project

### Clone Your Project

```bash
# Linux
git clone https://github.com/your-org/your-project.git /opt/projects/my-project

# Windows
git clone https://github.com/your-org/your-project.git C:\Projects\my-project
```

### Serena Project Configuration

If the project already has `.serena/project.yml` (committed to git), Serena auto-loads it.

If not, initialize:

```bash
# Scaffold .serena/project.yml (since v1.1.0)
uv --directory /opt/serena run serena init --project "/opt/projects/my-project"

# Or activate project by starting the server (creates .serena/ if missing)
serena start-mcp-server --project "/opt/projects/my-project" --transport streamable-http --port 9121
# Then run onboarding from your MCP client
```

> **`project.local.yml`** (v1.0.0): Create `.serena/project.local.yml` for machine-specific overrides (local paths, backend preference). Gitignored — do not commit.
>
> **`added_modes`** (v1.3.0 breaking change): To add custom tool modes in `project.yml`, use `added_modes` — `base_modes` can no longer be overridden at project level.

### Keep Repo Updated

Set up a cron job or scheduled task to pull latest changes:

```bash
# Linux cron (every 15 minutes)
*/15 * * * * cd /opt/projects/my-project && git pull origin main --quiet

# Windows Task Scheduler (PowerShell script)
# Create pull-repos.ps1:
Set-Location C:\Projects\my-project
git pull origin main --quiet
```

> ⚠️ **Important**: After `git pull`, Serena picks up file changes automatically. No restart needed for file content.\
> **Exception**: If `project.yml` changes, restart Serena.

______________________________________________________________________

## 5. Starting Serena on Server

### Available Startup Flags

| Flag                        | Default | Description                                                       |
| --------------------------- | ------- | ----------------------------------------------------------------- |
| `--project`                 | None    | Path to project (REQUIRED)                                        |
| `--transport`               | stdio   | `streamable-http` for server deployment                           |
| `--host`                    | 0.0.0.0 | Listen address (`0.0.0.0` = all interfaces)                       |
| `--port`                    | 8000    | Listen port                                                       |
| `--context`                 | default | Context profile (`agent` recommended for AI clients)              |
| `--log-level`               | INFO    | DEBUG, INFO, WARNING, ERROR, CRITICAL                             |
| `--tool-timeout`            | 240     | Seconds before tool call times out                                |
| `--enable-web-dashboard`    | true    | Web dashboard for monitoring                                      |
| `--open-web-dashboard`      | true    | Auto-open browser (disable on servers: `--no-open-web-dashboard`) |
| `--language-backend`        | LSP     | `LSP` or `JetBrains`                                              |
| `--trace-lsp-communication` | false   | Debug LSP issues                                                  |

### Manual Start (Testing)

```bash
# Linux (from git install)
uv --directory /opt/serena run serena start-mcp-server \
  --transport streamable-http \
  --host 0.0.0.0 \
  --port 9121 \
  --context agent \
  --no-open-web-dashboard \
  --project "/opt/projects/my-project"

# Windows (from git install)
uv --directory C:\serena run serena start-mcp-server `
  --transport streamable-http `
  --host 0.0.0.0 `
  --port 9121 `
  --context agent `
  --no-open-web-dashboard `
  --project "C:\Projects\my-project"
```

### Verify It's Running

```bash
# Check port
curl http://localhost:9121/mcp  # Should return 405 Method Not Allowed (GET not supported)

# Check from remote
curl http://server-ip:9121/mcp
```

______________________________________________________________________

## 6. Auto-Start on Boot

### Linux: systemd Service

Create `/etc/systemd/system/serena-project-a.service`:

```ini
[Unit]
Description=Serena MCP Server - Project A
After=network.target
Wants=network-online.target

[Service]
Type=simple
User=serena
Group=serena
WorkingDirectory=/opt/projects/my-project
ExecStart=/usr/local/bin/uv --directory /opt/serena run serena start-mcp-server \
  --transport streamable-http \
  --host 0.0.0.0 \
  --port 9121 \
  --context agent \
  --no-open-web-dashboard \
  --project "/opt/projects/my-project"
Restart=on-failure
RestartSec=10
StandardOutput=journal
StandardError=journal

# Resource limits (optional)
MemoryMax=2G
CPUQuota=200%

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start
sudo systemctl daemon-reload
sudo systemctl enable serena-project-a
sudo systemctl start serena-project-a

# Check status
sudo systemctl status serena-project-a

# View logs
sudo journalctl -u serena-project-a -f
```

### Windows: Scheduled Task (On Startup)

Create `C:\Scripts\start-serena.ps1`:

```powershell
# Serena Auto-Start Script for Windows Server
# Runs on system startup via Task Scheduler

$ProjectPath = "C:\Projects\my-project"
$SerenaDir = "C:\serena"
$Port = 9121
$LogFile = "C:\Logs\serena-project-a.log"

# Ensure log directory exists
New-Item -ItemType Directory -Force -Path (Split-Path $LogFile) | Out-Null

# Check if already running on this port
$existing = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue
if ($existing) {
    "$(Get-Date) - Port $Port already in use, skipping" | Out-File $LogFile -Append
    exit 0
}

# Pull latest code
Set-Location $ProjectPath
git pull origin main --quiet 2>&1 | Out-File $LogFile -Append

# Start Serena
$uvPath = (where.exe uv 2>$null | Select-Object -First 1)
if (-not $uvPath) {
    $uvPath = "$env:USERPROFILE\.local\bin\uv.exe"
}

"$(Get-Date) - Starting Serena on port $Port for $ProjectPath" | Out-File $LogFile -Append

Start-Process $uvPath -ArgumentList @(
    "--directory", $SerenaDir,
    "run", "serena", "start-mcp-server",
    "--transport", "streamable-http",
    "--host", "0.0.0.0",
    "--port", $Port,
    "--context", "agent",
    "--no-open-web-dashboard",
    "--project", $ProjectPath
) -WindowStyle Hidden -RedirectStandardOutput "$LogFile.stdout" -RedirectStandardError "$LogFile.stderr"

# Wait and verify
Start-Sleep -Seconds 15
$running = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue
if ($running) {
    "$(Get-Date) - ✅ Serena running on port $Port" | Out-File $LogFile -Append
} else {
    "$(Get-Date) - ❌ Serena failed to start" | Out-File $LogFile -Append
}
```

Register as scheduled task:

```powershell
# Create scheduled task (runs at system startup)
$action = New-ScheduledTaskAction `
    -Execute "powershell.exe" `
    -Argument "-ExecutionPolicy Bypass -File C:\Scripts\start-serena.ps1"

$trigger = New-ScheduledTaskTrigger -AtStartup

$principal = New-ScheduledTaskPrincipal `
    -UserId "SYSTEM" `
    -LogonType ServiceAccount `
    -RunLevel Highest

$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 1)

Register-ScheduledTask `
    -TaskName "Serena-ProjectA" `
    -Action $action `
    -Trigger $trigger `
    -Principal $principal `
    -Settings $settings `
    -Description "Auto-start Serena MCP for Project A on port 9121"

# Verify
Get-ScheduledTask -TaskName "Serena-ProjectA"
```

### Windows: NSSM (Non-Sucking Service Manager) — Alternative

For a proper Windows Service that auto-restarts:

```powershell
# Install NSSM
choco install nssm -y

# Create service
nssm install SerenaProjectA "C:\Users\admin\.local\bin\uv.exe" `
    "--directory C:\serena run serena start-mcp-server --transport streamable-http --host 0.0.0.0 --port 9121 --context agent --no-open-web-dashboard --project C:\Projects\my-project"

# Configure
nssm set SerenaProjectA AppDirectory "C:\Projects\my-project"
nssm set SerenaProjectA DisplayName "Serena MCP - Project A"
nssm set SerenaProjectA Description "Serena AI Code Intelligence for Project A"
nssm set SerenaProjectA Start SERVICE_AUTO_START
nssm set SerenaProjectA AppStdout "C:\Logs\serena-a-stdout.log"
nssm set SerenaProjectA AppStderr "C:\Logs\serena-a-stderr.log"
nssm set SerenaProjectA AppRotateFiles 1
nssm set SerenaProjectA AppRotateBytes 10485760

# Start
nssm start SerenaProjectA

# Check status
nssm status SerenaProjectA
```

______________________________________________________________________

## 7. Multi-Project Setup

Run multiple Serena instances on different ports:

```bash
# Project A — port 9121
serena start-mcp-server --transport streamable-http --port 9121 --project "/opt/projects/project-a" ...

# Project B — port 9122
serena start-mcp-server --transport streamable-http --port 9122 --project "/opt/projects/project-b" ...

# Project C — port 9123
serena start-mcp-server --transport streamable-http --port 9123 --project "/opt/projects/project-c" ...
```

### Linux: Multiple systemd Services

```bash
# Copy and modify service file for each project
sudo cp /etc/systemd/system/serena-project-a.service /etc/systemd/system/serena-project-b.service
# Edit: change port, project path, description
sudo systemctl enable serena-project-b
sudo systemctl start serena-project-b
```

### Windows: Multiple Scheduled Tasks or NSSM Services

```powershell
# Register separate tasks with different ports
# Task 1: Serena-ProjectA (port 9121)
# Task 2: Serena-ProjectB (port 9122)
# Each references a copy of start-serena.ps1 with different $Port and $ProjectPath
```

### Resource Planning

| Instances    | RAM (approx) | CPU        | Notes                            |
| ------------ | ------------ | ---------- | -------------------------------- |
| 1 project    | ~500MB–1GB   | Low (idle) | Single Language Server           |
| 3 projects   | ~1.5–3GB     | Low        | Three Language Servers           |
| 5 projects   | ~2.5–5GB     | Moderate   | Consider dedicated server        |
| 10+ projects | ~5–10GB      | Moderate   | Use load balancing or containers |

______________________________________________________________________

## 8. Client Configuration

### Single Project (Local mcp-config.json)

```json
{
  "servers": {
    "serena": {
      "type": "http",
      "url": "http://server-ip:9121/mcp"
    }
  }
}
```

### Multiple Projects

```json
{
  "servers": {
    "serena-retail": {
      "type": "http",
      "url": "http://server-ip:9121/mcp"
    },
    "serena-erp": {
      "type": "http",
      "url": "http://server-ip:9122/mcp"
    },
    "serena-web": {
      "type": "http",
      "url": "http://server-ip:9123/mcp"
    }
  }
}
```

Tools appear with prefixes: `serena-retail-find_symbol`, `serena-erp-find_symbol`, etc.

### Secure Connection via SSH Tunnel

```bash
# From developer PC — tunnel local ports to remote server
ssh -L 9121:localhost:9121 -L 9122:localhost:9122 user@server

# Then use localhost in mcp-config.json (traffic encrypted via SSH)
{
  "servers": {
    "serena": {
      "type": "http",
      "url": "http://localhost:9121/mcp"
    }
  }
}
```

______________________________________________________________________

## 9. Knowledge Portability

### What Is Serena's "Project Knowledge"?

Serena's knowledge lives in `.serena/` (inside your repository):

```text
.serena/
├── project.yml          # Project config (languages, tools, modes)
├── .gitignore           # Excludes /cache
└── memories/            # Domain knowledge (markdown files)
    ├── project_overview.md
    ├── al_coding_patterns.md
    ├── architecture.md
    ├── testing_patterns.md
    ├── error_handling.md
    ├── current_work.md
    └── teachable_moments.md
```

### Portability Matrix

| Component            | Location                      | Portable?  | How to Copy                               |
| -------------------- | ----------------------------- | ---------- | ----------------------------------------- |
| **project.yml**      | `.serena/project.yml`         | ✅ Fully   | Committed to git — auto-travels with repo |
| **Memories**         | `.serena/memories/*.md`       | ✅ Fully   | Committed to git — auto-travels with repo |
| **Cache**            | `.serena/cache/`              | ❌ No      | Gitignored, rebuilt automatically         |
| **Global config**    | `~/.serena/serena_config.yml` | ⚠️ Partial | Copy manually, adjust paths               |
| **Language Servers** | `~/.serena/language_servers/` | ❌ No      | Downloaded automatically per machine      |

### Copying Knowledge to Another Machine

**The simple answer**: `git clone` your repo. That's it.

Since `.serena/project.yml` and `.serena/memories/` are committed to git, cloning the repo gives the new machine ALL project knowledge automatically.

```bash
# New machine — gets ALL Serena knowledge
git clone https://github.com/your-org/your-project.git
# .serena/ is included → Serena loads project config + memories
```

### Copying Knowledge to a New Project

```bash
# Copy memories from Project A to Project B
cp -r /path/to/project-a/.serena/memories/ /path/to/project-b/.serena/memories/

# Edit memories to remove project-specific references
# Keep: architecture patterns, coding standards, testing strategies
# Remove: specific file paths, current work status, project-specific configs
```

### Sharing Knowledge Across Teams

Since memories are markdown files committed to git:

1. **Team member A** updates a memory during their session
1. **Commits**: `git commit -m "docs(serena): Update architecture memory"`
1. **Pushes**: `git push`
1. **Team member B** pulls: `git pull` → Serena automatically uses updated memories
1. **Conflict?** Standard git merge — memories are plain markdown

### Creating Reusable Knowledge Templates

Extract language/framework patterns into template memories:

```bash
# Template: AL/BC project starter memories
templates/serena-al-starter/
├── project_overview_template.md    # Generic AL project structure
├── al_coding_patterns.md           # BC27 standards (reusable as-is)
├── testing_patterns.md             # AL Test framework patterns
└── error_handling.md               # ErrorInfo patterns

# Apply to new project
cp templates/serena-al-starter/*.md /new-project/.serena/memories/
```

### When to Re-Run Onboarding

| Scenario                      | Action                                               |
| ----------------------------- | ---------------------------------------------------- |
| New team member joins         | No re-onboard needed — `git clone` includes memories |
| Major architecture change     | Re-run onboarding to refresh `project_overview.md`   |
| New language added to project | Re-run onboarding for LSP to discover new files      |
| >30% code changed             | Consider re-onboarding for fresh analysis            |
| Serena version upgrade        | Usually not needed — memories are format-stable      |

______________________________________________________________________

## 10. Security

### ⚠️ Serena Has No Built-In Authentication

By default, anyone who can reach the port can use Serena (read files, execute commands).

### Recommended Security Layers

**Option 1: SSH Tunnel (Simplest — Recommended)**

```bash
# Developer connects via SSH tunnel
ssh -L 9121:localhost:9121 user@server
# Serena binds to localhost only: --host 127.0.0.1
```

**Option 2: Reverse Proxy with Auth (nginx)**

```nginx
server {
    listen 443 ssl;
    server_name serena.internal.company.com;

    ssl_certificate /etc/ssl/certs/serena.crt;
    ssl_certificate_key /etc/ssl/private/serena.key;

    location /mcp {
        auth_basic "Serena MCP";
        auth_basic_user_file /etc/nginx/.htpasswd;
        proxy_pass http://127.0.0.1:9121;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

**Option 3: VPN Only**

- Bind Serena to VPN interface only
- Only VPN-connected developers can reach it

**Option 4: Firewall Rules**

```bash
# Linux: Allow only specific IPs
sudo ufw allow from 10.0.0.0/24 to any port 9121

# Windows:
New-NetFirewallRule -DisplayName "Serena MCP" -Direction Inbound -LocalPort 9121 -Protocol TCP -RemoteAddress 10.0.0.0/24 -Action Allow
```

### Security Hardening (v1.2.0+)

- Memory names with `".."` are automatically rejected (path traversal guard) — no manual validation needed.
- Read-only tool checks are enforced in project server mode.

### Best Practice: Bind to Localhost + SSH

```bash
# Server: Bind to localhost only (not 0.0.0.0)
serena start-mcp-server --host 127.0.0.1 --port 9121 ...

# Developers: Connect via SSH tunnel
ssh -L 9121:localhost:9121 user@server
```

This gives encryption + authentication with zero extra configuration.

______________________________________________________________________

## 11. Monitoring & Maintenance

### Health Check Script

```bash
#!/bin/bash
# health-check.sh — Run from cron every 5 minutes

PORTS=(9121 9122 9123)

for port in "${PORTS[@]}"; do
    response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:$port/mcp 2>/dev/null)
    if [ "$response" != "405" ] && [ "$response" != "200" ]; then
        echo "$(date) - ❌ Serena on port $port is DOWN (HTTP $response)" >> /var/log/serena-health.log
        systemctl restart serena-project-$(echo $port | sed 's/912//')
    fi
done
```

### Log Rotation

**Linux**: systemd journal handles rotation automatically.

**Windows**: Use NSSM's built-in rotation (`AppRotateFiles`, `AppRotateBytes`) or:

```powershell
# Rotate logs weekly
$logDir = "C:\Logs"
Get-ChildItem "$logDir\serena-*.log" | Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-7) } | Remove-Item
```

### Git Sync for Server Repos

```bash
# Cron: Pull latest code every 15 minutes
*/15 * * * * cd /opt/projects/my-project && git pull origin main --quiet 2>&1 >> /var/log/serena-git-sync.log
```

______________________________________________________________________

## 12. Troubleshooting

| Symptom                        | Cause                           | Fix                                                                    |
| ------------------------------ | ------------------------------- | ---------------------------------------------------------------------- |
| Port already in use            | Previous instance didn't stop   | Kill process: `lsof -i :9121` / `Get-NetTCPConnection -LocalPort 9121` |
| Connection refused from remote | Firewall blocking               | Open port or use SSH tunnel                                            |
| Serena starts but no symbols   | LSP still indexing              | Wait 30-60s, check CPU usage                                           |
| `find_symbol` returns `[]`     | Wrong symbol name (AL)          | Use display names with spaces (see TM #24)                             |
| High memory usage              | Large project + Language Server | Normal (~500MB per instance), set `MemoryMax` in systemd               |
| Serena crashes on git pull     | File lock conflict              | Stop Serena before pull, or use `--force` flag                         |
| Dashboard not accessible       | Bound to localhost              | Use `--host 0.0.0.0` or SSH tunnel to dashboard port                   |
| SSL/TLS needed                 | Direct internet exposure        | Use reverse proxy (nginx) with SSL certificate                         |

______________________________________________________________________

## Quick Reference: Complete Server Setup (Copy-Paste)

### Linux (Ubuntu) — Single Project

```bash
# 1. Install
curl -LsSf https://astral.sh/uv/install.sh | sh
git clone https://github.com/oraios/serena.git /opt/serena
git clone https://github.com/your-org/project.git /opt/projects/my-project

# 2. Create service
sudo cat > /etc/systemd/system/serena.service << 'EOF'
[Unit]
Description=Serena MCP Server
After=network.target
[Service]
Type=simple
User=serena
ExecStart=/usr/local/bin/uv --directory /opt/serena run serena start-mcp-server --transport streamable-http --host 127.0.0.1 --port 9121 --context agent --no-open-web-dashboard --project /opt/projects/my-project
Restart=on-failure
RestartSec=10
[Install]
WantedBy=multi-user.target
EOF

# 3. Start
sudo systemctl daemon-reload && sudo systemctl enable serena && sudo systemctl start serena

# 4. Verify
curl http://localhost:9121/mcp  # Should return 405
```

### Windows Server — Single Project

```powershell
# 1. Install
winget install --id=astral-sh.uv -e
git clone https://github.com/oraios/serena.git C:\serena
git clone https://github.com/your-org/project.git C:\Projects\my-project

# 2. Create auto-start task (see Section 6 for full script)
# Save start-serena.ps1, register as scheduled task

# 3. Start manually (first time)
uv --directory C:\serena run serena start-mcp-server `
  --transport streamable-http --host 127.0.0.1 --port 9121 `
  --context agent --no-open-web-dashboard `
  --project "C:\Projects\my-project"

# 4. Verify
Invoke-WebRequest -Uri http://localhost:9121/mcp -Method POST -ErrorAction SilentlyContinue
```

A `405 Method Not Allowed` response confirms the MCP endpoint is reachable. Register the server in `mcp-config.json` using port 9121 and the `streamable-http` transport.
