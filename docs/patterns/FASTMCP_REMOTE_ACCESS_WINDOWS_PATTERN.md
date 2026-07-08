# FastMCP Remote Access on Windows

**Category**: Pattern
**Date Added**: 2026-06-01
**Status**: Active
**Tags**: FastMCP, MCP Server, Python, Windows, Networking, Firewall, Remote Access, Configuration

> **Note**: `betzagbcdev04` below is an illustrative example hostname from this pattern's original
> write-up, not necessarily a live current endpoint. For this template's current Knowledge MCP
> configuration, see `docs/instructions/AI_INIT.md §Knowledge MCP Server Endpoints`.

______________________________________________________________________

## Overview

FastMCP servers default to binding on `127.0.0.1` (loopback only), making them unreachable from any other machine on the network. Three changes are needed to expose a FastMCP server to remote clients on Windows: bind to `0.0.0.0`, open the Windows Firewall port, and treat the client-side `.mcp.json` as a per-machine file (gitignored).

______________________________________________________________________

## Problem Statement

### What Problem Does This Solve?

A FastMCP server running on a shared/dev server appears to work fine locally (via RDP or console) but is completely unreachable from any other machine — even when the hostname resolves and the port number is correct.

### When Does This Problem Occur?

- Running the MCP server on a team server (e.g., `betzagbcdev04`) and connecting from a developer workstation
- Any deployment where the server and client are on different machines

### Impact

- `http://servername:port/ui` times out — no response
- Claude Code cannot connect to the MCP endpoint
- No error is shown server-side; it appears healthy from the server itself

______________________________________________________________________

## Solution

### Approach

Three independent fixes, all required:

1. **Server binding**: set `KNOWLEDGE_HOST=0.0.0.0` so the server listens on all network interfaces
1. **Firewall**: create an inbound Windows Firewall rule for the port
1. **Client config**: gitignore `.mcp.json` so each developer maintains their own local copy pointing to the right server URL

### Implementation Steps

1. **On the server — bind to all interfaces**

   Add to `knowledge-mcp-server/.env`:

   ```
   KNOWLEDGE_HOST=0.0.0.0
   ```

   Then restart: `.\start.ps1`

   The server reads this via:

   ```python
   _HOST = os.environ.get("KNOWLEDGE_HOST", "127.0.0.1")
   mcp = FastMCP("knowledge-base", host=_HOST, port=_PORT)
   ```

1. **On the server — open the firewall port**

   Run as Administrator (or via `install.ps1`, which does this automatically):

   ```powershell
   New-NetFirewallRule -DisplayName "Knowledge MCP Server (port 9130)" `
       -Direction Inbound -Protocol TCP -LocalPort 9130 -Action Allow
   ```

1. **On each developer machine — point `.mcp.json` at the server**

   ```json
   {
     "mcpServers": {
       "knowledge": {
         "type": "http",
         "url": "http://betzagbcdev04:9130/mcp"
       }
     }
   }
   ```

   `.mcp.json` is gitignored — each developer keeps their own local copy.

### Key Points

- **`127.0.0.1` vs `0.0.0.0`**: `127.0.0.1` (loopback) means the OS discards all packets arriving on any physical interface before they reach the process. It is NOT a firewall issue — the firewall never even sees the packets.
- **Firewall comes second**: opening the firewall port has no effect if the server is still bound to loopback. Fix the binding first.
- **HTTPS not required**: Claude Code and FastMCP both support plain HTTP for MCP connections on a private network. HTTPS with a self-signed cert adds complexity with no security benefit on a trusted LAN.
- **`.mcp.json` is per-developer**: it contains machine-specific URLs and should never be committed to the repo. Add it to `.gitignore` and use `git rm --cached .mcp.json` to untrack it if already committed.

______________________________________________________________________

## Use Cases

### When to Apply This Knowledge

- ✅ **Use when**: The MCP server runs on a dedicated or shared server, not the developer's own machine
- ✅ **Use when**: Multiple developers share one centrally-managed knowledge index
- ✅ **Use when**: `http://servername:port/ui` times out despite the server appearing healthy on the server itself

### When NOT to Apply This Knowledge

- ❌ **Don't use when**: Each developer runs the MCP server locally — keep the default `127.0.0.1` binding in that case (no exposure needed)

______________________________________________________________________

## Related Knowledge

- `FASTMCP_BACKGROUND_INDEX_STARTUP_PATTERN.md` — startup flow and background indexing
- `knowledge-mcp-server/server.py` — `_HOST`/`_PORT` configuration at top of file
- `knowledge-mcp-server/install.ps1` — automated firewall rule creation

______________________________________________________________________

## Version History

| Date       | Version | Changes                                                 | Author      |
| ---------- | ------- | ------------------------------------------------------- | ----------- |
| 2026-06-01 | 1.0     | Initial creation from betzagbcdev04 remote access setup | Filip Morić |
