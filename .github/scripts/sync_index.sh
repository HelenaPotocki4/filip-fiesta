#!/bin/bash

# sync_index.sh - Detect and archive stale entries in INDEX.md
# This script prevents Auto-Implementation Assistant failures by finding specs
# that are marked as "Planned" in INDEX.md but don't exist in docs/specs/pending/

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_ROOT"

echo "🔍 Checking INDEX.md synchronization..."
echo ""

# Extract all spec files marked as "Planned" from INDEX.md
PLANNED_SPECS=$(grep '| Planned |' docs/specs/pending/INDEX.md | grep -oP '\|\s*\K[A-Z_0-9]+\.md(?=\s*\|)' || true)

if [ -z "$PLANNED_SPECS" ]; then
    echo "✅ No 'Planned' specs found in INDEX.md"
    exit 0
fi

echo "📋 Checking 'Planned' specs in INDEX.md..."
echo ""

# Use temp files to track counts across loop iterations
TEMP_DIR=$(mktemp -d)
trap "rm -rf $TEMP_DIR" EXIT

echo "0" > "$TEMP_DIR/stale_count"
echo "0" > "$TEMP_DIR/found_count"
touch "$TEMP_DIR/stale_entries"

echo "$PLANNED_SPECS" | while IFS= read -r spec_file; do
    if [ -z "$spec_file" ]; then
        continue
    fi
    
    STALE_COUNT=$(cat "$TEMP_DIR/stale_count")
    FOUND_COUNT=$(cat "$TEMP_DIR/found_count")
    
    if [ -f "docs/specs/pending/$spec_file" ]; then
        echo "  ✅ $spec_file - OK"
        echo "$((FOUND_COUNT + 1))" > "$TEMP_DIR/found_count"
    else
        echo "  ❌ $spec_file - STALE (file not found)"
        echo "$((STALE_COUNT + 1))" > "$TEMP_DIR/stale_count"
        
        # Check if it's in archive
        ARCHIVED=$(find docs/specs/archive/ -name "${spec_file%.md}*" 2>/dev/null | head -n 1)
        if [ ! -z "$ARCHIVED" ]; then
            echo "     ⚠️  Found in archive: $ARCHIVED"
            echo "$spec_file|$ARCHIVED" >> "$TEMP_DIR/stale_entries"
        else
            echo "     ⚠️  Not found in archive - may need investigation"
            echo "$spec_file|NOT_FOUND" >> "$TEMP_DIR/stale_entries"
        fi
    fi
done

STALE_COUNT=$(cat "$TEMP_DIR/stale_count")
FOUND_COUNT=$(cat "$TEMP_DIR/found_count")

echo ""
echo "Summary:"
echo "  ✅ Valid: $FOUND_COUNT"
echo "  ❌ Stale: $STALE_COUNT"
echo ""

if [ $STALE_COUNT -eq 0 ]; then
    echo "✅ INDEX.md is synchronized - no action needed"
    exit 0
fi

# Found stale entries - archive them
echo "⚙️  Archiving stale entries in INDEX.md..."
echo ""

# Create a backup
BACKUP_FILE="docs/specs/pending/INDEX.md.backup-$(date +%Y%m%d-%H%M%S)"
cp docs/specs/pending/INDEX.md "$BACKUP_FILE"
echo "📦 Created backup: $BACKUP_FILE"
echo ""

# Process each stale entry
while IFS='|' read -r spec_file archived_path; do
    if [ -z "$spec_file" ]; then
        continue
    fi
    
    spec_file=$(echo "$spec_file" | xargs) # trim whitespace
    
    if [ "$archived_path" = "NOT_FOUND" ]; then
        echo "⚠️  Skipping $spec_file - not found in archive"
        continue
    fi
    
    echo "🗃️  Archiving: $spec_file"
    
    # Extract the feature description and date from archived file
    ARCHIVED_BASENAME=$(basename "$archived_path")
    IMPL_DATE=$(echo "$ARCHIVED_BASENAME" | grep -oP 'IMPLEMENTED_\K[0-9]{4}-[0-9]{2}-[0-9]{2}' || echo "Unknown")
    
    # Get the line from INDEX.md that contains this spec
    SPEC_LINE=$(grep "$spec_file" docs/specs/pending/INDEX.md | head -n 1)
    
    if [ ! -z "$SPEC_LINE" ]; then
        # Extract feature description (second column)
        FEATURE_DESC=$(echo "$SPEC_LINE" | cut -d'|' -f3 | xargs)
        
        # Remove from priority section (portable sed)
        sed "/$spec_file/d" docs/specs/pending/INDEX.md > docs/specs/pending/INDEX.md.tmp
        mv docs/specs/pending/INDEX.md.tmp docs/specs/pending/INDEX.md
        
        # Add to "Recently Completed" section if not already there
        if ! grep -q "$spec_file" docs/specs/pending/INDEX.md; then
            # Format implementation date in a portable way (GNU date vs BSD/macOS date)
            if [ "$IMPL_DATE" != "Unknown" ]; then
                if date --version >/dev/null 2>&1; then
                    # GNU date (Linux)
                    FORMATTED_DATE=$(date -d "$IMPL_DATE" +"%b %d, %Y" 2>/dev/null || echo "$IMPL_DATE")
                else
                    # BSD/macOS date
                    FORMATTED_DATE=$(date -j -f "%Y-%m-%d" "$IMPL_DATE" +"%b %d, %Y" 2>/dev/null || echo "$IMPL_DATE")
                fi
            else
                FORMATTED_DATE="$IMPL_DATE"
            fi
            
            COMPLETED_ENTRY="| $spec_file | $FEATURE_DESC | $FORMATTED_DATE | $archived_path |"
            
            # Insert after the "Recently Completed" header (portable sed)
            sed "/## Recently Completed/,/^|---|/ {
                /^|---|/ a\\
$COMPLETED_ENTRY
            }" docs/specs/pending/INDEX.md > docs/specs/pending/INDEX.md.tmp
            mv docs/specs/pending/INDEX.md.tmp docs/specs/pending/INDEX.md
        fi
        
        echo "  ✅ Moved $spec_file to Recently Completed section"
    fi
done < "$TEMP_DIR/stale_entries"

# Update timestamp (portable sed)
CURRENT_TIME=$(date -u +"%B %d, %Y (%H:%M UTC)")
sed "s/Last Updated:.*/Last Updated: $CURRENT_TIME/" docs/specs/pending/INDEX.md > docs/specs/pending/INDEX.md.tmp
mv docs/specs/pending/INDEX.md.tmp docs/specs/pending/INDEX.md

echo ""
echo "✅ INDEX.md synchronized successfully!"
echo ""
echo "📝 Changes made:"
echo "  - Removed $STALE_COUNT stale entries from priority sections"
echo "  - Added entries to 'Recently Completed' section"
echo "  - Updated timestamp"
echo ""
echo "🔄 Please review changes and commit if correct:"
echo "  git diff docs/specs/pending/INDEX.md"
echo "  git add docs/specs/pending/INDEX.md"
echo "  git commit -m 'Sync INDEX.md: archive stale entries'"
