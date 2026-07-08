# TM #48: Dual Serena Instances for Parallel Projects (Mar 31, 2026)

**Problem**: Working across two AL projects (ADL.BC.DEV + BE-terna-Retail) required manually switching the active Serena project each session — context switch cost, risk of wrong project being active.

**Root Cause**: Only one Serena MCP server was configured. `activate_project()` can only serve one project at a time per instance.

**Solution**: Run two Serena processes on separate ports, each permanently dedicated to one project. Configure both in `mcp-config.json` with different server names → different tool prefixes → both accessible simultaneously in one Copilot CLI session.

______________________________________________________________________

## Setup

**`~/.copilot/mcp-config.json`**:

```json
{
  "mcpServers": {
    "serena": {
      "type": "http",
      "url": "http://localhost:9121/mcp"
    },
    "serena-adl-bc-dev": {
      "type": "http",
      "url": "http://localhost:9122/mcp"
    }
  }
}
```

| MCP Name            | Port | Project         | Tool Prefix           |
| ------------------- | ---- | --------------- | --------------------- |
| `serena`            | 9121 | ADL.BC.DEV      | `serena-*`            |
| `serena-adl-bc-dev` | 9122 | BE-terna-Retail | `serena-adl-bc-dev-*` |

**Startup script**: `C:\Users\<USERNAME>\Start-SerenaAll.ps1`\
Run before Copilot CLI. Starts both instances if not already running.

______________________________________________________________________

## ✅ DO's

- Run `Start-SerenaAll.ps1` **before** launching Copilot CLI
- **Reload CLI** after starting both servers (CLI caches MCP session IDs at startup)
- Always `activate_project()` at session start — each instance remembers last project across restarts
- Wait ~25s after start before calling tools (AL LSP takes time to init)
- Verify both ports: `netstat -an | Select-String ":9121 |:9122 "`

## ❌ DON'Ts

- Don't assume the correct project is already active — always verify with `get_current_config()`
- Don't start Copilot CLI before both Serena instances are LISTENING
- Don't switch projects mid-session on port 9122 (breaks BE-terna-Retail context)

______________________________________________________________________

## Session Init Pattern

```powershell
# 1. Verify both running
netstat -an | Select-String ":9121 |:9122 "

# 2. Activate correct projects
serena-adl-bc-dev-activate_project("BE-terna-Retail-Copilot")
serena-activate_project("ADL.BC.DEV")         # if serena-* tools available

# 3. Read memories
serena-adl-bc-dev-read_memory("current_work_phase_f")
```

**Impact**: No more manual project switching. Both projects always ready simultaneously.
