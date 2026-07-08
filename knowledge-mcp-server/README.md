# Knowledge MCP Server

Local MCP server that indexes your repository's knowledge base and exposes it as 10 built-in tools to AI agents (Claude Code, GitHub Copilot, etc.), plus any domain-scoped Topic Card tools your project has defined.

## What It Is

The Knowledge MCP Server crawls configurable scan paths (default: `docs/articles`, `docs/domains`, `docs/languages`, `docs/development`, `docs/reference` — managed via the Settings tab), splits each file into heading-aware chunks, builds a hybrid searchable index, and runs as an HTTP server on port 9130. Claude Code and other MCP clients can call 10 tools to query patterns, instructions, teachable moments, and documentation — and to contribute new knowledge back — without leaving your editor.

## Architecture

| File | Responsibility |
|------|---------------|
| `indexer.py` | Crawls configured scan paths (default: `docs/` subtrees), splits each file into heading-aware chunks, builds SQLite FTS5 + sqlite-vec index, runs incrementally on startup |
| `server.py` | FastMCP HTTP server on port 9130; 10 built-in tools + dynamic Topic Card tools; watchdog for live re-index |
| `embedder.py` | BGE-M3 dense + sparse embeddings (BAAI/bge-m3 via FlagEmbedding; cached after first download) |

**Database layout (SQLite `knowledge.db`):**

| Table | Contents |
|-------|----------|
| `documents` | One row per source file — filepath, full content, doc_type, tags, title, sha256, verified_date |
| `chunks` | One row per heading section — ordinal, heading_path, chunk_text |
| `chunks_fts` | FTS5 virtual table mirroring `chunks` (keyword search) |
| `chunks_vec` | sqlite-vec virtual table with BGE-M3 dense embeddings per chunk (k-NN search) |
| `chunks_sparse_index` | BGE-M3 sparse token weights per chunk (SPLADE-style sparse retrieval) |
| `docs_fts` | FTS5 virtual table on `documents(title, tags)` — title/tag boost in search |
| `index_skipped` | Files excluded from indexing (duplicate content, explicit skip rules) |
| `embed_queue` | Background embedding queue — tracks pending/running/failed embed jobs |
| `topic_cards` | User-defined domain-scoped MCP tools with filters and when_to_use descriptions |
| `format_issues` | Per-document quality check results (score, issue list, last scanned) |
| `doc_hits` | Analytics: per-document hit counts with filepath for stable re-linking |
| `query_log` | Analytics: per-query log (query text, result count, timestamp) |
| `meta` | Key-value config store: embedding model identity, scan_paths, index_config, thresholds |

## The Tools

| Tool | Description | Example |
|------|-------------|---------|
| `search_knowledge(query)` | 3-leg hybrid search (FTS5 + dense + sparse), fused by RRF | `search_knowledge("how does email work in transactions")` |
| `get_answer(question)` | Hybrid search + Ollama answer synthesis; falls back to excerpts offline | `get_answer("when should I use CommitBehavior?")` |
| `get_teachable_moment(tm_number)` | Fetch a specific Teachable Moment by number | `get_teachable_moment(1)` |
| `get_pattern(topic)` | Retrieve a coding pattern or best practice (full document) | `get_pattern("error collection")` |
| `get_instruction(name)` | Fetch a how-to guide by title or filename (full document) | `get_instruction("repository setup")` |
| `list_instructions()` | List all available instruction and guide files | `list_instructions()` |
| `get_related_articles(filepath_or_title)` | Up to 5 articles related to a given document by semantic similarity | `get_related_articles("docs/articles/AL_ERROR_HANDLING.md")` |
| `add_note(title, content, doc_type, tags)` | Index a new note or finding directly into the KB mid-session | `add_note("My Finding", "...", "Knowledge", "")` |
| `get_recent_articles(limit)` | List the most recently added articles, newest first (limit 1–50) | `get_recent_articles(10)` |
| `propose_article(filename, content_base64)` | Submit a new `.md` article for admin review — no admin auth required; nothing is indexed until confirmed via the **Staging** tab | `propose_article("finding.md", "<base64 markdown>")` |

## Search Strategy

**3-leg hybrid search with RRF:**

1. **FTS5 keyword leg** — searches `chunks_fts` (heading_path + chunk_text) using Porter stemmer; returns top 30 chunks by BM25 rank; title/tag hits from `docs_fts` receive a score boost
2. **Dense vector leg** — embeds the query with BGE-M3, runs k-NN against `chunks_vec`; returns top 30 chunks by distance
3. **Sparse vector leg** — BGE-M3 sparse weights scored via CASE WHEN SQL; returns top 30 chunks by sparse score
4. **Reciprocal Rank Fusion** — fuses all three ranked lists: `score += 1/(60 + rank)`; returns top 10 by fused score
5. **LIKE fallback** — substring match on title, tags, content (only when all three legs return nothing)

Results include the **Section** column (`heading_path`) showing exactly where in the document each match was found — e.g. `AL Language: Codeunit.Run() > ✅ Solution Patterns > Pattern 3: CommitBehavior Attribute`.

`get_pattern` and `get_instruction` return **full document content** (not chunks) for complete context.

## Query Expansion (Optional)

When enabled in Settings → Ollama, the server uses the configured Ollama model to rewrite each search query into 2 alternative phrasings before the FTS5 step. This improves recall when your terminology differs from the docs.

**Example**: `"asyncio event loop"` might also search `"Python async loop runtime"` and `"coroutine scheduler thread"`, surfacing documents that use different but equivalent terms.

### Dashboard (2-phase streaming)

Dashboard searches use `POST /search/stream` (NDJSON):

1. **Phase 1** (~50–300 ms) — base FTS5+semantic results are returned immediately and rendered.
2. **Expanding…** — a ⟳ spinner appears below the results while Ollama rewrites the query.
3. **Phase 2** (once Ollama responds) — if the expanded set improves recall, results are replaced in-place and a footer shows `Query expanded (Xms): "variant 1" · "variant 2"`.

If expansion times out, fails, or doesn't improve recall, phase 1 results stand and the spinner is removed silently.

Dashboard expansion timeout: configurable 0.5–180 s (Settings → Ollama → "Dashboard timeout"). Default 3 s.

### MCP tool (`search_knowledge`)

MCP calls are synchronous (single response). The MCP tool:

- Uses a **separate, shorter timeout** (`_MCP_EXPANSION_TIMEOUT`, default 3 s, max 10 s). Configurable via Settings → Ollama → "MCP timeout".
- **Smart early return**: if the base search already returns ≥ 3 results, expansion is skipped immediately (~200 ms total). Expansion only runs when the base result set is small (< 3 results), when it's most likely to provide meaningful uplift.
- Returns an expansion footer appended to the result text: `_Query expanded (Xms): "variant 1" · "variant 2"_`.

### Timeouts at a glance

| Context | Timeout | Max | Where to change |
|---------|---------|-----|-----------------|
| Dashboard | 2 s (default) | 180 s | Settings → Ollama → "Dashboard timeout" |
| MCP tool | 3 s (default) | 10 s | Settings → Ollama → "MCP timeout" |

Both timeouts are stored in the `meta` table and take effect immediately without restart.

## Indexing

**Incremental by default.** On startup, each file's SHA256 hash is compared to the stored value:
- **New file** → chunk + embed + insert
- **Changed file** → delete old chunks + re-chunk + re-embed
- **Deleted file** → delete document (cascades to chunks)
- **Unchanged** → skip (typical restart: ~0.2 s total)

First run after install triggers a full rebuild (embedding time depends on document count and hardware).

**Live re-index (watchdog).** Edits to any `.md` file under `docs/` or `.github/` are picked up automatically within a few seconds without restarting the server.

## First-Run Setup (New Machine)

Run the interactive setup wizard to generate `.env`, update `config.json`, and optionally register a Windows startup task:

```powershell
cd knowledge-mcp-server
python setup_wizard.py
```

The wizard:
- Auto-detects the repo root by walking up to `.git`
- Prompts for port, host, model TTL, watcher, FTS-only mode
- Writes `.env` and merges settings into `config.json`
- Registers the server in `.mcp.json` for Claude Code
- Optionally registers a Windows Task Scheduler entry so the server starts on login

**Validate without making changes:**
```powershell
python setup_wizard.py --check
```

**Remove everything (task + config):**
```powershell
python setup_wizard.py --unregister
```

Then install dependencies (only needed once):

```powershell
.\install.ps1
```

## Setup (Quick)

```powershell
cd knowledge-mcp-server
pip install -e .
```

Or let `start.ps1` handle it (it runs `pip install -e .` on every launch):

```powershell
.\start.ps1
```

First run downloads the BGE-M3 embedding model (cached to the FlagEmbedding model cache directory).

## Dashboard

While the server is running, open the built-in dashboard in any browser:

```
http://localhost:9130/ui
```

The dashboard has tabs for all users and additional admin-only tabs unlocked with a password:

| Tab | Who can see it | What it shows |
|-----|---------------|---------------|
| **Status** | Everyone | Doc count, chunk count, DB size, model loaded/unloaded, watcher state, last build time. Auto-refreshes every 30 s. |
| **Search** | Everyone | Test hybrid search queries live (same 3-leg engine the MCP tools use). |
| **Documents** | Everyone | Browse all indexed documents filtered by type. Tag-cloud filtering. Click a card to expand full content. Skipped files table (admin). |
| **Quality** | Everyone | Article quality scores (0–100) with a configurable pass/fail threshold. Scan All / Scan Below Threshold / Smart Reformat All for admins. Suggest Tags helper for under-tagged articles. |
| **Analytics** | Everyone | Query frequency, top documents by hits (clickable), hit distribution over time, per-tool hit/miss breakdowns, coverage-gap clustering, dead-zone articles, date-range filter, CSV export. Copy-to-upload shortcut on failed queries. |
| **Article Feed** | Everyone | Recently added documents with doc type, tags, and date. Click any card to open the document. |
| **Docs** | Everyone | Overview, Benefits, Readme, Manual, and Technical Changelog in one tab — switch between sections using the pills at the top. |
| **Index** | Everyone | Per-document embed status (Done / Pending / In Progress / Failed). Process All / Process Failed bulk actions (admin). |
| **Staging** | Admin | Review articles submitted via the `propose_article` MCP tool — quality-grade preview, inline edit, and a Confirm → Move to KB action. |
| **Settings** | Admin | Scan paths, skip filenames, excluded dirs, chunk sizing, Ollama, built-in tools, Topic Cards, similarity thresholds, article staleness, staging folder, Danger Zone (content reset / factory reset). |
| **Setup** | Everyone | One-time configuration wizard. |
| **Logs** | Admin | Live server log tail with level filters. |
| **Upload** | Admin | Upload `.md`, `.pdf`, or `.docx` files directly into the index. Ollama pre-fills doc_type on file select. |
| **🔒 Admin** | Everyone | Password gate — enter your configured admin password to unlock admin-only tabs. |

## Starting the Server

```powershell
.\start.ps1
```

Expected startup output (first run after upgrade):
```
Repo root : C:\path\to\New-Project-Template
Endpoint  : http://127.0.0.1:9130/mcp
Dashboard : http://127.0.0.1:9130/ui
Building knowledge index...
  Old schema detected — dropping and rebuilding with new chunked schema...
  165 file(s) updated, 0 deleted, 2644 chunks inserted.
  Generating embeddings for 2644 chunks...
  Embeddings stored.
Watching C:\..\.github for changes...
Starting Knowledge MCP Server...
```

Subsequent startups (no changes):
```
Building knowledge index...
  0 files changed.
Watching C:\..\.github for changes...
Starting Knowledge MCP Server...
```

## MCP Configuration

The server is pre-registered in `.mcp.json` at the repo root:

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

Restart your IDE/client after starting the server.

## Environment Configuration (Optional)

Create `.env` to override defaults:

```
KNOWLEDGE_REPO_ROOT=C:\path\to\New-Project-Template
KNOWLEDGE_HOST=127.0.0.1
KNOWLEDGE_PORT=9130
```

## Development Notes

- **Re-index after knowledge updates:** Watchdog handles this automatically while server is running. If the server is stopped, restart it — incremental sync picks up changes in <1 s.
- **Port:** Defaults to 9130, configurable via `KNOWLEDGE_PORT` env var
- **Database:** SQLite at `knowledge.db` (incremental updates; deleted only on schema migration)
- **Schema migration:** If the old schema is detected on startup (`docs_fts` present, `chunks` absent), all tables are dropped and rebuilt automatically — one-time cost
- **Max content per tool response:** 40,000 chars; larger files are truncated with a hint to use `search_knowledge()` for excerpts
- **Embedding model change:** Changing `MODEL_NAME` in `embedder.py` triggers automatic vec index rebuild on next startup (chunks are preserved; only embeddings are regenerated)

## Indexing Rules

**Default scan paths** (configurable via Settings tab → "Knowledge Scan Paths"):
- `docs/articles/**/*.md` — recursive, type auto-detected
- `docs/domains/*.md`, `docs/languages/*.md`, `docs/development/*.md` — non-recursive, typed as `guide`
- `docs/reference/**/*.md` — recursive, typed as `guide`
- `.github/HOW_TO_*.md`, `.github/REPOSITORY_SETUP.md`, `.github/QUICK_START*.md` — always indexed as `instruction`, not configurable

**Default exclusions** (configurable via Settings tab → "Index Filter & Chunk Config"):
- Skip filenames: `index.md`, `readme.md`, `_knowledge_template.md`
- Excluded directories: `archive/`, `cleanup-reports/`, `agents/`

**Default chunk settings** (configurable via Settings tab):
- Max chunk size: 2000 chars
- Chunk overlap: 200 chars

Teachable Moments are identified by `TM_#_` prefix in filename and stored with a `tm_number` for direct lookup.
Instructions are identified by `HOW_TO_` prefix or location in instruction directories.
Categories are inferred from `INDEX.md` sections (Patterns, Workarounds, Solutions, Best Practices, Bug Fixes, Other).

## Topic Cards

Topic Cards create domain-scoped MCP tools (`search_al_language`, `search_python_patterns`, etc.) from the Settings tab — no code changes needed. Each card registers a dedicated tool with two separate description fields:

- **Use for** (`when_to_use`) — the primary docstring the LLM sees when deciding which tool to call
- **Not for** (`when_not_to_use`, optional) — explicit negative guidance to prevent mis-routing

The tool description is composed as `{when_to_use}\n\nNot for: {when_not_to_use}` and exposed in the MCP manifest. The ✨ Suggest button generates draft text using the configured Ollama model.

**Creating a card on an empty database:** Cards can be created at any time. Both UI filters (Doc Types, Path Prefix) are optional. Add filters after you know which types or paths the card should narrow to.

> **Note on Tags filter:** The `filter_tags` column exists in the database and is still accepted by the API for cards created programmatically or migrated from earlier versions. The UI card form no longer exposes it — use Doc Types and Path Prefix instead.

**Doc Types in the card form** are populated from the `doc_type` values present in indexed documents. On a fresh database the form falls back to five defaults: `pattern`, `knowledge`, `teachable_moment`, `instruction`, `guide`.

Six default cards are pre-seeded on first run. User deletions are permanent — defaults are not restored on restart.

## Full User Manual

See `docs/manuals/KNOWLEDGE_MCP_SERVER_MANUAL.md` for complete setup, troubleshooting, and usage examples.

## Using This Server in Your Own Project

See `STANDALONE_SETUP.md` for a step-by-step guide to extracting this server into any repository — configuring scan paths, running the setup wizard, registering `.mcp.json`, and more.
