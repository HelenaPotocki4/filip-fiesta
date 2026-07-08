# Using the Knowledge MCP Server in Your Own Project

This guide walks you through extracting the `knowledge-mcp-server/` from the New-Project-Template and dropping it into **any repository** — no dependency on the rest of the template.

---

## What You Get

A self-contained local MCP server that:
- Indexes your project's Markdown documentation into a hybrid FTS5 + semantic search database
- Exposes 10 built-in MCP tools to Claude Code, VS Code Copilot, and any MCP-capable AI client
- Includes a web dashboard at `http://localhost:9130/ui` for testing and configuration
- Live-reindexes when you edit docs (watchdog)
- Optionally uses Ollama to expand search queries for better recall

---

## Prerequisites

- **Python 3.10 or higher**
- **Git** (to clone/have your repo)
- Your project's documentation in Markdown files (any folder structure works)

---

## Step 1 — Copy the Folder

Copy the entire `knowledge-mcp-server/` folder into your repository root:

```
my-project/
├── knowledge-mcp-server/   ← paste here
│   ├── server.py
│   ├── indexer.py
│   ├── embedder.py
│   ├── setup_wizard.py
│   ├── pyproject.toml
│   ├── config.json
│   ├── start.ps1 / start.sh
│   ├── stop.ps1
│   ├── install.ps1
│   └── ui.html
├── docs/                   ← your documentation lives here
└── ...
```

**Do NOT copy these** — they are local runtime files, not source:

| File/Folder | Why to skip |
|-------------|-------------|
| `.venv/` | Virtual environment — rebuild locally |
| `knowledge.db` | Generated index — rebuilt on first run |
| `knowledge.db-shm`, `knowledge.db-wal` | SQLite WAL files — generated at runtime |
| `logs/` | Runtime logs |
| `__pycache__/` | Bytecode cache |
| `.env` | Contains your local settings (host, port, password) |

Add these to your `.gitignore` inside `knowledge-mcp-server/`:

```
.venv/
knowledge.db
knowledge.db-shm
knowledge.db-wal
logs/
__pycache__/
.env
*.egg-info/
```

---

## Step 2 — Point It at Your Docs

Edit `knowledge-mcp-server/config.json` to match your project's folder structure.

All paths are **relative to your repository root** (i.e. the folder containing `knowledge-mcp-server/`).

```json
{
  "_comment": "Paths are relative to the repository root.",
  "articles_dir": "docs/articles",
  "index_md": "docs/articles/INDEX.md",
  "guide_dirs": [
    "docs/guides",
    "docs/reference"
  ],
  "instruction_dir": ".github",
  "instruction_globs": [
    "HOW_TO_*.md",
    "SETUP.md"
  ],
  "enable_watch": true,
  "fts_only": false
}
```

### What each field means

| Field | What gets indexed | Notes |
|-------|------------------|-------|
| `articles_dir` | Recursive crawl of `*.md` files; doc types auto-detected from filenames and INDEX.md categories | If you don't have an `INDEX.md`, leave `index_md` blank or point it at a file that doesn't exist — the indexer falls back to filename-based type detection |
| `guide_dirs` | Non-recursive scan of `*.md` files in each listed directory; stored as type `guide` | Add as many as you need |
| `instruction_dir` | Directory scanned for instruction files (HOW_TO guides, setup docs) | Usually `.github/` or `docs/` |
| `instruction_globs` | Filename patterns inside `instruction_dir` to index as type `instruction` | Supports `*` wildcard |
| `enable_watch` | `true` = live re-index on file edits; `false` = only on server restart | Set `false` on low-spec machines |
| `fts_only` | `true` = skip embedding model, keyword search only | Set `true` if you don't have ~3 GB RAM for the embedding model |

### My docs aren't in `docs/articles/`

That's fine. Point `articles_dir` at whichever folder contains your main Markdown files. For example:

```json
"articles_dir": "wiki",
"guide_dirs": ["docs"],
"instruction_dir": ".github"
```

The indexer will recursively crawl `wiki/` and non-recursively scan `docs/`.

### I don't have separate article/guide folders

Set all your docs as one `articles_dir`:

```json
"articles_dir": "docs",
"guide_dirs": [],
"instruction_dir": ".github",
"instruction_globs": []
```

---

## Step 3 — Run the Setup Wizard

The wizard configures the server for your machine and generates `.env`:

```powershell
cd knowledge-mcp-server
python setup_wizard.py
```

The wizard asks:
1. **Port** — default `9130`; change if that port is taken
2. **Host** — default `127.0.0.1` (local only); use `0.0.0.0` for LAN access
3. **Settings password** — **change this from the default before sharing the server** (see Security below)
4. **Windows Task Scheduler** — optional; registers the server to start on login

After the wizard completes, it creates `.env` and updates `config.json` with machine-specific settings.

**Validate without making changes:**

```powershell
python setup_wizard.py --check
```

---

## Step 4 — Install Dependencies

```powershell
cd knowledge-mcp-server
.\install.ps1        # Windows
# or:
pip install -e .     # any platform
```

This creates a `.venv` and installs all Python dependencies. Only needed once.

---

## Step 5 — Start the Server

```powershell
.\start.ps1          # Windows
# or:
./start.sh           # Linux / macOS
```

On first run, the server builds the full index — this can take a few minutes if you have many documents and the embedding model needs to download (~33 MB, cached after first run).

Open the dashboard to verify everything is working:

```
http://localhost:9130/ui
```

Check the **Status** tab — you should see your document count, chunk count, and "Watcher: active".

---

## Step 6 — Register with Your AI Client

### Claude Code (`.mcp.json` at repo root)

The setup wizard does this automatically. To do it manually, add to `.mcp.json`:

```json
{
  "mcpServers": {
    "knowledge": {
      "type": "http",
      "url": "http://127.0.0.1:9130/mcp"
    }
  }
}
```

Restart Claude Code after starting the server for the tools to appear.

### VS Code (GitHub Copilot)

Add to your VS Code `settings.json` (User or Workspace):

```json
"github.copilot.mcp.servers": {
  "knowledge": {
    "type": "http",
    "url": "http://127.0.0.1:9130/mcp"
  }
}
```

### GitHub Copilot CLI

Add to `~/.copilot/mcp-config.json`:

```json
{
  "servers": {
    "knowledge": {
      "type": "http",
      "url": "http://127.0.0.1:9130/mcp"
    }
  }
}
```

Reload the CLI after adding the entry.

---

## Security — Change the Settings Password

The dashboard's Settings tab is protected by a password that must be set **before you share access to the server**. The default password in `.env.example` is `changeme`.

To change it:

1. Open `knowledge-mcp-server/.env` (created by the setup wizard)
2. Set `KNOWLEDGE_SETTINGS_PASSWORD=your-strong-password`
3. Restart the server

Alternatively, the setup wizard will prompt you for a password during initial setup.

> **LAN/shared deployments**: If you set `host = 0.0.0.0` to allow LAN access, anyone on your network can reach the dashboard. Always set a strong password in this case.

---

## The 10 MCP Tools

Once registered, your AI client can call:

| Tool | What it does |
|------|-------------|
| `search_knowledge(query)` | Hybrid FTS5+semantic search across all indexed docs |
| `get_answer(question)` | Hybrid search + Ollama answer synthesis; falls back to excerpts offline |
| `get_pattern(topic)` | Retrieve a full pattern document by topic keyword |
| `get_teachable_moment(N)` | Fetch a Teachable Moment by number |
| `get_instruction(name)` | Fetch a HOW_TO guide by partial title |
| `list_instructions()` | List all indexed instruction files |
| `get_related_articles(filepath_or_title)` | Up to 5 articles related to a given document by semantic similarity |
| `add_note(title, content, doc_type, tags)` | Index a new note or finding directly into the KB mid-session |
| `get_recent_articles(limit)` | List the most recently added articles, newest first |
| `propose_article(filename, content_base64)` | Submit a new `.md` article for admin review — no admin auth required; nothing is indexed until confirmed via the Staging tab |

`get_pattern` and `get_teachable_moment` work best when your docs follow the naming conventions (files prefixed `TM_N_` for Teachable Moments, or categorized in INDEX.md as "Patterns"). If your docs don't follow these conventions, use `search_knowledge` — it finds content regardless of filename or category.

---

## Optional: Query Expansion with Ollama

If you have [Ollama](https://ollama.com) running locally with a model pulled, you can enable Query Expansion in Settings → Ollama:

1. Enter your Ollama host (default `http://localhost:11434`)
2. Select a model from the dropdown (e.g. `llama3.2`, `mistral`)
3. Click **Enable** next to "Query Expansion"

When enabled, each search query is rewritten into 2 alternative phrasings before the FTS5 step, improving recall when your query vocabulary differs from the docs.

**Practical tip**: Smaller/general models (3B–7B) tend to produce verbose rephrasing rather than domain-specific synonyms. Results vary by model and corpus. Try a few queries in the dashboard before deciding whether it helps for your project.

---

## Optional: Topic Cards (Advanced)

Topic Cards let you create domain-scoped MCP tools that search only a subset of your documentation. For example, a `search_python_patterns` tool that only searches files tagged `python`.

To create a card:

1. Open the dashboard → Settings tab → unlock
2. Scroll to "Topic Cards" → click "Add Card"
3. Fill in the tool name, description, and optional filters (doc types, tags, path prefix)

Cards register new MCP tools automatically (triggers a server restart). Your AI client picks them up after the restart completes (~3 s).

This is optional. The built-in `search_knowledge` searches everything — cards are useful when you want the AI to pick the right narrowed search automatically based on context.

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Port 9130 already in use | Change `KNOWLEDGE_PORT` in `.env` and update `.mcp.json` |
| Dashboard shows 0 documents | Check `config.json` paths are correct relative to repo root; delete `knowledge.db` and restart |
| Embedding model OOM | Set `"fts_only": true` in `config.json` — keyword search still works |
| MCP tools not appearing in Claude Code | Restart Claude Code after starting the server; check `.mcp.json` exists at repo root |
| Watchdog not picking up edits | Check `"enable_watch": true` in `config.json`; also check the Status tab watcher state |
| Server crashes on start | Check `logs/` for the error; most common cause is a missing Python dependency — re-run `install.ps1` |

---

## Related

- `knowledge-mcp-server/README.md` — developer reference (architecture, schema, endpoints)
- `knowledge-mcp-server/CHANGELOG.md` — version history
- `knowledge-mcp-server/setup_wizard.py --help` — wizard options
