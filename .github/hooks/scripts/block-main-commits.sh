#!/usr/bin/env bash
# Block Main Commits (bash)
# preToolUse hook — denies git commit/push when on the main branch
#
# Decision contract (verified against a live Copilot CLI session — see TM #106):
#   - Deny = emit permissionDecision JSON on stdout AND exit 0. Non-zero exit (except 2) is the
#     CRASH channel — Copilot shows a generic "hook errored" message and DISCARDS stdout.
#   - Reserve non-zero exit for genuine crashes.

INPUT=$(cat)

TOOL_NAME=$(echo "$INPUT" | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    print(d.get('toolName', ''))
except Exception:
    pass
" 2>/dev/null) || TOOL_NAME=""

[ "$TOOL_NAME" = "bash" ] || exit 0

COMMAND=$(echo "$INPUT" | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    args = json.loads(d.get('toolArgs', '{}'))
    print(args.get('command', ''))
except Exception:
    pass
" 2>/dev/null) || COMMAND=""

echo "$COMMAND" | grep -qE "git (commit|push)" || exit 0

REPO_ROOT=$(git -C "$(dirname "$(dirname "$0")")" rev-parse --show-toplevel 2>/dev/null)
BRANCH=$(git -C "$REPO_ROOT" branch --show-current 2>/dev/null)

if [ "$BRANCH" = "main" ]; then
    printf '{"permissionDecision":"deny","permissionDecisionReason":"Direct commits/pushes to main are blocked. Create a feature branch first: git checkout -b feature/your-name"}\n'
    exit 0
fi

exit 0
