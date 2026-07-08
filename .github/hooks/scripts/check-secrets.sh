#!/usr/bin/env bash
# check-secrets.sh — preToolUse hook: scan file writes for secret-like patterns.
# Receives JSON input from Copilot CLI via stdin describing the tool call.
#
# Decision contract (verified against a live Copilot CLI session — see TM #106):
#   - Deny = emit permissionDecision JSON on stdout AND exit 0. Non-zero exit (except 2) is the
#     CRASH channel — Copilot shows a generic "hook errored" message and DISCARDS stdout. Denying
#     via a non-zero exit throws away the reason text.
#   - Allow = exit 0 with empty stdout.
#   - Reserve non-zero exit for genuine crashes, where fail-closed-with-generic-message is correct.
#
# Reference: https://docs.github.com/en/copilot/reference/hooks-reference
# See also: docs/articles/agents/COPILOT_CLI_HOOKS_SCHEMA_AND_CONTRACT.md

# Fail open if python3 isn't available — do not let a missing interpreter deny
# every tool call in the session. This check is deliberately separate from the
# python3 invocation below: python3's own exit code cannot be used to detect
# "unavailable" vs. "ran and reported a deny" (the embedded script's internal
# sys.exit(1) is its own signaling mechanism to the outer bash, unrelated to
# this outer script's own exit code — see below). A `|| RESULT=""` fallback
# here would silently swallow every real deny — see git history for the
# incident this comment documents (TM #105).
command -v python3 >/dev/null 2>&1 || exit 0

# Read the full JSON payload from stdin
INPUT=$(cat)

# Use Python for all JSON parsing and pattern matching to ensure:
#   1. Reliable JSON parsing (not brittle grep-based extraction)
#   2. Python `re` — full regex support (\s, \b, (?m), etc.) vs POSIX ERE limitations
#
# The payload is passed via an environment variable so the heredoc can supply
# the Python source without conflicting with stdin. No `set -e` and no `||`
# fallback on this assignment — RESULT's *content* (empty vs JSON), not python3's
# exit code, is what decides allow vs deny below.
RESULT=$(HOOK_INPUT="$INPUT" python3 <<'PYEOF' 2>/dev/null

import os, sys, json, re

RAW = os.environ.get("HOOK_INPUT", "")

# --- Parse input ---
try:
    data = json.loads(RAW)
except Exception:
    # Cannot parse payload — cannot determine tool name, so allow.
    sys.exit(0)

# --- Check tool name ---
tool_name = data.get("toolName", "")
WRITE_TOOLS = {"edit", "create"}
if tool_name not in WRITE_TOOLS:
    sys.exit(0)

# --- Extract content being written ---
# Fail-closed: if toolName says it's a write but we can't read the content,
# deny to avoid silently allowing a potentially harmful write.
try:
    args = data.get("toolArgs", {})
    if isinstance(args, str):
        args = json.loads(args)
    content = args.get("content") or args.get("new_str") or args.get("file_text") or ""
except Exception:
    print(json.dumps({
        "permissionDecision": "deny",
        "permissionDecisionReason": "Secret scan could not parse tool arguments for a write "
                  "operation. Review the content manually before retrying."
    }))
    sys.exit(1)

if not content:
    sys.exit(0)

# --- Secret patterns (Python re, multiline) ---
# Note: lines starting with '#' as their very first character are excluded by
# ^[^#]* patterns, but inline comments are not stripped. This is a known
# limitation — the hook is a first-pass guard, not exhaustive.
#
# Example — caught:     password=supersecret123
# Example — not caught: password=supersecret123  # inline comment (still matched)
# Example — excluded:   # password=supersecret123 (starts with #)
PATTERNS = [
    r"AKIA[0-9A-Z]{16}",                                                      # AWS access key
    r"(?i)(aws_secret_access_key)\s*[=:]\s*\S+",                              # AWS secret key
    r"ghp_[A-Za-z0-9]{36}",                                                   # GitHub PAT (classic)
    r"gho_[A-Za-z0-9]{36}",                                                   # GitHub OAuth token
    r"github_pat_[A-Za-z0-9_]{82}",                                           # GitHub fine-grained PAT
    r"(?im)^[^#]*\b(password|passwd|token|secret|api_key|apikey|access_key)\s*[=:]\s*[^\s\"'#]+",  # Generic key=value
    r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----",                        # Private keys
    r"(?m)^[^#/*>]*[a-zA-Z]+://[^:\s]+:[^@\s]+@",                            # Credentialed connection strings
]

for pattern in PATTERNS:
    if re.search(pattern, content):
        print(json.dumps({
            "permissionDecision": "deny",
            "permissionDecisionReason": "Possible secret or credential detected in file content. "
                      "Review the content and remove any sensitive values before proceeding. "
                      "Use environment variables or a secrets manager instead."
        }))
        sys.exit(1)

sys.exit(0)
PYEOF
)

# Propagate any deny output from Python. Exit 0 either way — the outer script's exit code
# is the Copilot decision-channel signal (see header contract above); it is not a crash report,
# so it must stay 0 even when RESULT carries a deny.
if [[ -n "$RESULT" ]]; then
    echo "$RESULT"
fi

exit 0
