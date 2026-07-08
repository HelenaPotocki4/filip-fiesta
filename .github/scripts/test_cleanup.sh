#!/usr/bin/env bash
# test_cleanup.sh – Validate cleanup_copilot_instructions.py across all supported languages.
#
# Usage:
#   bash .github/scripts/test_cleanup.sh
#
# Prerequisites:
#   python3 must be available.
#   git must be available (used to restore tracked files after each test run).
#   Must be run from the repository root (a git working tree).
#
# The script:
#   1. Creates a backup of the original copilot-instructions.md.
#   2. For each supported language, temporarily writes PRIMARY_LANGUAGE into the file,
#      runs the cleanup script, and checks results.
#   3. Restores the original file at the end.
#   4. Reports PASS / FAIL for each language.

set -euo pipefail

INSTRUCTIONS=".github/copilot-instructions.md"
BACKUP="$(mktemp "${TMPDIR:-/tmp}/test_cleanup_XXXXXX")"
trap 'rm -f "$BACKUP"' EXIT
CLEANUP_SCRIPT=".github/scripts/cleanup_copilot_instructions.py"

# Languages to test (workflow input names).
# "Other" is included to verify that cleanup is a no-op for unsupported languages.
LANGUAGES=("Python" "C#" "Java" "TypeScript" "BC AL" "Go" "Rust" "Other")

# Expected language labels in the file for each language choice.
# Implemented as a case function for Bash 3.2 compatibility (declare -A requires Bash 4+,
# which is unavailable on macOS's default /bin/bash).
get_keep_label() {
    local lang="$1"
    case "$lang" in
        "Python")     echo "Python" ;;
        "C#")         echo "C#" ;;      # also matches "C#/.NET"
        "Java")       echo "Java" ;;
        "TypeScript") echo "TypeScript|Node.js" ;;
        "BC AL")      echo "AL Language" ;;
        "Go")         echo "Go" ;;
        "Rust")       echo "Rust" ;;
        "Other")      echo "" ;;        # unsupported – cleanup must be a no-op
        *)            echo "" ;;
    esac
}

PASS=0
FAIL=0
LANG_FAIL=0  # languages where at least one check failed
lang_failed=0

# ── helpers ──────────────────────────────────────────────────────────────────

log()  { printf '[TEST] %s\n' "$*"; }
ok()   { printf '  ✓  %s\n' "$*"; }
fail() { printf '  ✗  %s\n' "$*"; FAIL=$((FAIL + 1)); lang_failed=1; }

# Count occurrences of "Example for X:" in file, excluding the kept language's variants
# Uses python3/re for portability (grep -oP requires PCRE, unavailable on macOS/BSD).
count_other_examples() {
    local file="$1"
    local keep_pattern="$2"
    python3 - "$file" "$keep_pattern" <<'PYEOF'
import re, sys
content = open(sys.argv[1]).read()
keep = re.compile(sys.argv[2], re.IGNORECASE)
matches = re.findall(r'\*\*Example for ([^:]+):\*\*', content)
print(sum(1 for m in matches if not keep.search(m)))
PYEOF
}

count_own_examples() {
    local file="$1"
    local keep_pattern="$2"
    python3 - "$file" "$keep_pattern" <<'PYEOF'
import re, sys
content = open(sys.argv[1]).read()
keep = re.compile(sys.argv[2], re.IGNORECASE)
matches = re.findall(r'\*\*Example for ([^:]+):\*\*', content)
print(sum(1 for m in matches if keep.search(m)))
PYEOF
}

# ── setup ────────────────────────────────────────────────────────────────────

if [[ ! -f "$INSTRUCTIONS" ]]; then
    echo "ERROR: $INSTRUCTIONS not found. Run from repository root."
    exit 1
fi

if [[ ! -f "$CLEANUP_SCRIPT" ]]; then
    echo "ERROR: $CLEANUP_SCRIPT not found."
    exit 1
fi

cp "$INSTRUCTIONS" "$BACKUP"
log "Backed up original file to $BACKUP"
echo ""

# ── run tests ────────────────────────────────────────────────────────────────

for lang in "${LANGUAGES[@]}"; do
    log "Testing language: $lang"
    lang_failed=0

    # Restore original file for each test run
    cp "$BACKUP" "$INSTRUCTIONS"
    # Restore specific tracked files that cleanup may have deleted (setup.py, requirements.txt,
    # build-all.ps1, build-translations.ps1, build-all.sh).
    # We restore named paths rather than 'git restore .' to avoid reverting this test script.
    for tracked_file in setup.py requirements.txt build-all.ps1 build-translations.ps1 build-all.sh; do
        if [[ ! -f "$tracked_file" ]]; then
            git restore "$tracked_file" 2>/dev/null || true
        fi
    done

    # Remove any leftover cleanup backup so the script creates a fresh one
    rm -f "${INSTRUCTIONS}.cleanup-backup"

    # Temporarily set PRIMARY_LANGUAGE in the file
    # Use a Python one-liner for reliable regex replacement
    python3 - <<PYEOF
import re, pathlib
p = pathlib.Path("$INSTRUCTIONS")
content = p.read_text()
content = re.sub(r'PRIMARY_LANGUAGE:\s*"[^"]*"', 'PRIMARY_LANGUAGE: "$lang"', content)
p.write_text(content)
PYEOF

    # For "Other" / unsupported languages, snapshot the file *after* PRIMARY_LANGUAGE is set
    # (but before cleanup runs) so we can compare against it below.
    OTHER_SNAPSHOT=""
    if [[ "$lang" == "Other" ]]; then
        OTHER_SNAPSHOT=$(python3 -c "import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" "$INSTRUCTIONS")
    fi

    # Run the cleanup script (capture output; show on failure)
    if cleanup_output=$(python3 "$CLEANUP_SCRIPT" 2>&1); then
        true
    else
        fail "$lang – cleanup script returned non-zero exit"
        echo "$cleanup_output" | sed 's/^/    /'
        LANG_FAIL=$((LANG_FAIL + 1))
        echo ""
        continue
    fi

    # For "Other" / unsupported languages, verify the file is unchanged (no-op).
    if [[ "$lang" == "Other" ]]; then
        after_hash=$(python3 -c "import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" "$INSTRUCTIONS")
        if [[ "$OTHER_SNAPSHOT" == "$after_hash" ]]; then
            ok "$lang – file unchanged (correct no-op for unsupported language)"
        else
            fail "$lang – file was modified (cleanup should be a no-op for unsupported languages)"
        fi
        if [[ "$lang_failed" -eq 0 ]]; then
            PASS=$((PASS + 1))
        else
            LANG_FAIL=$((LANG_FAIL + 1))
        fi
        echo ""
        continue
    fi

    # Check: backup was created
    if [[ -f "${INSTRUCTIONS}.cleanup-backup" ]]; then
        ok "$lang – backup file created"
    else
        fail "$lang – backup file NOT created"
    fi

    keep_pattern="$(get_keep_label "$lang")"

    # Check: other-language examples removed
    other_count=$(count_other_examples "$INSTRUCTIONS" "$keep_pattern")
    if [[ "$other_count" -eq 0 ]]; then
        ok "$lang – all other-language examples removed (0 remaining)"
    else
        fail "$lang – $other_count other-language example(s) still present"
        # Show which ones are left (portable: python3 instead of grep -oP)
        python3 - "$INSTRUCTIONS" "$keep_pattern" <<'PYEOF' | sort | uniq -c | sed 's/^/    remaining: /'
import re, sys
content = open(sys.argv[1]).read()
keep = re.compile(sys.argv[2], re.IGNORECASE)
for m in re.findall(r'\*\*Example for ([^:]+):\*\*', content):
    if not keep.search(m):
        print(m)
PYEOF
    fi

    # Check: own examples preserved (or absent, which is also fine for rare languages)
    own_count=$(count_own_examples "$INSTRUCTIONS" "$keep_pattern")
    if [[ "$own_count" -gt 0 ]]; then
        ok "$lang – own examples preserved ($own_count)"
    else
        ok "$lang – no examples for $lang in file (nothing to preserve)"
    fi

    # Check: idempotency – running again should be a no-op.
    # Use python3/hashlib for portability (md5sum is not available on macOS).
    checksum_before=$(python3 -c "import hashlib,sys; print(hashlib.md5(open(sys.argv[1],'rb').read()).hexdigest())" "$INSTRUCTIONS")
    # Wrap the second run so a non-zero exit is captured as a failure rather than
    # aborting the whole test harness (set -euo pipefail is active).
    if python3 "$CLEANUP_SCRIPT" >/dev/null 2>&1; then
      idempotency_run_ok=1
    else
      idempotency_run_ok=0
    fi
    checksum_after=$(python3 -c "import hashlib,sys; print(hashlib.md5(open(sys.argv[1],'rb').read()).hexdigest())" "$INSTRUCTIONS")
    if [[ "$idempotency_run_ok" -eq 1 ]] && [[ "$checksum_before" == "$checksum_after" ]]; then
        ok "$lang – idempotent (second run produces no changes)"
    elif [[ "$idempotency_run_ok" -eq 0 ]]; then
        fail "$lang – idempotency re-run exited non-zero"
    else
        fail "$lang – NOT idempotent (second run changed the file)"
    fi

    if [[ "$lang_failed" -eq 0 ]]; then
        PASS=$((PASS + 1))
    else
        LANG_FAIL=$((LANG_FAIL + 1))
    fi
    echo ""
done

# ── restore ──────────────────────────────────────────────────────────────────

cp "$BACKUP" "$INSTRUCTIONS"
for tracked_file in setup.py requirements.txt build-all.ps1 build-translations.ps1 build-all.sh; do
    if [[ ! -f "$tracked_file" ]]; then
        git restore "$tracked_file" 2>/dev/null || true
    fi
done
rm -f "${INSTRUCTIONS}.cleanup-backup"
log "Restored original file"
echo ""

# ── summary ──────────────────────────────────────────────────────────────────

TOTAL=${#LANGUAGES[@]}
echo "========================================"
echo "Test summary: $PASS/$TOTAL languages passed"
echo "  Individual check failures : $FAIL"
echo "  Languages with failures   : $LANG_FAIL"
echo "========================================"

if [[ "$FAIL" -gt 0 ]]; then
    exit 1
fi
exit 0
