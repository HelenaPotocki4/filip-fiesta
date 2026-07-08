# Template Configuration System - Quick Reference

## Before vs After

### ❌ Old Approach (Doesn't Work)

```
Initialize Workflow
      ↓
Modify .github/workflows/*.yml files
      ↓
❌ Modified workflows won't auto-execute
❌ Requires unsupported workflows: write permission
```

### ✅ New Approach (Works!)

```
Initialize Workflow
      ↓
Update .github/template-config.json
      ↓
✅ Config updated successfully
✅ Works with default GITHUB_TOKEN
✅ No special permissions needed
```

## Quick Start

### 1. Check if template is initialized

```bash
python .github/scripts/update_template_config.py --check-initialized
```

### 2. Initialize template

```bash
python .github/scripts/update_template_config.py \
  --project-name "MyProject" \
  --author "John Doe" \
  --author-email "john@example.com" \
  --language "Python" \
  --mark-initialized
```

### 3. Query configuration

```bash
# Get project name
python .github/scripts/update_template_config.py --get project.name

# Get author
python .github/scripts/update_template_config.py --get author.name

# Display all config
python .github/scripts/update_template_config.py --display
```

## Configuration File Structure

```json
{
  "template": {
    "initialized": false,
    "initialization_date": null
  },
  "project": {
    "name": "{{PROJECT_NAME}}",
    "description": "{{PROJECT_DESCRIPTION}}",
    "version": "{{VERSION}}"
  },
  "author": {
    "name": "{{AUTHOR}}",
    "email": "{{AUTHOR_EMAIL}}",
    "github_username": "{{GITHUB_USERNAME}}"
  },
  "technical": {
    "language": "{{PROGRAMMING_LANGUAGE}}",
    "tech_stack": "{{TECH_STACK}}",
    "database": "{{DATABASE}}",
    ...
  }
}
```

## Integration with Workflows

### In initialize-repository.yml

**Replace this** (old approach):
```yaml
- name: Replace placeholders
  run: |
    find . -type f -name "*.md" \
      -exec sed -i "s/{{PROJECT_NAME}}/${{ inputs.project_name }}/g" {} +
```

**With this** (new approach):
```yaml
- name: Update template configuration
  run: |
    python .github/scripts/update_template_config.py \
      --project-name "${{ inputs.project_name }}" \
      --author "${{ inputs.author }}" \
      --author-email "${{ inputs.author_email }}" \
      --language "${{ inputs.primary_language }}" \
      --mark-initialized
```

### Reading Config Values in Workflows

```yaml
- name: Read configuration
  id: config
  run: |
    PROJECT_NAME=$(python .github/scripts/update_template_config.py --get project.name)
    AUTHOR=$(python .github/scripts/update_template_config.py --get author.name)
    echo "project_name=$PROJECT_NAME" >> $GITHUB_OUTPUT
    echo "author=$AUTHOR" >> $GITHUB_OUTPUT

- name: Use values
  run: |
    echo "Project: ${{ steps.config.outputs.project_name }}"
    echo "Author: ${{ steps.config.outputs.author }}"
```

## Python Integration

```python
#!/usr/bin/env python3
import json
from pathlib import Path

# Load config
config = json.load(open('.github/template-config.json'))

# Use values
project_name = config['project']['name']
author_name = config['author']['name']
language = config['technical']['language']

print(f"{project_name} by {author_name} ({language})")
```

## Why This Approach?

### GitHub Actions Security Restriction

- ❌ Workflows cannot create and auto-execute new workflow files
- ❌ Modified `.github/workflows/*.yml` won't execute if created by GITHUB_TOKEN
- ✅ Modified `.github/template-config.json` works perfectly

### Benefits

| Feature | Old Approach | New Approach |
|---------|-------------|--------------|
| Works with GITHUB_TOKEN | ❌ No | ✅ Yes |
| Requires workflows: write | ❌ Yes | ✅ No |
| Workflow name display | ❌ Broken | ✅ Fixed |
| Centralized config | ❌ No | ✅ Yes |
| Version controlled | ✅ Yes | ✅ Yes |
| Easy to query | ❌ No | ✅ Yes |

## Documentation

- **Full Guide**: `docs/TEMPLATE_CONFIG_SYSTEM.md`
- **Script Reference**: `.github/scripts/README.md`
- **Implementation**: `docs/cleanup-reports/WORKFLOW_NAMES_FIX_IMPLEMENTATION.md`

---

**Version**: 1.0.0  
**Status**: ✅ Ready to use
