#!/usr/bin/env bash
# Usage: ./start.sh              (full mode — semantic search + file watcher)
#        ./start.sh --no-watch   (disable file watcher — lower CPU, re-index on restart)
#        ./start.sh --fts-only   (keyword search only — minimal RAM, no embedding model)
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="$DIR/.venv"

if [ ! -f "$DIR/.env" ]; then
    echo "[!!] .env not found. Run the setup wizard first:"
    echo "     python $DIR/setup_wizard.py"
fi

if [ ! -d "$VENV" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV"
fi

# Always reinstall so dependency upgrades are picked up (pip install is idempotent)
echo "Installing/updating dependencies..."
"$VENV/bin/pip" install -e "$DIR" --quiet

echo "Starting Knowledge MCP Server..."
# $@ passes any flags (--no-watch, --fts-only) through to server.py
"$VENV/bin/python" "$DIR/server.py" "$@"
