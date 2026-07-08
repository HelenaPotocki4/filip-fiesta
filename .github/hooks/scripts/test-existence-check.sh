#!/usr/bin/env bash
# Test Existence Check (bash)
# postToolUse hook — warns when a service file has no corresponding test file
#
# EXAMPLE HOOK — ships inert (see test-existence-check.json.example). The `src/services/*.py`
# source pattern and `tests/test_services/` expected-test-location below are illustrative,
# taken from a real project's layout. Copy the .json.example to .json and edit both path
# patterns (lines ~28, ~35) to match your own project's structure before this will match
# anything.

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

# Only check src/services/*.py
echo "$FILE_PATH" | grep -qE "src/services/[^/]+\.py$" || exit 0

SERVICE_NAME=$(basename "$FILE_PATH" .py)
# Skip __init__ and test files
echo "$SERVICE_NAME" | grep -qE "^(__init__|test_)" && exit 0

REPO_ROOT=$(git -C "$(dirname "$(dirname "$0")")" rev-parse --show-toplevel 2>/dev/null)
TEST_FILE="$REPO_ROOT/tests/test_services/test_${SERVICE_NAME}.py"

if [ ! -f "$TEST_FILE" ]; then
    LOG_DIR="$REPO_ROOT/logs"
    mkdir -p "$LOG_DIR"
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] WARN: No test for '$SERVICE_NAME'. Expected: tests/test_services/test_${SERVICE_NAME}.py" >> "$LOG_DIR/missing-tests.log"
fi

exit 0
