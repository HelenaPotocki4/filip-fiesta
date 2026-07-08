# Teachable Moment #23: Serena MCP + Copilot CLI — Leading Newline Bug

**Date**: February 25, 2026\
**Context**: Configuring Serena MCP server with Copilot CLI\
**Impact**: 🔴 **BLOCKER** — MCP connection immediately drops; Serena unusable

______________________________________________________________________

## 🚨 THE PROBLEM

Copilot CLI MCP shows `MCP error -32000: Connection closed` immediately after connecting to Serena.

______________________________________________________________________

## 🔍 ROOT CAUSE

Copilot CLI sends `\n` (empty newline) as its **first message** before the JSON-RPC `initialize` request. Serena's MCP server tries to parse it as JSON and fails:

```
ERROR - Received exception from stream: 1 validation error for JSONRPCMessage
  Invalid JSON: EOF while parsing a value [input_value='\n']
MCP server shutting down
```

This is visible in Serena's logs at:
`C:\Users\<user>\.serena\logs\YYYY-MM-DD\mcp_*.txt`

**Secondary issue**: `uv` is NOT in PATH for Copilot CLI's spawned processes. Must use full path to `uv.exe`.

______________________________________________________________________

## ✅ THE SOLUTION

Create a Python wrapper that filters empty lines before passing to Serena:

```python
# C:\Users\<user>\serena-mcp-wrapper.py
import sys, subprocess, threading

UV_PATH = r"C:\Users\<user>\.local\bin\uv.exe"
SERENA_DIR = r"C:\serena"

def proxy_stdin(proc_stdin):
    try:
        for line in sys.stdin.buffer:
            if line.strip():  # ← skip empty lines (Copilot CLI's leading \n)
                proc_stdin.write(line)
                proc_stdin.flush()
    except: pass
    finally:
        try: proc_stdin.close()
        except: pass

def proxy_stdout(proc_stdout):
    try:
        while True:
            data = proc_stdout.read(4096)
            if not data: break
            sys.stdout.buffer.write(data); sys.stdout.buffer.flush()
    except: pass

def main():
    proc = subprocess.Popen(
        [UV_PATH, "--directory", SERENA_DIR, "run", "serena",
         "start-mcp-server", "--context", "agent", "--project", r"C:\path\to\your\project"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=sys.stderr)
    t1 = threading.Thread(target=proxy_stdin, args=(proc.stdin,), daemon=True)
    t2 = threading.Thread(target=proxy_stdout, args=(proc.stdout,), daemon=True)
    t1.start(); t2.start(); proc.wait(); t2.join(timeout=5)

if __name__ == "__main__": main()
```

**`~/.copilot/mcp-config.json`**:

```json
{
  "mcpServers": {
    "serena": {
      "command": "C:\\Users\\<user>\\AppData\\Roaming\\uv\\python\\cpython-3.11-windows-x86_64-none\\python.exe",
      "args": ["C:\\Users\\<user>\\serena-mcp-wrapper.py"],
      "type": "local",
      "tools": ["*"]
    }
  }
}
```

Find the exact Python path via: `uv python find`

______________________________________________________________________

## 🌐 HTTP MODE (Preferred — No Wrapper Needed)

If you can run Serena as an HTTP server, skip the stdio wrapper entirely:

```cmd
uv run --directory C:\serena serena start-mcp-server --transport streamable-http --port 9121 --context agent --project "C:\path\to\your\project"
```

> ⚠️ **Do NOT use `--project-from-cwd`** with `uv --directory`. The `--directory` flag changes CWD, so `--project-from-cwd` loads Serena's own source code instead of your project.

**`~/.copilot/mcp-config.json`**:

```json
{
  "mcpServers": {
    "serena": {
      "type": "http",
      "url": "http://localhost:9121/mcp"
    }
  }
}
```

**Auto-start (local only — skip in CI)**:

```powershell
if (-not ($env:CI -or $env:GITHUB_ACTIONS)) {
    if (-not (netstat -an | Select-String ":9121 ")) {
        if (-not (Test-Path "C:\serena")) { git clone https://github.com/oraios/serena C:\serena }
        $repo = (git rev-parse --show-toplevel).Replace('/', '\')
        Start-Process "$env:USERPROFILE\.local\bin\uv.exe" `
            -ArgumentList "--directory C:\serena run serena start-mcp-server --transport streamable-http --port 9121 --context agent --project `"$repo`"" `
            -WindowStyle Hidden
        Start-Sleep 3
    }
}
```

> ⚠️ **Do NOT use `--project-from-cwd`** with `uv --directory C:\serena`. The `--directory` flag changes CWD to `C:\serena`, causing `--project-from-cwd` to load Serena's own source code instead of your project.

See full guide: `docs/SERENA_SETUP.md` | Agnostic: `.github/Agnostic Instructions/SERENA_MCP_COPILOT_CLI_SETUP.md`

______________________________________________________________________

## 📋 DIAGNOSIS PATTERN

When MCP connection fails immediately:

1. Check Serena logs: `~\.serena\logs\YYYY-MM-DD\mcp_*.txt`
1. Look for `Invalid JSON` or `ValidationError` — means bad input from client
1. Test handshake manually: `echo '{"jsonrpc":"2.0",...}' | serena-cmd`
1. Check if `uv`/other tools are in PATH for spawned processes

______________________________________________________________________

## 🎯 KEY COMMANDS

```cmd
# Start Serena for a specific project (in CMD)
"C:\Users\<user>\.local\bin\uv.exe" --directory C:\serena run serena start-mcp-server --context agent --project "C:\path\to\project"

# Find uv Python path
uv python find

# Run /mcp in Copilot CLI to reload after config change
/mcp
```

______________________________________________________________________

## ✅ DO's

1. ✅ **Always check Serena logs first** on MCP connection failure
1. ✅ **Use full paths** for `uv.exe` and Python — PATH is not inherited by spawned processes
1. ✅ **Use `--project <path>`** — always specify the project path explicitly
1. ✅ **Never use `--project-from-cwd` with `uv --directory`** — `--directory` changes CWD to Serena's source, loading the wrong project
1. ✅ **Test MCP handshake manually** by piping JSON-RPC to the server process

## ❌ DON'Ts

1. ❌ **DON'T assume PATH is inherited** by Copilot CLI spawned processes
1. ❌ **DON'T trust "connection closed"** at face value — check server logs for real cause
1. ❌ **DON'T use `uv run` without full uv path** in MCP config on Windows

______________________________________________________________________

## 🔗 RELATED

- **Agnostic**: `.github/Agnostic Instructions/SERENA_MCP_COPILOT_CLI_SETUP.md`
- **Serena docs**: https://oraios.github.io/serena/02-usage/030_clients.html
- **Wrapper**: `C:\Users\<USERNAME>\serena-mcp-wrapper.py`
- **MCP config**: `~\.copilot\mcp-config.json`
