# New-Project-Template — Project Overview

## Purpose
A **GitHub repository template** that includes a **local Knowledge MCP server** (`knowledge-mcp-server/`). The MCP server indexes Markdown knowledge-base articles and exposes them to AI assistants (Claude Code, Copilot CLI) via the Model Context Protocol (MCP). It provides hybrid search (FTS5 + semantic/embedding), a web dashboard UI, query expansion via Ollama, topic cards, and analytics.

## Key Directories
- `knowledge-mcp-server/` — the main Python FastMCP server (the active codebase)
  - `server.py` — ~2800-line monolithic FastMCP server (all routes, MCP tools, analytics)
  - `indexer.py` — Markdown indexer (builds SQLite FTS5 + embedding DB)
  - `embedder.py` — fastembed wrapper for semantic search
  - `ui.html` — single-page dashboard (vanilla JS, served by server.py)
  - `pyproject.toml` — version: 1.2.0, deps: mcp, fastembed, sqlite-vec, watchdog, ollama
  - `start.ps1` / `start.sh` — start the server on port 9130
  - `stop.ps1` — stop the server
  - `install.ps1` — set up .venv and install deps
  - `.env` — runtime config (HOST, PORT, SESSION_TOKEN, OLLAMA_HOST, OLLAMA_MODEL)
- `.github/` — Copilot instructions, agents, workflows, prompts
- `docs/` — knowledge-base articles, specs, domain guides, manuals
- `initialize/` — session initialization files (SESSION_MEMORY.md etc.)
- `SESSION_LOG.md` — project session log (AI memory across sessions)

## Active Branch
`feature/ollama-query-expansion` — v1.2.0 work in progress (parallel search + configurable Ollama timeout)

## Runtime
- Server runs on `http://localhost:9130`
- MCP endpoint: `http://localhost:9130/mcp`
- Dashboard: `http://localhost:9130/ui`
- Knowledge MCP key in Copilot CLI: `knowledge`
- Serena key in Copilot CLI: `serena-template` (port 9128)
