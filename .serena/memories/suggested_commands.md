# Suggested Commands

All commands assume CWD is `knowledge-mcp-server\` unless noted.

## Run / Start / Stop
```powershell
# Start server (background, hidden window)
.\start.ps1

# Start with visible log (foreground, for debugging)
.\start.ps1 -ShowLog

# Start with flags
.\start.ps1 --no-watch      # disable file watcher
.\start.ps1 --fts-only      # keyword-only, no embeddings

# Stop server
.\stop.ps1
```

## Install / Setup
```powershell
# First-time install (creates .venv, installs deps)
.\install.ps1

# Setup wizard (.env config)
.\.venv\Scripts\python setup_wizard.py

# Update deps (pip install is idempotent)
.\.venv\Scripts\pip install -e . --quiet
```

## Run directly (dev)
```powershell
.\.venv\Scripts\python server.py
.\.venv\Scripts\python server.py --no-watch --fts-only
```

## Test
```powershell
# No automated test suite yet — manual testing via dashboard at http://localhost:9130/ui
# or via MCP tool calls
```

## Git (from repo root)
```powershell
git status
git log --oneline -10
git checkout -b feature/my-feature
git add .
git commit -m "feat: description"
git push origin feature/my-feature
gh pr create --title "feat: Title" --body "Description"
```

## File search (Windows PowerShell)
```powershell
Get-ChildItem -Recurse -Filter "*.py"
Select-String -Path "*.py" -Pattern "function_name"
# Prefer: use Serena find_symbol / search_for_pattern tools instead
```
