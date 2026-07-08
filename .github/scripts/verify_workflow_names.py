#!/usr/bin/env python3
"""
Verify that all GitHub Actions workflows have valid YAML and proper names.

This script checks:
1. YAML syntax is valid
2. Each workflow has a 'name' field  
3. No unsupported permissions (like 'workflows: write')
4. Reports any issues found

Requirements:
    This script depends on the PyYAML package. Install it with:
        pip install -r scripts/requirements.txt
    or:
        pip install PyYAML

Usage:
    python scripts/verify_workflow_names.py
"""

import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("✗ PyYAML is required. Install with: pip install PyYAML")
    sys.exit(1)


def check_workflow(workflow_path):
    """Check a single workflow file for issues."""
    issues = []
    
    try:
        with open(workflow_path, 'r', encoding='utf-8') as f:
            workflow = yaml.safe_load(f)
        
        # Check if name exists
        if 'name' not in workflow:
            issues.append(f"❌ Missing 'name' field")
        else:
            name = workflow['name']
            # Check if name looks like a file path (indicates parsing issue)
            if '.github/workflows/' in name or name.endswith('.yml'):
                issues.append(f"⚠️  Name looks like file path: '{name}'")
            else:
                print(f"✅ {workflow_path.name}: '{name}'")
        
        # Check for unsupported permissions
        if 'permissions' in workflow:
            perms = workflow['permissions']
            if isinstance(perms, dict) and 'workflows' in perms:
                issues.append(f"⚠️  Uses 'workflows' permission (may not be supported)")
        
    except yaml.YAMLError as e:
        issues.append(f"❌ YAML parsing error: {e}")
    except Exception as e:
        issues.append(f"❌ Error reading file: {e}")
    
    return issues

def main():
    """Check all workflow files."""
    workflows_dir = Path('.github/workflows')
    
    if not workflows_dir.exists():
        print(f"❌ Workflows directory not found: {workflows_dir}")
        return 1
    
    workflow_files = list(workflows_dir.glob('*.yml')) + list(workflows_dir.glob('*.yaml'))
    
    if not workflow_files:
        print(f"❌ No workflow files found in {workflows_dir}")
        return 1
    
    print(f"Checking {len(workflow_files)} workflow files...\n")
    
    all_issues = {}
    for workflow_path in sorted(workflow_files):
        issues = check_workflow(workflow_path)
        if issues:
            all_issues[workflow_path.name] = issues
    
    # Report summary
    print("\n" + "="*60)
    if all_issues:
        print("⚠️  ISSUES FOUND:\n")
        for filename, issues in all_issues.items():
            print(f"{filename}:")
            for issue in issues:
                print(f"  {issue}")
            print()
        return 1
    else:
        print("✅ All workflows are valid and have proper names!")
        return 0

if __name__ == '__main__':
    sys.exit(main())
