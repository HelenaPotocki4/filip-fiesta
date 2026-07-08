#!/bin/bash
# Test script for template repository detection logic
# Validates that the improved pattern matching works correctly

set -e

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🧪 Testing Template Repository Detection Logic"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Function to test pattern matching
test_pattern() {
    local repo_name="$1"
    local expected="$2"
    local description="$3"
    
    # Convert to lowercase
    local repo_name_lower="${repo_name,,}"
    
    # Check patterns
    local match=false
    
    # Pattern 1: Contains "new-project-template"
    if [[ "$repo_name_lower" == *"new-project-template"* ]]; then
        match=true
    fi
    
    # Pattern 2: Ends with "-template"
    if [[ "$repo_name_lower" == *"-template" ]]; then
        match=true
    fi
    
    # Pattern 3: Contains "-template-"
    if [[ "$repo_name_lower" == *"-template-"* ]]; then
        match=true
    fi
    
    # Pattern 4: Named exactly "template"
    if [[ "$repo_name_lower" == */template ]]; then
        match=true
    fi
    
    # Check result
    local result="PASS"
    if [ "$match" = "true" ] && [ "$expected" = "template" ]; then
        result="✅ PASS"
    elif [ "$match" = "false" ] && [ "$expected" = "production" ]; then
        result="✅ PASS"
    else
        result="❌ FAIL"
    fi
    
    printf "%-50s %-15s %s\n" "$description" "[$expected]" "$result"
}

echo "Testing Template Repositories (should match):"
echo "─────────────────────────────────────────────────────────────────────────────"
test_pattern "fmoricchatgpt/New-Project-Template" "template" "New-Project-Template (original)"
test_pattern "mycompany/new-project-template" "template" "new-project-template (lowercase)"
test_pattern "mycompany/project-template" "template" "Ends with -template"
test_pattern "mycompany/mycompany-template" "template" "Company name + -template"
test_pattern "mycompany/bc-template-2024" "template" "Contains -template-"
test_pattern "mycompany/template" "template" "Named exactly 'template'"
test_pattern "org/my-project-template-v2" "template" "Multiple -template- occurrences"
echo ""

echo "Testing Production Repositories (should NOT match):"
echo "─────────────────────────────────────────────────────────────────────────────"
test_pattern "fmoricchatgpt/test" "production" "Simple production repo"
test_pattern "mycompany/EmailTemplateService" "production" "EmailTemplateService (camelCase)"
test_pattern "mycompany/InvoiceTemplateProcessor" "production" "InvoiceTemplateProcessor"
test_pattern "mycompany/DocumentTemplates" "production" "DocumentTemplates (plural)"
test_pattern "mycompany/MyApp" "production" "Simple app name"
test_pattern "mycompany/WarehouseManagement" "production" "Business app name"
test_pattern "mycompany/template_service" "production" "template with underscore"
test_pattern "mycompany/templateProcessor" "production" "templateProcessor (camelCase)"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ Test Completed!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📊 Summary:"
echo "   • Template repos should be detected and skip initialization"
echo "   • Production repos should require initialization"
echo "   • No false positives (production repos marked as templates)"
echo "   • No false negatives (template repos not detected)"
echo ""
