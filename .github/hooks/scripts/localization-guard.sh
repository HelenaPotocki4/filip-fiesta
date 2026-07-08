#!/usr/bin/env bash
# Localization Guard (bash)
# postToolUse hook — warns when UI files contain untr()'d string literals
#
# EXAMPLE HOOK — ships inert (see localization-guard.json.example). The `src/gui/.*\.py$`
# path pattern below is illustrative, taken from a real project's layout. Copy the .json.example
# to .json and edit the path pattern (line ~27) to match your own project's UI source directory
# before this will match anything.

INPUT=$(cat)

TOOL_NAME=$(echo "$INPUT" | python3 -c "
import sys, json
try:
    print(json.load(sys.stdin).get('toolName', ''))
except Exception:
    pass
" 2>/dev/null) || TOOL_NAME=""

case "$TOOL_NAME" in edit|create) ;; *) exit 0 ;; esac

FILE_PATH=$(echo "$INPUT" | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    args = json.loads(d.get('toolArgs', '{}'))
    print(args.get('path', ''))
except Exception:
    pass
" 2>/dev/null) || FILE_PATH=""

echo "$FILE_PATH" | grep -qE "src/gui/.*\.py$" || exit 0

REPO_ROOT=$(git -C "$(dirname "$(dirname "$0")")" rev-parse --show-toplevel 2>/dev/null)
ABS_PATH="$REPO_ROOT/$FILE_PATH"
[ -f "$ABS_PATH" ] || exit 0

VIOLATIONS=$(python3 - "$ABS_PATH" <<'PYEOF'
import sys, re

path = sys.argv[1]
with open(path, encoding="utf-8", errors="ignore") as f:
    content = f.read()

pattern = re.compile(r'"([A-Z][^"]*\s[^"]*)"')
results = []
for m in pattern.finditer(content):
    before = content[max(0, m.start() - 5):m.start()]
    if "tr(" not in before:
        val = m.group(1)[:50]
        results.append(val)

for v in results:
    print(v)
PYEOF
) 2>/dev/null || VIOLATIONS=""

if [ -n "$VIOLATIONS" ]; then
    COUNT=$(echo "$VIOLATIONS" | wc -l)
    LOG_DIR="$REPO_ROOT/logs"
    mkdir -p "$LOG_DIR"
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] WARN: $COUNT possible hardcoded UI string(s) in $FILE_PATH" >> "$LOG_DIR/localization-warnings.log"
    while IFS= read -r line; do
        echo "  - \"$line\"" >> "$LOG_DIR/localization-warnings.log"
    done <<< "$VIOLATIONS"
fi

exit 0
