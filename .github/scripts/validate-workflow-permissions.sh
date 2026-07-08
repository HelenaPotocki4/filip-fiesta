#!/bin/bash
# Validate workflow permissions are correctly configured
# Usage: ./scripts/validate-workflow-permissions.sh

set -e

echo "🔍 Validating GitHub Actions workflow permissions..."
echo ""

ERRORS=0

# Function to check workflow has workflows: write permission
check_workflow() {
  local workflow_file=$1
  local workflow_name=$(basename "$workflow_file")
  
  echo "Checking $workflow_name..."
  
  # Check if file has permissions section
  if ! grep -q "^permissions:" "$workflow_file"; then
    echo "  ⚠️  WARNING: No permissions block found"
    return 0
  fi
  
  # Check if workflow modifies .github/workflows/ files
  # Look for common patterns: git add, sed on workflows, template replacement
  if grep -q "\.github/workflows" "$workflow_file"; then
    echo "  📝 Workflow references .github/workflows/"
    
    # Check if it has workflows: write permission
    if grep -A 5 "^permissions:" "$workflow_file" | grep -q "workflows: write"; then
      echo "  ✅ Has workflows: write permission"
    else
      echo "  ❌ MISSING workflows: write permission"
      echo "     This workflow references .github/workflows/ but lacks permission to modify it"
      ERRORS=$((ERRORS + 1))
    fi
  else
    echo "  ℹ️  Does not modify workflow files (workflows: write not required)"
  fi
  
  echo ""
}

# Check critical workflows that MUST have workflows: write
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Checking CRITICAL workflows (must have workflows: write)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

CRITICAL_WORKFLOWS=(
  ".github/workflows/initialize-repository.yml"
  ".github/workflows/add-al-app.yml"
)

for workflow in "${CRITICAL_WORKFLOWS[@]}"; do
  if [ -f "$workflow" ]; then
    check_workflow "$workflow"
  else
    echo "⚠️  WARNING: Expected workflow not found: $workflow"
    echo ""
  fi
done

# Check all other workflows
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Checking ALL workflows for proper permissions"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

for workflow in .github/workflows/*.yml; do
  # Skip if already checked in critical workflows
  skip=false
  for critical in "${CRITICAL_WORKFLOWS[@]}"; do
    if [ "$workflow" = "$critical" ]; then
      skip=true
      break
    fi
  done
  
  if [ "$skip" = false ] && [ -f "$workflow" ]; then
    check_workflow "$workflow"
  fi
done

# Validate YAML syntax
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Validating YAML syntax"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if command -v python3 &> /dev/null; then
  for workflow in .github/workflows/*.yml; do
    workflow_name=$(basename "$workflow")
    if python3 -c "import yaml; yaml.safe_load(open('$workflow'))" 2>/dev/null; then
      echo "✅ $workflow_name: Valid YAML syntax"
    else
      echo "❌ $workflow_name: INVALID YAML syntax"
      ERRORS=$((ERRORS + 1))
    fi
  done
else
  echo "⚠️  Python3 not found, skipping YAML syntax validation"
  echo "   Install Python3 to enable syntax validation"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ $ERRORS -eq 0 ]; then
  echo "✅ All validations passed!"
  exit 0
else
  echo "❌ Found $ERRORS error(s)"
  echo ""
  echo "💡 To fix permission errors:"
  echo "   1. Open the workflow file"
  echo "   2. Add to permissions block:"
  echo "      permissions:"
  echo "        contents: write"
  echo "        pull-requests: write"
  echo "        workflows: write  # ← Add this line"
  exit 1
fi
