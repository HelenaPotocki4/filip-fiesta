# Knowledge MCP Server User Manual
**Doc Type**: Knowledge

## 1. What Is This?

The **Knowledge MCP Server** is a local tool that makes any project's Markdown documentation searchable from your AI assistant. Point it at your `docs/` folder and it builds a searchable index — patterns, guides, teachable moments, specs, anything in Markdown. Instead of hunting through files, you or your AI agent can query the knowledge base with a question and get back specific, ranked answers.

It works with **any project and any language** — Python, C#, Java, TypeScript, AL Language, Go, or anything else. The content it searches is whatever Markdown files you put in its scan paths.

**Who needs this?** Any developer who keeps documentation in Markdown and wants their AI assistant to find it instantly, without manual file reading.

______________________________________________________________________

## 2. Prerequisites

Before you start, make sure you have:

1. **Python 3.10 or higher** installed on your machine

   - Check this by opening PowerShell and typing:

   ```powershell
   python --version
   ```

   - If you see a version like `Python 3.10.0` or higher, you're good.
   - If not, download Python from [python.org](https://www.python.org) and install it.

1. **Your project repository cloned locally**

   - The server indexes Markdown files from this folder. You configure which paths to scan after installation.

1. **Claude Code installed**

   - The CLI version of Claude Code.

______________________________________________________________________

## 3. First-Time Setup (Installation)

The installation creates a Python virtual environment (a sandboxed workspace) and installs the server's dependencies. Follow these steps once:

**Step 1.** Open PowerShell (press `Win + X`, then select "Windows PowerShell" or "Terminal").

**Step 2.** Navigate to the knowledge-mcp-server folder:

```powershell
cd C:\path\to\New-Project-Template\knowledge-mcp-server
```

Replace `C:\path\to\New-Project-Template` with your actual path.

**Step 3.** Run the installer:

```powershell
.\install.ps1
```

**What just happened?** The script:

- Checked that Python 3.10+ is available
- Created a `.venv` folder (sandboxed Python environment)
- Installed the server's dependencies (the `mcp` library and others)
- Verified that all modules import correctly

You should see output ending with:

```
  OK  All modules import correctly
========================================
  Installation complete!
========================================
```

**Step 4.** Start the server for the first time:

```powershell
.\start.ps1
```

You should see:

```
Repo root : C:\path\to\New-Project-Template
Endpoint  : http://127.0.0.1:9130/mcp
Building knowledge index...
  Indexed 150 documents.
  Loading embedding model 'BAAI/bge-m3'...
  Generating embeddings for 150 documents...
Starting Knowledge MCP Server...
INFO: Uvicorn running on http://127.0.0.1:9130
```

> **Note:** On the very first run, the server downloads the BGE-M3 embedding model used for semantic and sparse search. This happens once and is cached automatically — subsequent starts skip the download.

Keep this PowerShell window open. The server must be running while you use it.

______________________________________________________________________

## 3a. Optional: Setup Wizard

Instead of manually creating config files, you can run the interactive setup wizard. It asks you a few questions and writes `.env`, `config.json`, and `.mcp.json` for you — and can optionally register the server as a Windows auto-start task.

**When to use:** When first setting up on a new machine, or if you want the server to start automatically every time you log in to Windows.

**Step 1.** Make sure you've already run `.\install.ps1` (Section 3).

**Step 2.** Run the wizard:

```powershell
cd C:\path\to\New-Project-Template\knowledge-mcp-server
python setup_wizard.py
```

**What it asks:**

| Prompt                        | What to enter                                                                                                 |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------- |
| Repo root path                | Auto-detected — press Enter to accept                                                                         |
| Port                          | `9130` (default — press Enter)                                                                                |
| Host                          | `127.0.0.1` (default — press Enter)                                                                           |
| Model TTL                     | How many seconds idle before unloading the AI model (`600` = 10 min is a good default)                        |
| Enable file watcher?          | `Y` — automatically re-indexes when you edit docs                                                             |
| FTS-only mode?                | `N` — keep hybrid search (keyword + semantic)                                                                 |
| Register in .mcp.json?        | `Y` — writes the Claude Code integration config                                                               |
| Install as a Windows Service? | `Y` recommended — starts at boot, auto-restarts on crash. Requires admin + [nssm](https://nssm.cc) installed. |

> **Windows Service prerequisites:** Run the wizard as Administrator and install nssm first: `winget install nssm`. The service runs under the SYSTEM account and starts at boot — no login required. Logs go to `knowledge-mcp-server/logs/service.log`.
>
> **Ollama service dependency (recommended):** If you also want Ollama to start at boot, run `deploy_ollama_service.ps1` as Administrator **before** the wizard. The wizard will detect `OllamaService` automatically and configure `KnowledgeMCP` to start after it — no manual steps needed.

**Other wizard modes:**

```powershell
python setup_wizard.py --check       # validate current config without changing anything
python setup_wizard.py --unregister  # remove Windows Service and optionally delete config files
python setup_wizard.py --service     # non-interactive: (re)install Windows Service from existing config
                                     #   requires: .env present, .venv present, run as Administrator
                                     #   use after deploy_ollama_service.ps1 or to re-register after OS changes
```

To fully remove the server from your machine, use the uninstaller instead (see Section 3b).

______________________________________________________________________

## 3b. Uninstalling

**If you deployed OllamaService** (via `deploy_ollama_service.ps1`), remove it first:

```powershell
cd C:\path\to\New-Project-Template\knowledge-mcp-server
.\remove_ollama_service.ps1
```

This stops OllamaService, removes it via NSSM, clears the `DependOnService` link on KnowledgeMCP, and optionally deletes the model directory (`C:\OllamaCentralModels`).

**Then remove the Knowledge MCP server:**

```powershell
.\uninstall.ps1
```

**What `uninstall.ps1` does — in order:**

1. Stops the running server (if any) on port 9130
1. Runs `python setup_wizard.py --unregister` — removes the `KnowledgeMCP` Windows Service and optionally deletes `.env` and `config.json`
1. Asks whether to delete `.venv` (the Python virtual environment — ~200 MB)
1. Asks whether to delete `knowledge.db` (the search index — a few MB)

**After uninstalling**, remove the `knowledge` entry from whichever client config you added it to:

- Claude Code: `<project>\.mcp.json`
- VS Code: `<project>\.vscode\mcp.json`
- Copilot CLI: `~\.copilot\mcp-config.json`

> **To reinstall later:** just run `.\install.ps1` again. It will recreate `.venv` and offer to run the wizard.

______________________________________________________________________

## 4. Starting the Server

> **Running as a Windows Service?** If you deployed both services with `deploy_ollama_service.ps1`, they start automatically at boot — you don't need to do anything. Use `.\services.ps1 status` to check, or `.\services.ps1 start` / `stop` / `restart` for manual control. Skip to Section 5.

The steps below are for **direct mode** (dev/testing — server runs as a process in your session):

Every time you want to use the Knowledge MCP Server (e.g., at the start of your workday), follow these steps:

**Step 1.** Open PowerShell.

**Step 2.** Navigate to the knowledge-mcp-server folder:

```powershell
cd C:\path\to\New-Project-Template\knowledge-mcp-server
```

**Step 3.** Run the startup script:

```powershell
.\start.ps1
```

**Step 4.** Wait for the output to show:

```
[OK] Knowledge MCP started - http://localhost:9130/mcp
```

**Important:** The server runs hidden in the background — no window stays open. Claude Code can now query the knowledge base.

______________________________________________________________________

### Startup Modes

**Direct mode** (process in your session — dev/testing):

| Command                      | When to Use                                                                             |
| ---------------------------- | --------------------------------------------------------------------------------------- |
| `.\start.ps1`                | Normal use — runs hidden in the background, returns to your prompt once ready           |
| `.\start.ps1 -ShowLog`       | Debugging — runs in the **foreground** with live output visible; press `Ctrl+C` to stop |
| `.\start.ps1 --no-watch`     | Lower CPU — disables the file watcher; index only updates on restart                    |
| `.\start.ps1 --fts-only`     | Minimal RAM — keyword search only, no AI embedding model loaded                         |
| `.\start.ps1 --model-ttl 30` | Testing — unloads the embedding model after 30 seconds of idle                          |

**Service mode** (auto-starts at boot — production):

| Command                         | When to Use                                                     |
| ------------------------------- | --------------------------------------------------------------- |
| `.\services.ps1 start`          | Start both OllamaService and KnowledgeMCP manually              |
| `.\services.ps1 start -ShowLog` | Start then tail KnowledgeMCP service log live (Ctrl+C to stop)  |
| `.\services.ps1 stop`           | Stop both services (KnowledgeMCP first, then Ollama)            |
| `.\services.ps1 restart`        | Restart both                                                    |
| `.\services.ps1 status`         | Show service states + API health for both (no elevation needed) |

**Example — start with visible log output:**

```powershell
.\start.ps1 -ShowLog
```

You will see every request logged to the terminal in real time. Press `Ctrl+C` when you want to stop the server.

> **Tip:** Use `-ShowLog` when the server is behaving unexpectedly — you can see exactly what requests are coming in and any error messages as they happen.

______________________________________________________________________

## 5. Connecting a Project to the Server

Now that the server is running, you need to register it with your AI client. The config file and key name differ by client — pick your tool below.

______________________________________________________________________

### Option A: Claude Code

Add a `.mcp.json` file to your project root (the same level as `.git`):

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

Restart Claude Code after saving. Claude Code reads this file only at startup.

> **Tip:** The setup wizard can create this file for you automatically — see **Section 3a** above.

______________________________________________________________________

### Option B: VS Code Copilot

VS Code reads MCP config from `.vscode/mcp.json` in the project folder. Note the key is `"servers"`, not `"mcpServers"`:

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

Create or edit `.vscode/mcp.json` and reload the VS Code window.

______________________________________________________________________

### Option C: Copilot CLI

Copilot CLI reads from a **user-level** config file — it ignores the project `.mcp.json`. The config lives at:

```
~\.copilot\mcp-config.json
```

Add this entry (create the file if it doesn't exist):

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

> **Why user-level?** This is a Copilot CLI quirk. Project-level `.mcp.json` is used by Claude Code only. For more detail see `docs/articles/tools/KNOWLEDGE_MCP_COPILOT_CLI_CONFIG.md`.

After saving, verify the tools appear by running a Copilot CLI session and checking available tools — you should see `knowledge-search_knowledge`, `knowledge-get_pattern`, and the other built-in tools (10 total — see Section 6).

______________________________________________________________________

## 6. Available Tools (With Examples)

The Knowledge MCP Server exposes 10 built-in tools. Additional domain-scoped tools (`search_<name>`) can be created via Topic Cards in the Settings tab — see Section 7. Here's what the built-in tools do:

### Tool 1: `search_knowledge(query)`

**What it does:** Hybrid search across all 150+ indexed documents combining two strategies:

- **Keyword search (FTS5)** — fast, precise, great when you know the topic name
- **Semantic search** — understands meaning, handles exploratory questions and synonyms

Use this for both targeted lookups and open-ended questions.

**Examples** (shown using this template's AL/BC knowledge base — your results will reflect your own content):

```
search_knowledge("error handling patterns")
search_knowledge("how does authentication work")
search_knowledge("database migration best practices")
```

**Returns:** A table of the top 10 matching documents. Keyword matches appear first, followed by any additional semantic matches. The header shows how many of each type were found.

**Tips:**

- Plain questions work: `search_knowledge("why does my query return stale results")`
- Code identifiers work: `search_knowledge("Repository.FindAll")`
- Wrap phrases for exact match: `search_knowledge("\"commit behavior\"")`
- Advanced FTS syntax: `search_knowledge("error AND handling")`

______________________________________________________________________

### Tool 2: `get_teachable_moment(tm_number)`

**What it does:** Fetch a specific Teachable Moment (a short lesson learned) by its number.

**Example:**

```
get_teachable_moment(1)
```

**Returns:** The full content of Teachable Moment #1, including the lesson, tags, date, and file path.

**Currently indexed Teachable Moments:** Use `search_knowledge("teachable moment")` to discover all available TMs — the list grows with each release.

**Tips:**

- Use `search_knowledge("teachable moment")` or `list_instructions()` to see all currently indexed TMs — the count grows over time and is always accurate in real time
- If you know a specific TM number, call `get_teachable_moment(N)` directly; if it doesn't exist, the server lists the available numbers
- Use `search_knowledge("teachable")` to find TMs by keyword

______________________________________________________________________

### Tool 3: `get_pattern(topic)`

**What it does:** Retrieve a coding pattern or best practice by topic keyword. Use this to find design patterns, architecture advice, or reusable code structures.

**Example:**

```
get_pattern("error collection")
```

**Returns:** The full content of the matching pattern document, plus links to related patterns.

**More examples:**

- `get_pattern("error collection")` — Returns the error collection wrapper pattern
- `get_pattern("background job")` — Returns async/background task patterns
- `get_pattern("session auth")` — Returns authentication/session patterns
- `get_pattern("workflow")` — Finds workflow-related patterns

**Tips:**

- Uses keyword search first, then partial title/tag matching, then semantic similarity — so exploratory phrases work
- If still no match, try `search_knowledge(topic)` for broader results across all document types
- Results include "Also relevant" links at the bottom

______________________________________________________________________

### Tool 4: `get_instruction(name)`

**What it does:** Fetch an instruction file or how-to guide by name. Use this for step-by-step procedures.

**Example:**

```
get_instruction("repository setup")
```

**Returns:** The full content of the matching instruction, with the file path.

**More examples:**

- `get_instruction("quick start")` — Returns the quick start guide
- `get_instruction("python guide")` — Returns the Python language guide
- `get_instruction("add new al app")` — Returns the AL app setup guide (template-specific)

**Tips:**

- Partial names work: `get_instruction("setup")` finds REPOSITORY_SETUP.md
- The server tries matching on filename first, then title
- If nothing matches, use `list_instructions()` to see all available files

______________________________________________________________________

### Tool 5: `list_instructions()`

**What it does:** Show all available instruction and guide files in a table.

**Returns:** A formatted table with the title, type (instruction or guide), and file path of every guide in the knowledge base. The exact count depends on your configured scan paths — any non-zero result means the server is working.

**Example:**

```
list_instructions()
```

**Tips:**

- Use this when you're not sure what help is available
- No arguments needed—just call it with empty parentheses
- Results are sorted by type and title for easy scanning

______________________________________________________________________

### Tool 6: `get_answer(question)`

**What it does:** Runs a hybrid search against your knowledge base (same engine as `search_knowledge`), then uses the configured Ollama model to synthesize a direct answer from the top 3 results. Returns the answer text followed by source citations. When Ollama is offline, falls back to returning the raw search excerpts — so it always returns something.

**Example:**

```
get_answer("when should I use CommitBehavior::Ignore?")
```

**Returns:** A synthesized answer paragraph with source document links at the end. When Ollama is not available, returns the top matching excerpts instead.

**More examples:**

- `get_answer("how should I structure error handling for external API calls?")` — synthesis across relevant patterns
- `get_answer("what are the trade-offs of using background jobs here?")` — reasoning from your own KB content
- `get_answer("why does our query return stale results after a commit?")` — explains something from documented lessons

**Tips:**

- Use this when you want an explanation, not just search results — `get_answer` synthesizes, `search_knowledge` lists
- If Ollama is offline, it returns raw excerpts rather than an error — still useful
- Enable Ollama in Settings → Ollama for best results; `get_answer` uses a 20-second Ollama timeout (separate from the configurable MCP expansion timeout)
- `get_answer` can be enabled/disabled in Settings → Built-in Tools along with the other 9 tools

______________________________________________________________________

### Tool 7: `get_related_articles(filepath_or_title)`

**What it does:** Given a document's filepath or title, finds up to 5 other articles related to it by semantic similarity (via the `doc_similarities` table, falling back to a live FTS+semantic search if no precomputed similarity exists). Use this once you've found one relevant article and want the surrounding context you don't know to search for by name.

**Example:**

```
get_related_articles("docs/articles/AL_ERROR_HANDLING.md")
```

**Returns:** A ranked list of up to 5 related documents with titles, file paths, and similarity scores.

**Tips:**

- Works with either a full filepath or a document title — partial title matching is supported
- Most useful right after `search_knowledge` or `get_pattern` returns one strong hit and you want adjacent material
- If the document has no precomputed similarity rows yet (e.g. just indexed), the fallback search still returns useful results

______________________________________________________________________

### Tool 8: `add_note(title, content, doc_type, tags)`

**What it does:** Indexes a new note or finding directly into the knowledge base without opening the dashboard's Upload tab — useful for capturing something mid-session.

**Example:**

```
add_note("Retry backoff pattern", "Use exponential backoff with jitter...", "Pattern", "resilience,retry")
```

**Returns:** Confirmation that the note was indexed, with its assigned document ID.

**Tips:**

- `doc_type` must exactly match one of the server's display labels — `AL Language`, `C# / .NET`, `MAUI`, `Python`, `Dev Tools & MCP`, `Teachable Moment`, `Instruction`, `Pattern`, `Knowledge`, or `Guide`. The lookup is case-sensitive; an unrecognized value returns an error listing the valid options.
- `tags` is a comma-separated string, optional
- The note is searchable immediately — no restart needed

______________________________________________________________________

### Tool 9: `get_recent_articles(limit)`

**What it does:** Lists the most recently added articles, newest first — answers "what's new since I last looked?" without running a full search.

**Example:**

```
get_recent_articles(10)
```

**Returns:** A table of the most recently indexed documents (title, doc type, date added), up to `limit` (1–50, default 10).

**Tips:**

- Useful at the start of a session to catch up on what teammates (or other agents) have added
- Combine with `get_related_articles` to explore from a new article outward

______________________________________________________________________

### Tool 10: `propose_article(filename, content_base64)`

**What it does:** Submits a new `.md` article as a base64-encoded string for admin review. Unlike `add_note`, this requires **no admin authentication** — any MCP-connected agent, even one with no filesystem access to this repository, can propose content. Nothing is indexed or searchable until a human admin reviews and confirms it via the **Staging** tab (see Section 7d).

**Example:**

```
propose_article("my_finding.md", "IyBNeSBGaW5kaW5nCi4uLg==")
```

**Returns:** Confirmation that the draft was written to the staging folder, awaiting admin review.

**Tips:**

- `content_base64` must be valid base64 with no embedded whitespace/newlines — encode the raw markdown bytes directly
- The proposed file does not affect search results until an admin confirms it in the Staging tab
- Useful for agents that discover knowledge worth keeping but shouldn't have direct write access to the indexed KB

______________________________________________________________________

## 7. Dashboard Settings — Customizing What Gets Indexed

The server has a built-in dashboard at `http://localhost:9130/ui`. The **Settings** tab (admin-only) lets you control scan paths, index behaviour, and other configuration without editing any files.

### Server Description

A short label (up to 500 characters) displayed in the dashboard header, just below the server name. Useful when you run the server for different repositories or teams.

**To set a description:** Type it into the **Server Description** field at the top of the Settings tab and click **Save**. The header updates immediately and the value persists across server restarts.

______________________________________________________________________

### Knowledge Scan Paths

Controls which folders the server crawls. Each path has three settings:

| Field     | What it does                                                                                          |
| --------- | ----------------------------------------------------------------------------------------------------- |
| Path      | A folder path relative to the repository root (e.g. `docs/articles`)                                  |
| Type      | Force all files in this folder to a doc type (`guide`, `instruction`, `knowledge`) or leave as `auto` |
| Recursive | If checked, also scans sub-folders                                                                    |

**To add a custom folder:** Click **+ Add path**, type the relative path (e.g. `docs/my-team-kb`), choose a type, and click **Save & reindex**.

> The `.github/` instruction files (HOW_TO\_*.md, REPOSITORY_SETUP.md, QUICK_START*.md) are always indexed and do not appear here — they are not configurable.

______________________________________________________________________

### Index Filter & Chunk Config

Four additional settings that control filtering and how documents are split for search:

#### Skip Filenames

Filenames (case-insensitive) that are never indexed, regardless of folder. Default: `index.md`, `readme.md`, `_knowledge_template.md`.

To add a file to skip: type the filename in the input field and press **Enter** or click **+ Add**. Click **✕** on a chip to remove it.

#### Excluded Directories

Directory **names** (not full paths) that are skipped recursively during scanning. If any folder in the path has one of these names, it is skipped entirely. Default: `archive`, `cleanup-reports`, `agents`.

> Note: these are directory *names*, not paths. Entering `archive` skips any folder named `archive` anywhere inside a scan path — not just a top-level `docs/archive`.

#### Max Chars Per Chunk

How many characters each indexed chunk can contain. Larger chunks carry more context per search hit; smaller chunks return more precise matches. **Range: 500–8000. Default: 2000.**

#### Overlap Chars

How many characters at the end of each chunk are repeated at the start of the next. Overlap prevents a relevant sentence from being missed because it fell exactly on a chunk boundary. **Range: 0–500, must be less than max. Default: 200.**

After changing any of these settings, click **Save & reindex** — the server rebuilds the index in the background with the new configuration.

______________________________________________________________________

### Topic Cards

Topic Cards let you create **domain-scoped MCP tools** without editing any Python code. Each card registers a dedicated `search_<name>` tool in the server's tool manifest with a docstring you write — so the AI assistant can see and call `search_al_language` or `search_python_patterns` instead of using a single generic search for everything.

**When to use cards:** Useful when your knowledge base covers multiple unrelated domains (e.g., AL language, Python, .NET MAUI) and you want the assistant to automatically use the right search tool for each context.

> ⚠️ Card changes restart the server (~3 seconds downtime). Card definitions are stored in `knowledge.db` — if you delete the database, all cards will be lost.

#### How to create a card

1. Open the dashboard at `http://localhost:9130/ui`
1. Go to the **Settings** tab and unlock it with your password
1. Scroll to **Topic Cards** and click **+ Add card**
1. Fill in the form:

| Field                | Required | Description                                                                                 |
| -------------------- | -------- | ------------------------------------------------------------------------------------------- |
| Display Name         | Yes      | Human-readable label, e.g. "AL Language"                                                    |
| Tool Name            | Yes      | Snake_case identifier, e.g. `al_language` → tool: `search_al_language`                      |
| Use for              | Yes      | Primary docstring the LLM sees — describe when and why to call this tool (up to 400 chars)  |
| Not for              | No       | Explicit negative guidance — describe what this tool should NOT be used for (up to 200 chars) |
| Filter — Doc Types   | No       | Limit to specific document types (pattern, knowledge, etc.)                                  |
| Filter — Path Prefix | No       | Only return docs whose file path starts with this prefix                                     |

> **All filters are optional.** A card with no filters set will search across all indexed content — this is the correct starting point when your knowledge base is empty or when you want the card to cover everything. Add filters later once documents are indexed and you know which types or paths the card should narrow to.
>
> **Doc Types come from your indexed documents.** The type toggle buttons in the form are populated from the `doc_type` values present in the database. On a fresh empty database they fall back to five defaults (`pattern`, `knowledge`, `teachable_moment`, `instruction`, `guide`). You cannot add a custom type without first indexing at least one document that uses it.
>
> **✨ Suggest button** — if Ollama is configured (Settings → Ollama), clicking Suggest generates a draft "Use for" and "Not for" text from your knowledge base. You can accept, edit, or ignore the suggestion before saving.

5. Click **Save & restart** — the server restarts and the new tool appears in the AI client's tool manifest.

#### Example card

| Field                | Value                                                                                                                                                                               |
| -------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Display Name         | AL Language                                                                                                                                                                         |
| Tool Name            | `al_language`                                                                                                                                                                       |
| Use for              | Search AL language articles, patterns, and guides for Business Central development. Use for AL syntax, codeunit patterns, page extensions, table design, and Business Central APIs. |
| Not for              | General C#, Python, or web development questions.                                                                                                                                   |
| Filter — Path Prefix | `docs/articles/al/`                                                                                                                                                                 |

After this card is saved, the assistant's tool list will include `search_al_language`, and the LLM will invoke it automatically when asked about AL topics.

#### Editing and deleting cards

- Click **Edit** on any row to modify its settings, then **Save & restart**.
- Click **Delete** to remove a card. After restart, the tool disappears from the manifest.

______________________________________________________________________

### Ollama Configuration

The **Ollama** panel in the Settings tab (above the cards table) lets you configure and manage Ollama without editing `.env` files.

**Requirements:** [Ollama](https://ollama.com) installed on your machine (free, runs locally).

#### First-time setup

1. Download and install Ollama from [ollama.com](https://ollama.com) — Windows installer available. Ollama runs as a background service on `http://localhost:11434` automatically.
1. Open the Settings tab → scroll to the **Ollama** section.
1. The **Host** field defaults to `http://localhost:11434` — leave as-is for a local install.
1. Click **↻ Refresh** — the model dropdown will show `— Ollama not reachable —` because no model is pulled yet.
1. In the **Pull model** field, type a model name (e.g. `llama3.2`) and click **▶ Pull**. A progress bar shows the download. Models are listed heaviest-first (most capable at the top) after pulling.
1. Select the pulled model in the dropdown and click **Save Config**. The ✨ Suggest button will appear in the card description form immediately — no restart required.

**Recommended models:** `llama3.2`, `phi3:mini`, `gemma2:2b`, `mistral` — any instruction-tuned model works. Smaller models (1–4B parameters) are fast enough for description generation.

#### Ollama panel reference

| Control          | What it does                                                                    |
| ---------------- | ------------------------------------------------------------------------------- |
| Host input       | Ollama server URL — change if Ollama runs on a different host/port              |
| Model dropdown   | Lists pulled models sorted heaviest first with parameter count and disk size    |
| ↻ Refresh        | Re-fetches the model list from Ollama                                           |
| Save Config      | Persists host + model to the database; takes effect immediately without restart |
| Pull model       | Downloads a model from Ollama's registry with a real-time progress bar          |
| Stop Ollama      | Kills the Ollama process to free RAM/GPU — requires confirmation                |
| Disable / Enable | Toggles the ✨ Suggest button on/off without touching any config                |

#### AI Suggest

The ✨ Suggest button in the card description field generates a 1–2 sentence LLM-facing docstring. It searches the knowledge base for relevant context and uses the configured Ollama model to draft the description. Requires Ollama running with a model configured (see above).

#### Query Expansion (Optional)

When enabled, the server uses the configured Ollama model to rewrite each search query into 2 alternative phrasings before the FTS5 keyword search. This improves recall for queries where your vocabulary differs from the documentation's terminology.

**Example**: Searching `"error handling"` might also search `"exception management"` and `"try catch validation"`, surfacing documents that use different but equivalent terms.

**Trade-off**: Adds ~0.5–2 seconds of latency per search (Ollama inference time). Enable only if search recall matters more than speed for your deployment.

**How to enable**:

1. Open the dashboard → Settings tab → unlock with your password.
1. Scroll to the Ollama section.
1. Click **Enable** next to "Query Expansion".

The setting persists across server restarts. If Ollama becomes unreachable after you enable it, searches fall back to the standard pipeline automatically — no results are lost.

##### How it looks in the dashboard (2-phase streaming)

Dashboard search uses streaming to give you immediate feedback:

1. **Base results appear instantly** (~50–300 ms) — the standard FTS5+semantic search returns right away.
1. **"Expanding…" spinner** — while Ollama is rewriting the query, a small spinner appears below the results.
1. **Results update in place** — once expansion completes, results are silently replaced with the expanded set (if it's better), and a footer line appears: `Query expanded (620ms): "variant 1" · "variant 2"`.

If Ollama is slow, you don't see a blank screen — you see the base results straight away. The spinner just means "we're trying to improve these results."

If no expansion footer appears, that's normal — it means either:

- The base results were already good enough (3 or more results found)
- Ollama timed out before finishing
- Expansion didn't improve the result set

##### Dashboard timeout vs MCP timeout

There are two separate timeout settings in the Ollama section:

| Setting               | Default | Max   | Used by                          |
| --------------------- | ------- | ----- | -------------------------------- |
| **Dashboard timeout** | 2 s     | 180 s | Search tab in the dashboard      |
| **MCP timeout**       | 3 s     | 10 s  | AI agents (Claude Code, Copilot) |

**Dashboard timeout** can be set quite long (up to 3 minutes) if you're willing to wait for a slow Ollama model to improve results. The streaming design means you always see base results immediately regardless of how long expansion takes.

**MCP timeout** is intentionally capped at 10 seconds because AI agents expect a prompt response. It also has a **smart early return**: if the base search already finds 3 or more results, the agent call returns immediately (~200 ms) without waiting for Ollama at all. Expansion only runs when base results are thin, when it's most likely to help.

To change the timeouts: Settings tab → Ollama → "Dashboard timeout (s)" or "MCP timeout (s)" → type a value → Save.

##### Troubleshooting Query Expansion

| Symptom                                       | Likely cause                              | Fix                                                                               |
| --------------------------------------------- | ----------------------------------------- | --------------------------------------------------------------------------------- |
| Expansion footer never appears in dashboard   | Ollama is offline or timed out            | Check Ollama is running (Settings → Ollama panel shows status)                    |
| Expansion footer appears but results look odd | Small/general model rephrasing verbosely  | Try a larger or domain-specific model; this is a model limitation                 |
| MCP search feels slow (>3 s)                  | MCP timeout too high and base results < 3 | Lower MCP timeout to 1–2 s, or increase `_MCP_SKIP_THRESHOLD` (developer setting) |
| "Expanding…" spinner stuck                    | Server error during streaming             | Refresh the page; the spinner auto-clears when the stream closes                  |

#### Alternative: `.env` configuration

If you prefer, you can set Ollama config in `knowledge-mcp-server/.env` instead of the UI:

```
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

The UI-saved config (meta table) takes precedence over `.env` values.

#### Windows Service Deployment

Ollama's Windows installer puts everything under the *current user's* profile:

- Exe: `%LOCALAPPDATA%\Programs\Ollama\ollama.exe`
- Models: `%USERPROFILE%\.ollama\models\`

When the Knowledge MCP Server runs as a Windows Service (NSSM / SYSTEM account), the user-profile paths are inaccessible. The solution is to register Ollama itself as a Windows Service with a shared model directory.

##### Recommended: `deploy_ollama_service.ps1`

Run this script once as Administrator from the `knowledge-mcp-server` folder:

```powershell
# Open PowerShell as Administrator, then:
cd C:\path\to\New-Project-Template\knowledge-mcp-server
.\deploy_ollama_service.ps1
```

**What it does — in order:**

1. Creates `C:\OllamaCentralModels` with correct ACLs (SYSTEM + Authenticated Users)
1. Offers to migrate your existing models from `%USERPROFILE%\.ollama\models` to the shared path
1. Kills the Ollama tray app (tray-first kill order — see Critical Gotchas below)
1. Registers `OllamaService` via NSSM using `AppEnvironmentExtra "OLLAMA_MODELS=C:\OllamaCentralModels"` — safe env injection that does not replace inherited env vars
1. Sets `AppThrottle 5000` (5-second restart throttle on crash) and `SERVICE_AUTO_START`
1. Polls `http://localhost:11434/api/tags` for 30 seconds to confirm Ollama is ready

After running the script, re-run (or run for the first time) `setup_wizard.py`. The wizard detects `OllamaService` automatically via `sc.exe query` and sets `DependOnService=OllamaService` on the KnowledgeMCP service — so both services start in the correct order at boot.

> **Config block:** The top of `deploy_ollama_service.ps1` has a config section. You can change `$ModelDir`, `$OllamaLogDir`, `$ServiceName`, and `$OllamaExe` before running if your setup differs from the defaults.

##### Critical Gotchas

**`AppEnvironmentExtra` vs `AppEnvironment`:** The script uses `AppEnvironmentExtra` (not `AppEnvironment`). `AppEnvironment` replaces the entire inherited environment — `PATH`, `SYSTEMROOT`, and all Windows defaults are wiped, causing Ollama to return an empty model list. `AppEnvironmentExtra` appends only the variables you specify. Never use `AppEnvironment` for NSSM service env injection.

**Kill order:** The script kills the Ollama tray app before the server process. The tray app monitors the server and respawns it if the server exits first — killing in the wrong order prevents service re-registration.

**`DependOnService` is start-ordering only:** It tells Windows to start `OllamaService` before `KnowledgeMCPService`, but does not wait for Ollama to be ready on port 11434. The Knowledge MCP server handles this gracefully — it does not make any Ollama API calls during startup, so a brief delay between service start and Ollama being ready is harmless.

##### Alternative: Dashboard "Copy to Shared Location"

If you prefer a UI-based workflow instead of the script:

1. Open Settings → scroll to the **Ollama** section → **Windows Service Deployment**.
1. **Source dir** is pre-filled with the detected per-user install path — verify it is correct.
1. **Target dir** defaults to `C:\ProgramData\ollama`. Change it if needed.
1. Optionally check **Also copy models** to move downloaded models to the shared location.
1. Click **⇒ Copy to Shared Location**.
1. When complete, the server stores the shared exe path in its database. All future **Start Ollama** button clicks will use the shared exe and point `OLLAMA_MODELS` to `{target_dir}\models\` automatically.

**To undo:** Click **Clear** next to the shared exe path. The server reverts to auto-detecting from PATH.

> **Note:** The script approach (`deploy_ollama_service.ps1`) is recommended over the UI workflow because it registers Ollama as a proper Windows Service with auto-start, crash restart, and log rotation — the UI workflow only copies files and updates the server's exe pointer.

______________________________________________________________________

## 7c. Configuration via Environment Variables (Optional)

By default, the server runs on `127.0.0.1` (your local machine) on port `9130`. If you need to change these settings, follow these steps:

**Step 1.** In the `knowledge-mcp-server` folder, create a file named `.env` (if it doesn't exist).

**Step 2.** Add these lines (customize as needed):

```
KNOWLEDGE_HOST=127.0.0.1
KNOWLEDGE_PORT=9130
```

**When to change the port:** If another tool on your machine is already using port 9130, change it to something else (e.g., `9131` or `9999`).

**Step 3.** If you changed the port, update your project's `.mcp.json` to match:

```json
{
  "mcpServers": {
    "knowledge": {
      "type": "http",
      "url": "http://127.0.0.1:9131/mcp"
    }
  }
}
```

**Step 4.** Restart the server.

______________________________________________________________________

## 7d. Staging — Reviewing Proposed Articles

The **Staging** tab (Admin) is where articles submitted via the `propose_article` MCP tool
(Section 6, Tool 10) wait for human review before they're indexed and searchable.

**Why this exists:** `propose_article` deliberately requires no admin authentication, so any
MCP-connected agent — even one with no filesystem access to this repository — can submit a
draft `.md` article. Nothing from that submission reaches the searchable index until an admin
reviews and explicitly confirms it here.

**What lands in Staging:** Submitted articles are written as plain `.md` files into a configured
staging folder (Settings → Staging Folder), not into the database. They stay there, untouched
by search, until an admin acts on them.

**Reviewing a staged article:**

1. Open the dashboard → **Staging** tab → unlock with your admin password.
2. Each pending submission shows a quality-grade preview (same A–F scoring as the Quality tab)
   so you can see whether it meets your KB's bar before deciding.
3. **Edit inline** if the content needs adjusting — filename, doc_type, tags, or body text.
4. Pick a destination folder for the confirmed file.
5. Click **Confirm → Move to KB** — the file moves out of staging into your indexed docs tree
   and is indexed within the usual watchdog window (a few seconds).

**Discarding a submission:** If a staged draft isn't worth keeping (duplicate, low quality, out
of scope), reject/delete it from the Staging tab — it's never indexed and has no effect on
search results.

**Settings → Staging Folder:** Configurable in the Settings tab. The server guards against
misconfiguration: the staging folder cannot overlap with an active scan path (to avoid
double-indexing) and must stay inside the repository (to avoid writing files outside the
project).

______________________________________________________________________

## 8. Keeping the Knowledge Base Up to Date

**While the server is running**, it watches `docs/` and `.github/` for changes. Any `.md` file you edit, add, or delete is picked up automatically within a few seconds — no restart needed.

**After pulling new changes** from the repository (`git pull`), the server picks them up automatically if it is running. If the server was stopped during the pull, just start it again — it will rebuild incrementally (only changed files are re-processed, typically under 1 second for a small set of changes).

**Manual re-index:** You can also trigger a re-index at any time from the Settings tab in the dashboard by clicking **Save & reindex** on any of the settings sections.

### Docs Tab

The **Docs** tab in the dashboard bundles five sections into one, accessible via the pills at the top:

- **Overview** — Quick-start overview and feature summary.
- **Benefits** — Renders `knowledge-mcp-server/BENEFITS.md`. Why this server helps, split for AI agents and for humans/teams — useful when showcasing the server to someone new.
- **Readme** — Renders `knowledge-mcp-server/README.md`. Technical reference: architecture, tool descriptions, DB schema.
- **Manual** — This document (full setup and usage guide).
- **Technical Changelog** — Renders `knowledge-mcp-server/CHANGELOG.md`. What changed in each version.

Content is fetched fresh every time you switch sections, so it always reflects the latest files on disk. No configuration required. After a `git pull` that updates server files, just click the section to see the new content — no restart needed.

______________________________________________________________________

## 9. Troubleshooting

| Problem                                          | What to Do                                                                                                                                                                                                                                                                                                                                                         |
| ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **"python is not recognized"**                   | Python is not installed or not in your PATH. Download Python 3.10+ from python.org and reinstall, making sure to check "Add python.exe to PATH" during setup. Then restart PowerShell.                                                                                                                                                                             |
| **"Port 9130 already in use"**                   | Another tool is using port 9130. Create a `.env` file (see Configuration section) and change `KNOWLEDGE_PORT` to `9131` or another free port. Update `.mcp.json` in your project to match the new port.                                                                                                                                                            |
| **"0 documents indexed"**                        | The indexer can't find any Markdown files at the configured scan paths. Check that `KNOWLEDGE_REPO_ROOT` in `.env` points to your repository root and that the scan paths in the Settings tab include at least one folder with `.md` files. Run `python setup_wizard.py --check` to validate the current configuration.                                            |
| **Server not showing up in Claude Code**         | Restart Claude Code after adding or editing `.mcp.json`. Claude Code reads the config file only at startup.                                                                                                                                                                                                                                                        |
| **Knowledge results are stale or missing**       | If the server was running during a `git pull`, it re-indexes automatically via the file watcher — no restart needed. If the server was stopped during the pull, start it again (`.\start.ps1`); it catches up incrementally on startup. If results still seem wrong, open the dashboard Search tab and test the query directly to confirm what the index contains. |
| **"Permission denied" when running `start.ps1`** | PowerShell may have blocked the script. Run this command once, then try again: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`                                                                                                                                                                                                              |
| **Server crashes immediately after starting**    | Run `.\start.ps1 -ShowLog` to see the full error output. Common causes: Python version too old (need 3.10+), missing dependencies, or a corrupted database file. Try deleting `knowledge.db` in the `knowledge-mcp-server` folder and restarting.                                                                                                                  |

______________________________________________________________________

## 10. Quick Reference

### Server Startup Checklist

**Direct mode (dev/testing):**

- [ ] Python 3.10+ installed (`python --version`)
- [ ] New-Project-Template repo cloned locally
- [ ] Opened PowerShell and navigated to `knowledge-mcp-server` folder
- [ ] Ran `.\install.ps1` (first time only) and saw "Installation complete!"
- [ ] Ran `.\start.ps1` and saw "Uvicorn running" message
- [ ] Configured my AI client (Claude Code: `.mcp.json`; VS Code: `.vscode/mcp.json`; Copilot CLI: `~\.copilot\mcp-config.json`)
- [ ] Restarted Claude Code / reloaded VS Code window
- [ ] Claude Code / Copilot shows the knowledge server tools as available

**Service mode (production — auto-starts at boot):**

- [ ] Ollama installed from ollama.com
- [ ] NSSM installed (`winget install nssm`)
- [ ] Ran `.\install.ps1` (first time only — sets up `.env` via wizard; say N to "Install as Windows Service?")
- [ ] Ran `.\deploy_ollama_service.ps1` as Administrator (deploys OllamaService + KnowledgeMCP in one shot)
- [ ] Verified with `.\services.ps1 status` — both Running, both APIs reachable
- [ ] Configured my AI client (Claude Code: `.mcp.json`; setup wizard writes this automatically)

### Common Queries

**Looking for a pattern:**

```
get_pattern("error handling")
```

**Don't know what to search for:**

```
search_knowledge("what I'm stuck on")
```

**Want to see all guides:**

```
list_instructions()
```

**Looking for a specific lesson:**

```
get_teachable_moment(1)
```

**Can't find something with get_pattern or get_instruction:**

```
search_knowledge("broader keyword")
```

______________________________________________________________________

## 11. FAQ

**Q: Does the server need to stay running all the time?**
A: Only while you're using Claude Code in your projects. In direct mode, start it before coding and stop it when done. If you deployed the Windows Service (see Section 3a), it starts automatically at login and you don't need to manage it manually.

**Q: Can I run the server on a different machine and access it from another computer?**
A: The default setup is local only. To expose it over a network, change `KNOWLEDGE_HOST` in `.env` to `0.0.0.0` and update the URL in `.mcp.json` to use your machine's IP address instead of `127.0.0.1`.

**Q: What if I work across multiple repositories?**
A: Each project needs its own `.mcp.json` (or equivalent client config) pointing to the knowledge server. They all connect to the same running server instance — one server can serve any number of connected projects simultaneously.

**Q: Can I search by category?**
A: Not directly with the tools. Use `search_knowledge("category_name")` to find documents tagged with that category.

**Q: How often should I restart the server?**
A: Only when you've pulled new documents into the repository (`git pull`). Otherwise, it can stay running indefinitely.

**Q: What if I edit a document in the knowledge base locally?**
A: If the server is running, it picks up the change automatically within a few seconds via the file watcher. No restart needed.

______________________________________________________________________

For more information about the New-Project-Template repository, see the main README or visit the `docs/` folder.
