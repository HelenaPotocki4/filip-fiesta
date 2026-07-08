# Dual Serena MCP Instances — Parallel Project Setup

**Doc Type**: Knowledge
**Tags**: Serena, MCP, Multiple Projects, Parallel Development, Copilot CLI, Configuration, Code Intelligence

**Applies to**: Any setup where you work across two projects in the same Copilot CLI session.

## The Pattern

Run two Serena MCP server processes on different ports. Configure both in `mcp-config.json` with different server names. Each server name becomes a tool prefix, so both are accessible simultaneously.

## mcp-config.json Template

`~/.copilot/mcp-config.json`:

```json
{
  "mcpServers": {
    "serena-project-a": {
      "type": "http",
      "url": "http://localhost:9121/mcp"
    },
    "serena-project-b": {
      "type": "http",
      "url": "http://localhost:9122/mcp"
    }
  }
}
```

Tool prefixes will be:

- `serena-project-a-*` → port 9121
- `serena-project-b-*` → port 9122

## Startup Script Template (PowerShell)

```powershell
$uv = (where.exe uv | Select-Object -First 1)

$instances = @(
    @{ Port = 9121; Project = "C:\path\to\ProjectA"; Label = "Project A" },
    @{ Port = 9122; Project = "C:\path\to\ProjectB"; Label = "Project B" }
)

foreach ($inst in $instances) {
    $listening = netstat -an | Select-String ":$($inst.Port) "
    if ($listening) {
        Write-Host "✅ $($inst.Label) (port $($inst.Port)) already running"
    } else {
        Write-Host "🚀 Starting $($inst.Label) on port $($inst.Port)..."
        Start-Process $uv `
            -ArgumentList "--directory `"C:\serena`" run serena start-mcp-server --transport streamable-http --port $($inst.Port) --context agent --project `"$($inst.Project)`"" `
            -WindowStyle Hidden
    }
}

Start-Sleep 25
netstat -an | Select-String ":9121 |:9122 "
Write-Host "👉 Reload Copilot CLI to activate both MCP tool sets."
```

## Session Initialization

```powershell
# 1. Verify both ports listening
netstat -an | Select-String ":9121 |:9122 "

# 2. Activate correct project on each instance
serena-project-a-activate_project("ProjectA-Name")
serena-project-b-activate_project("ProjectB-Name")

# 3. Verify
serena-project-a-get_current_config()
serena-project-b-get_current_config()
```

## Key Rules

1. **Start both servers BEFORE launching Copilot CLI** — tool sets are loaded at CLI startup only
1. **Reload CLI after starting servers** — it caches MCP session IDs
1. **Wait ~25s for LSP init** — especially for large codebases (AL, C#)
1. **Always verify active project** — use `get_current_config()`, never assume
1. **One port = one project** — don't switch projects mid-session on a shared port

## Troubleshooting

| Symptom                    | Cause                             | Fix                                  |
| -------------------------- | --------------------------------- | ------------------------------------ |
| Tools not available in CLI | Server started after CLI          | Reload CLI                           |
| "No valid session ID"      | LSP still initializing            | Wait 10-15s, retry                   |
| Wrong project active       | Previous session left it switched | Call `activate_project()` explicitly |
| Port already in use        | Previous instance still running   | Skip start (already listening)       |
