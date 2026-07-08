# Knowledge MCP Server

> **Make your project's documentation searchable by AI. In minutes.**

---

## What Is It?

The **Knowledge MCP Server** is a self-contained, local MCP server that turns **any project's Markdown documentation into an instantly searchable knowledge base** for AI coding assistants.

Copy one folder. Point it at your docs. Run the setup wizard. Your AI assistant — Claude Code, GitHub Copilot, or any MCP-capable client — now has full, grounded access to everything written down in your project, searchable in natural language, in milliseconds.

**No cloud. No subscription. No data leaving your machine.**

---

## The Core Idea

Every project accumulates knowledge: patterns, conventions, architecture decisions, how-to guides, lessons learned. That knowledge lives in Markdown files. But AI assistants don't read your docs — they hallucinate based on general training data.

This server bridges that gap. It indexes your docs into a hybrid search engine and exposes them as MCP tools. Now when your AI assistant needs to know "how do we do X in this project?", it asks the server — and gets a real answer from your actual documentation.

---

## Who Is It For?

| Scenario | What you get |
|----------|-------------|
| Any team with Markdown docs | AI answers grounded in *your* conventions, not generic internet knowledge |
| A developer joining a new codebase | "How do we do X here?" gets answered from your actual docs in seconds |
| A team maintaining a living knowledge base | Every editor, every AI session, always sees the latest version |
| Any language, any framework | Language-agnostic — it indexes whatever Markdown you have |

**Ollama is optional.** The server works great without it. Ollama only adds query expansion to improve recall when your wording doesn't match the docs' exact phrasing.

---

## A Concrete Example

**Without the server** — your AI assistant writes generic code that doesn't match your project:
> "I don't have access to your project's conventions. Here's a general pattern…"

**With the server** — your AI assistant searches your docs first:
```
search_knowledge("error handling pattern for external API calls")
```
> **Result in 180 ms:** `docs/patterns/ERROR_HANDLING.md › External Calls › Pattern 3`  
> Full section text, code examples, and context — from *your* documentation.

---

## Why Use It?

**🔍 Find things you forgot you documented.**  
Hybrid FTS5 + semantic search surfaces the right article even when you don't remember the exact title or phrasing.

**⚡ Zero latency. Zero cost per query.**  
Results in 50–300 ms. No round-trip to a remote API, no rate limits, no per-token cost.

**🔄 Always current.**  
Edit a Markdown file — the index re-syncs automatically within a few seconds. Your AI sees the change before you finish saving.

**🔒 Fully local and private.**  
Your documentation never leaves your machine. No cloud service, no telemetry. Admin-only tabs (Settings, Logs, Upload, Changelog) are protected by a configurable password so shared or team deployments stay secure.

**📦 Works in any project.**  
Copy one folder. Configure scan paths. Done. There is no dependency on any specific template, framework, or documentation structure.

---

## Use in Your Own Project — Right Now

This server is **completely self-contained**. It works in any repository that has Markdown documentation.

```
your-project/
├── knowledge-mcp-server/   ← copy this one folder
│   ├── server.py
│   ├── indexer.py
│   ├── embedder.py
│   ├── setup_wizard.py
│   ├── start.ps1 / start.sh
│   └── ui.html
├── docs/                   ← your existing docs, untouched
└── ...
```

Then:
```powershell
cd knowledge-mcp-server
python setup_wizard.py      # configure scan paths, register .mcp.json
.\start.ps1                 # start the server
```

The wizard auto-detects your repo root, asks which folders to scan, writes `.env` and `config.json`, and registers the MCP endpoint in `.mcp.json` so Claude Code picks it up on next start.

→ See **`STANDALONE_SETUP.md`** (in this folder) for the full step-by-step extraction guide.

---

## The MCP Tools

Once running, your AI assistant has these tools available:

| Tool | What it does | Example |
|------|-------------|---------|
| `search_knowledge(query)` | Hybrid FTS5 + dense + sparse search across all your indexed docs; returns top results plus adjacent context from the top article | `search_knowledge("commit rollback email send")` |
| `get_answer(question)` | Search the KB and synthesize a direct answer via Ollama; falls back to excerpts when Ollama is offline | `get_answer("how should I handle auth errors?")` |
| `get_pattern(topic)` | Full content of a pattern or best-practice article | `get_pattern("error collection")` |
| `get_teachable_moment(n)` | A specific numbered lesson by index | `get_teachable_moment(18)` |
| `get_instruction(name)` | A how-to guide by partial title or filename | `get_instruction("repository setup")` |
| `list_instructions()` | Browse all indexed guides and instruction files | `list_instructions()` |
| `get_related_articles(filepath_or_title)` | Find up to 5 articles related to a given document by semantic similarity | `get_related_articles("docs/articles/AL_ERROR_HANDLING.md")` |
| `add_note(title, content, doc_type, tags)` | Index a new note or finding directly into the KB without opening the dashboard | `add_note("My Finding", "...", "Knowledge", "")` |
| `get_recent_articles(limit)` | List the most recently added articles, newest first (limit 1–50) | `get_recent_articles(10)` |
| `propose_article(filename, content_base64)` | Submit a new `.md` article for admin review — no admin auth required, so any MCP-connected agent (even one with no filesystem access to this repo) can propose content. Nothing is indexed or searchable until a human admin reviews and confirms it via the **Staging** tab. | `propose_article("my_finding.md", "<base64 markdown>")` |

Tool names, descriptions, and which tools are enabled can all be customized from **Settings → Built-in Tools**.

---

## Topic Cards — Extra Tools with No Code

Topic Cards let you create additional MCP tools scoped to specific document types, tags, or folder paths — entirely from the dashboard UI, without touching any code.

**Example:** Create a card called `search_architecture` scoped to `path_prefix=docs/architecture`. Now your AI automatically uses `search_architecture("service boundaries")` for architecture questions, getting more precise results than a generic search.

Cards are managed in **Settings → Topic Cards**.

---

## How It Works

1. **Indexer** crawls your configured scan paths, splits each Markdown file into heading-aware chunks, and builds a SQLite database with FTS5 keyword search and BGE-M3 dense + sparse embeddings.
2. **Server** exposes a FastMCP HTTP endpoint at `http://localhost:9130/mcp` — Claude Code and other MCP clients connect here.
3. **Search** runs a 3-leg hybrid query: FTS5 keyword (BM25) + dense vector (k-NN) + sparse vector (BGE-M3), fused by Reciprocal Rank Fusion. Top 10 results returned in 50–300 ms.
4. **Watchdog** monitors your doc folders for file changes and re-indexes automatically within a few seconds — no restart needed.

---

## AI Query Expansion (Optional, Ollama)

When a local Ollama model is running, two optional features become available:

**Query Expansion** (Settings → Ollama): the server rewrites each query into 2 alternative phrasings before searching, improving recall when your AI's phrasing differs from your docs' wording. Dashboard searches use **2-phase streaming** — base results appear immediately, expanded results replace them once Ollama responds. If expansion times out, base results stand.

**`get_answer` tool**: synthesizes a direct answer from the top 3 search results using the configured Ollama model, with source citations. Falls back to raw excerpts when Ollama is offline — so it always returns something useful.

---

## Dashboard

Open `http://localhost:9130/ui` while the server is running:

| Tab | Who can see it | What you'll find |
|-----|---------------|-----------------|
| **Status** | Everyone | Live health: doc count, chunk count, DB size, model state, uptime |
| **Search** | Everyone | Test queries interactively — same engine the MCP tools use |
| **Documents** | Everyone | Browse all indexed files by type; tag-cloud filtering; click to expand full content |
| **Quality** | Everyone | Article quality scores with a configurable pass/fail threshold; scan and auto-format below-threshold articles |
| **Analytics** | Everyone | Query frequency, top documents by hits (clickable), hit distribution, expansion history, per-tool breakdowns, coverage gap clustering, dead zone articles, date range filter, CSV export |
| **Article Feed** | Everyone | Recently added documents with doc type, tags, and date — click any card to open it |
| **Docs** | Everyone | Overview, Benefits, Readme, Manual, and Technical Changelog — switch between sections with the pills at the top |
| **Index** | Everyone | Embed index status per document (Done / Pending / In Progress / Failed) with bulk retry actions |
| **Staging** | Admin | Review articles proposed via the `propose_article` MCP tool — quality-grade preview, inline edit, and a Confirm → Move to KB action that indexes them |
| **Settings** | Admin | Scan paths, chunk size, Ollama, built-in tools, Topic Cards, similarity thresholds, staleness config, staging folder, Deep Reset |
| **Setup** | Everyone | One-time configuration wizard |
| **Logs** | Admin | Live server log tail with level filters |
| **Upload** | Admin | Upload `.md`, `.pdf`, or `.docx` files directly into the index |
| **🔒 Admin** | Everyone | Password gate — unlock admin-only tabs with your configured password |

---

## Quick Start

**1. Install**
```powershell
cd knowledge-mcp-server
.\install.ps1
```

**2. Configure** (first time only)
```powershell
python setup_wizard.py
```
The wizard sets your scan paths, registers `.mcp.json`, and optionally creates a Windows startup task.

**3. Start**
```powershell
.\start.ps1
```
First run indexes your docs and downloads the embedding model (~33 MB, cached). Subsequent starts take < 1 second if nothing changed.

**4. Verify in your AI assistant**
```
search_knowledge("any topic from your docs")
```

---

## Requirements

- Python 3.10 or higher
- Your documentation in Markdown files (any folder structure)
- ~100 MB disk for the embedding model cache (one-time download)
- Ollama (optional — only needed for query expansion and `get_answer` synthesis)

---

→ **Ready to extract this into your own project?** See **`STANDALONE_SETUP.md`** in this folder for the full step-by-step extraction guide.  
→ **Need full setup and troubleshooting details?** Open the **Manual** tab in the dashboard.

---

*Knowledge MCP Server · Local · Private · Works in any project*

