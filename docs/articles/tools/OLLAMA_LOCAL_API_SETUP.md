# Ollama Local API Setup — Agnostic Pattern

**Doc Type**: Knowledge
**Tags**: Ollama, Local LLM, API, OpenAI-compatible, Windows, Mac, Linux, Offline, Free

**Applies to**: Any AI-assisted project on Windows/Mac/Linux\
**Discovered**: 2026-02-28\
**Why useful**: Free, offline, OpenAI-compatible local LLM inference — no API key, no cost, no data sent to cloud

______________________________________________________________________

## What Ollama Provides

| Endpoint                                          | Purpose                                      |
| ------------------------------------------------- | -------------------------------------------- |
| `POST http://localhost:11434/api/generate`        | Single prompt → response                     |
| `POST http://localhost:11434/v1/chat/completions` | OpenAI-compatible chat (drop-in replacement) |
| `GET http://localhost:11434/api/tags`             | List downloaded models                       |

**The API auto-starts with Ollama — no `ollama serve` needed on Windows (macOS/Linux: run `ollama serve` in a separate terminal if not using the system tray app).**

______________________________________________________________________

## Setup (One-Time)

**Windows (PowerShell):**

```powershell
# 1. Install Ollama (if not already)
winget install Ollama.Ollama

# 2. Pull a coding model
ollama pull qwen2.5-coder:7b   # 4.7 GB — good balance of speed/quality

# Other good coding models:
# ollama pull qwen2.5-coder:14b   # 9 GB — better quality
# ollama pull deepseek-coder-v2:16b  # 9 GB — very strong

# 3. Verify
ollama ls
curl http://localhost:11434/api/tags
```

**macOS (Homebrew):**

```bash
# 1. Install Ollama
brew install ollama

# 2. Pull a coding model
ollama pull qwen2.5-coder:7b

# 3. Start the server (if not using the macOS app)
ollama serve &

# 4. Verify
ollama ls
curl http://localhost:11434/api/tags
```

**Linux:**

```bash
# 1. Install Ollama
# Security: download and review the script before running
curl -fsSLo ollama-install.sh https://ollama.com/install.sh
# Optional: inspect the script or verify its checksum before proceeding
sh ./ollama-install.sh

# 2. Pull a coding model
ollama pull qwen2.5-coder:7b

# 3. Start the server (systemd service is registered automatically)
# If not using systemd: ollama serve &

# 4. Verify
ollama ls
curl http://localhost:11434/api/tags
```

______________________________________________________________________

## Usage Patterns

### Quick Test

**Windows (PowerShell):**

```powershell
$body = '{"model":"qwen2.5-coder:7b","prompt":"YOUR QUESTION","stream":false}'
(Invoke-RestMethod -Uri http://localhost:11434/api/generate -Method Post -Body $body -ContentType "application/json").response
```

**macOS/Linux (bash/curl):**

```bash
curl -s http://localhost:11434/api/generate \
  -d '{"model":"qwen2.5-coder:7b","prompt":"YOUR QUESTION","stream":false}' | \
  python3 -c "import sys,json; print(json.load(sys.stdin)['response'])"
```

### OpenAI-Compatible Chat

**Windows (PowerShell):**

```powershell
$body = '{"model":"qwen2.5-coder:7b","messages":[{"role":"user","content":"YOUR QUESTION"}]}'
(Invoke-RestMethod -Uri http://localhost:11434/v1/chat/completions -Method Post -Body $body -ContentType "application/json").choices[0].message.content
```

**macOS/Linux (bash/curl):**

```bash
curl -s http://localhost:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"qwen2.5-coder:7b","messages":[{"role":"user","content":"YOUR QUESTION"}]}' | \
  python3 -c "import sys,json; print(json.load(sys.stdin)['choices'][0]['message']['content'])"
```

### Any OpenAI SDK — Drop-In Replacement

```yaml
Base URL:  http://localhost:11434/v1
API Key:   ollama   (any string, ignored locally)
Model:     qwen2.5-coder:7b
```

______________________________________________________________________

## OpenCode Integration (Terminal TUI / Web)

**Windows (PowerShell):**

```powershell
# Install OpenCode (one-time)
winget install SST.opencode

# Launch TUI with local model (from project root)
opencode -m ollama/qwen2.5-coder:7b

# Launch web UI
opencode web -m ollama/qwen2.5-coder:7b
```

**macOS (Homebrew):**

```bash
brew install sst/tap/opencode
opencode -m ollama/qwen2.5-coder:7b
```

**Linux:**

```bash
# Security: download the installer, review it locally, then run it (avoid piping directly into bash).
curl -fsSLo opencode-install.sh https://opencode.ai/install
# Optional: inspect the script before running, e.g.: cat opencode-install.sh
bash ./opencode-install.sh
opencode -m ollama/qwen2.5-coder:7b
```

______________________________________________________________________

## Web Search (Cloud — Needs Free API Key)

Ollama also provides a cloud web search API (not local):

```bash
# Requires: free account at ollama.com + API key from ollama.com/settings/keys
# macOS/Linux:
curl -s https://ollama.com/api/web_search \
  -H "Authorization: Bearer $OLLAMA_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query":"your search query","max_results":5}'
```

```powershell
# Windows (PowerShell):
$headers = @{ Authorization = "Bearer $env:OLLAMA_API_KEY" }
$body = '{"query":"your search query","max_results":5}'
Invoke-RestMethod -Uri "https://ollama.com/api/web_search" -Method Post -Headers $headers -Body $body -ContentType "application/json"
```

**MCP server** for web search (works with Cline, Codex, Copilot CLI):

```json
{
  "mcpServers": {
    "web_search_and_fetch": {
      "type": "stdio",
      "command": "uv",
      "args": ["run", "path/to/web-search-mcp.py"],
      "env": { "OLLAMA_API_KEY": "your_api_key_here" }
    }
  }
}
```

MCP script: https://github.com/ollama/ollama-python/blob/main/examples/web-search-mcp.py

______________________________________________________________________

## Model Capability Guide

| Model                   | Size   | Best for                     | Limitation                  |
| ----------------------- | ------ | ---------------------------- | --------------------------- |
| `qwen2.5-coder:7b`      | 4.7 GB | Fast iteration, simple edits | Weaker on complex reasoning |
| `qwen2.5-coder:14b`     | 9 GB   | Better code quality          | Needs 16 GB RAM             |
| `deepseek-coder-v2:16b` | 9 GB   | Complex coding tasks         | Needs 16 GB RAM             |

**Important caveat**: Local 7B models are significantly weaker than Claude Sonnet for complex multi-file architectural decisions. Best used for:

- ✅ Boilerplate generation, simple edits, quick lookups
- ✅ Offline / air-gapped work
- ❌ Complex enterprise architecture decisions (use cloud model for those)
