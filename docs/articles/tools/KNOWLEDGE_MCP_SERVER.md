# Knowledge MCP Server — Complete Reference

**Doc Type**: Guide
**Tags**: Knowledge MCP, search_knowledge, get_pattern, get_teachable_moment, get_instruction, FTS5, semantic search, hybrid search, session startup
**Date Added**: 2026-06-14

______________________________________________________________________

The Knowledge MCP Server indexes the repository's knowledge base and exposes it as
5 queryable MCP tools. It is the **primary way to search project knowledge** — faster
than reading files directly and understands natural language and code identifiers.

Server: `knowledge-mcp-server/` — local HTTP server on port 9130.

______________________________________________________________________

## Session startup (REQUIRED — load schemas before any call)

```text
ToolSearch("select:mcp__knowledge__search_knowledge,mcp__knowledge__get_pattern,mcp__knowledge__get_teachable_moment,mcp__knowledge__get_instruction,mcp__knowledge__list_instructions")
```

The server must be running before Claude Code starts (or restart Claude Code after
starting it). Start with `knowledge-mcp-server/start.ps1`.

______________________________________________________________________

## Tool reference

| Tool                      | When to use                                                     | Example                                              |
| ------------------------- | --------------------------------------------------------------- | ---------------------------------------------------- |
| `search_knowledge(query)` | Exploratory questions, unknown topic, natural-language symptoms | `search_knowledge("email fails after Codeunit.Run")` |
| `get_pattern("topic")`    | You know the topic name and want the full pattern doc           | `get_pattern("SetLoadFields")`                       |
| `get_teachable_moment(N)` | You know a specific TM number                                   | `get_teachable_moment(18)`                           |
| `get_instruction("name")` | HOW_TO guides by partial title                                  | `get_instruction("Add AL App")`                      |
| `list_instructions()`     | Browse all available HOW_TO and guide files                     | `list_instructions()`                                |

### Tool selection flowchart

```text
Do you know the article name?
├── Yes, it's a TM#      → get_teachable_moment(N)
├── Yes, it's a HOW_TO   → get_instruction("partial title")
├── Yes, it's a pattern  → get_pattern("topic keyword")
└── No / exploratory     → search_knowledge("describe the problem")
```

______________________________________________________________________

## When to use

**RULE: Search before you think.** Before forming any substantive response, you must be
able to state: "I checked the knowledge base and [found X / found nothing relevant]."
If you cannot state this — check now.

| Trigger                             | Call                                                |
| ----------------------------------- | --------------------------------------------------- |
| About to reason, plan, or implement | `search_knowledge("symptom or area")`               |
| About to implement a known pattern  | `get_pattern("topic")`                              |
| Need a HOW_TO guide                 | `get_instruction("title")` or `list_instructions()` |
| Know a specific TM number           | `get_teachable_moment(N)`                           |

**What this MCP is NOT for:**

- Finding code or symbols in the project source → use `Grep` / `Glob` / `Read`
- Confirming whether a function or variable exists → use `Grep`
- Getting a synthesised answer — it returns documents to read, not conclusions
- Discovering KB coverage via directory scan → use `search_knowledge("topic")`, not Grep/Glob on `docs/articles/`

______________________________________________________________________

## Writing effective queries

- Natural language: `"why does email not send after Codeunit.Run"`
- Identifiers: `"Email.Enqueue"`, `"SetLoadFields"`
- Describe the symptom, not the noun: `"commit rollback email"` beats `"email"`
- Exploratory phrases work: `"commit behavior"` — semantic fallback catches these

______________________________________________________________________

## Interpreting results

Results are a fused ranked table (Reciprocal Rank Fusion of FTS5 keyword + semantic):

- **Rank order is your signal** — rows 1–3 are high confidence, rows 7–10 are lower
- **Section column** shows which heading inside the document matched — navigate directly there
- Results are **pointers to documents** — open and read the top 1–2 hits before concluding

______________________________________________________________________

## Fallback (server not running)

If the Knowledge MCP server is offline, agents cannot call `search_knowledge`. Fallback:

1. `docs/CONTENT_MAP.md` — topic-organized navigation hub; navigate to the relevant article link
1. Open the article directly (Read tool) — the article contains its own ToolSearch load line
1. `docs/articles/INDEX.md` — full flat catalog for browsing
1. Grep/Glob for specific filenames as last resort

This file contains the Knowledge MCP's own ToolSearch load line (top of this article)
so agents can load the schemas via the offline fallback path.

______________________________________________________________________

## Registration in `.mcp.json`

```json
"knowledge": {
  "type": "http",
  "url": "http://127.0.0.1:9130/mcp"
}
```

______________________________________________________________________

## Startup Protocol (health check)

On session initialization, call all 5 tools to confirm the server is healthy:

```text
search_knowledge("error handling")          → expect ≥1 result
get_pattern("error collection")             → expect a pattern document
get_teachable_moment(1)                     → expect TM #1 content
get_instruction("repository setup")         → expect the setup guide
list_instructions()                         → expect 90+ files listed
```

If any tool returns an error or no results when results are expected:

- Server not running → user starts it with `knowledge-mcp-server/start.ps1`
- Claude Code needs restart to re-register the HTTP MCP connection
- A code bug in the server (not a process issue)

______________________________________________________________________

## Server Operation Scripts

### In-repo scripts (always up to date, run from terminal)

| Script                             | Purpose                                                                      |
| ---------------------------------- | ---------------------------------------------------------------------------- |
| `knowledge-mcp-server/start.ps1`   | Start the server; detects success (port opens) or failure (process exits)    |
| `knowledge-mcp-server/stop.ps1`    | Stop the server; self-elevates, kills both parent and child Python processes |
| `knowledge-mcp-server/install.ps1` | One-time setup: create venv and install dependencies                         |

### Convenience scripts (placed next to Start-Serena.ps1 for quick access)

| Script                   | Purpose                                                     |
| ------------------------ | ----------------------------------------------------------- |
| `Start-KnowledgeMCP.ps1` | Right-click runnable; same logic as start.ps1               |
| `Stop-KnowledgeMCP.ps1`  | Right-click runnable; same logic as stop.ps1, self-elevates |

**To create the convenience scripts**: copy them from `knowledge-mcp-server/` to wherever you keep `Start-Serena.ps1`, then update the `$knowledgeDir` path inside.

### How start detection works

The start script polls every 3 seconds for two conditions:

- **Port 9130 starts listening** → server is ready
- **Python process has exited** → startup failed (check the terminal/logs)

This handles the first run correctly — building the full index for 150+ documents can take several minutes depending on whether the embedding model loads (requires ~3 GB free RAM).

### How stop works

The server runs as two Python processes (a parent + a uvicorn worker child that owns port 9130). The stop script:

1. Finds the port-9130 owner (the child)
1. Walks up to its Python parent
1. Kills both with `Stop-Process -Force`
1. Self-elevates via UAC if the server was started from an Admin terminal

### Configuring what gets indexed (`config.json`)

`knowledge-mcp-server/config.json` controls which directories are scanned. All paths are relative to the repository root:

```json
{
  "articles_dir":       "docs/articles",
  "index_md":           "docs/articles/INDEX.md",
  "guide_dirs":         ["docs/domains", "docs/languages", "docs/development"],
  "instruction_dir":    ".github",
  "instruction_globs":  ["HOW_TO_*.md", "REPOSITORY_SETUP.md", "QUICK_START*.md"]
}
```

Edit this file to adapt the server to a different project layout. The indexer falls back to these same defaults if `config.json` is missing.

### Other operations

| Task                 | How                                                                             |
| -------------------- | ------------------------------------------------------------------------------- |
| Check if running     | `Get-NetTCPConnection -LocalPort 9130 -State Listen`                            |
| Force full re-index  | Delete `knowledge-mcp-server/knowledge.db` then restart                         |
| Live re-index        | Edit any `.md` file under `docs/` — watchdog picks it up within 2 s             |
| Change indexed paths | Edit `knowledge-mcp-server/config.json`, then delete `knowledge.db` and restart |

**Note on semantic search**: The embedding model (BAAI/bge-small-en-v1.5, ~33 MB ONNX) requires ~3 GB RAM on first load. If OOM occurs, the server falls back to FTS5+keyword search — all 5 tools still work.

______________________________________________________________________

**Related**: `docs/CONTENT_MAP.md` · `docs/articles/INDEX.md`
**Server source**: `knowledge-mcp-server/`
**Start script**: `knowledge-mcp-server/start.ps1`
