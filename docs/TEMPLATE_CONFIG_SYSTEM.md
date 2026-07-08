# Template Configuration System

## Overview

This document explains the new template configuration system that solves the GitHub Actions security restriction where workflows created by `GITHUB_TOKEN` won't automatically execute.

## The Problem

**GitHub Actions Security Restriction**:
- Workflows **cannot** create and automatically execute new workflow files
- A workflow may commit a new `.github/workflows/*.yml` file, but GitHub will **not execute it** if created using the default `GITHUB_TOKEN`
- New workflows become active only after:
  - Manual trigger (`workflow_dispatch`)
  - Human-approved PR merge
  - Commit using a PAT (Personal Access Token) with `workflow` scope

**Previous Approach** (❌ Doesn't work):
```bash
# Workflows tried to directly modify workflow files
find . -type f -name "*.yml" \
  -exec sed -i "s/{{PROJECT_NAME}}/$NAME/g" {} +

# Problem: Modified workflows won't auto-execute
# Problem: Requires workflows: write permission (not supported everywhere)
```

## The Solution

**New Approach** (✅ Works):
1. Store all placeholder values in a **JSON configuration file** (`.github/template-config.json`)
2. Workflows **update the JSON config** (which is allowed)
3. Files **reference the JSON config** (instead of hardcoded placeholders)
4. Workflows remain unchanged and continue to function

### Architecture

```
┌─────────────────────────────────────────────┐
│  Initialization Workflow                    │
│  (initialize-repository.yml)                │
└──────────────┬──────────────────────────────┘
               │
               │ Updates config (allowed ✅)
               ▼
┌─────────────────────────────────────────────┐
│  .github/template-config.json               │
│  {                                          │
│    "project": {                             │
│      "name": "MyProject",                   │
│      "description": "..."                   │
│    },                                       │
│    "author": { ... },                       │
│    "technical": { ... }                     │
│  }                                          │
└──────────────┬──────────────────────────────┘
               │
               │ Read by (at runtime)
               ▼
┌─────────────────────────────────────────────┐
│  Documentation, Scripts, Agents             │
│  - README.md (refs config)                  │
│  - .github/copilot-agents.yml (refs config) │
│  - Scripts read config dynamically          │
└─────────────────────────────────────────────┘
```

## Configuration Files

### 1. `.github/template-config.json`

Main configuration file containing all placeholder values.

**Structure**:
```json
{
  "version": "1.0.0",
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
    "architecture": "{{ARCHITECTURE_PATTERN}}",
    "gui_framework": "{{GUI_FRAMEWORK}}",
    "test_framework": "{{TEST_FRAMEWORK}}"
  },
  "metadata": {
    "license": "{{LICENSE}}",
    "year": "{{YEAR}}",
    "date": "{{DATE}}"
  }
}
```

### 2. `.github/template-config.schema.json`

JSON Schema for validation (helps IDEs provide autocomplete).

### 3. `.github/scripts/update_template_config.py`

Python script to update the configuration file.

## Usage

### For Workflows

**In `initialize-repository.yml`**:
```yaml
- name: Update template configuration
  run: |
    python .github/scripts/update_template_config.py \
      --project-name "${{ inputs.project_name }}" \
      --author "${{ inputs.author }}" \
      --author-email "${{ inputs.author_email }}" \
      --language "${{ inputs.primary_language }}" \
      --tech-stack "${{ inputs.tech_stack }}" \
      --database "${{ inputs.database }}" \
      --architecture "${{ inputs.architecture }}" \
      --mark-initialized
    
    echo "✅ Template configuration updated"
```

**In `add-al-app.yml`** (for auto-initialization):
```yaml
- name: Update template configuration
  if: env.NEEDS_INIT == 'true'
  run: |
    python .github/scripts/update_template_config.py \
      --project-name "${{ inputs.project_name }}" \
      --author "${{ inputs.author }}" \
      --author-email "${{ inputs.author_email }}" \
      --language "BC AL" \
      --mark-initialized
```

### For Scripts

**Read configuration**:
```python
#!/usr/bin/env python3
import json
from pathlib import Path

# Load config
config_path = Path('.github/template-config.json')
with open(config_path) as f:
    config = json.load(f)

# Use values
project_name = config['project']['name']
author_name = config['author']['name']

print(f"Project: {project_name} by {author_name}")
```

**Or use the manager**:
```python
from scripts.update_template_config import TemplateConfigManager

manager = TemplateConfigManager()
project_name = manager.get_value('project.name')
is_initialized = manager.is_initialized()
```

### Command-Line Usage

```bash
# Check if initialized
python .github/scripts/update_template_config.py --check-initialized

# Get a specific value
python .github/scripts/update_template_config.py --get project.name

# Update configuration
python .github/scripts/update_template_config.py \
  --project-name "MyProject" \
  --author "John Doe" \
  --author-email "john@example.com" \
  --language "Python" \
  --mark-initialized

# Display entire config
python .github/scripts/update_template_config.py --display
```

## Migration Guide

### For Workflow Files

**Before**:
```yaml
- name: Replace placeholders
  run: |
    find . -type f -name "*.md" \
      ! -path "./.git/*" \
      -exec sed -i "s/{{PROJECT_NAME}}/${{ inputs.project_name }}/g" {} +
```

**After**:
```yaml
- name: Update template configuration
  run: |
    python .github/scripts/update_template_config.py \
      --project-name "${{ inputs.project_name }}" \
      --mark-initialized
```

### For Documentation Files

**Option 1: Keep placeholders** (recommended for templates):
```markdown
# {{PROJECT_NAME}} Documentation

Welcome to {{PROJECT_NAME}}!
```

**Option 2: Dynamic reading** (for runtime docs):
```python
#!/usr/bin/env python3
# generate_readme.py
import json
from pathlib import Path

config = json.load(open('.github/template-config.json'))
project_name = config['project']['name']

readme = f"""# {project_name} Documentation

Welcome to {project_name}!
"""

Path('README.md').write_text(readme)
```

### For Agent Configuration

**`.github/copilot-agents.yml` - Keep placeholders**:
```yaml
agents:
  developer:
    name: "{{PROJECT_NAME}} Developer"
    description: "Expert developer for {{PROJECT_NAME}}"
```

**Note**: These placeholders can be kept as-is. Tools that need the actual values will read from `template-config.json`.

## Benefits

✅ **No workflow execution issues**: Workflows aren't modified, so they continue to work  
✅ **No permission errors**: Don't need `workflows: write` permission  
✅ **Centralized configuration**: Single source of truth for all settings  
✅ **Version controlled**: Config changes are tracked in git  
✅ **Extensible**: Easy to add new configuration options  
✅ **Validated**: JSON schema provides validation and IDE support  
✅ **Backward compatible**: Existing placeholders still work for display purposes  

## FAQ

**Q: Do I need to replace all placeholders in all files?**  
A: No! Placeholders can remain in documentation for template distribution. The JSON config is used when actual values are needed (e.g., by scripts or workflows).

**Q: What happens to workflow files with placeholders?**  
A: Workflow files keep their placeholders for template purposes. When users initialize, the JSON config is updated instead of modifying the workflow files directly.

**Q: Can I still use `{{PROJECT_NAME}}` in documentation?**  
A: Yes! Placeholders remain valid. The JSON config provides the actual values when needed by tools.

**Q: How do I check if a template has been initialized?**  
A:
```bash
python .github/scripts/update_template_config.py --check-initialized
```

**Q: How do I read config values in a workflow?**  
A:
```yaml
- name: Read project name
  id: config
  run: |
    PROJECT_NAME=$(python .github/scripts/update_template_config.py --get project.name)
    echo "project_name=$PROJECT_NAME" >> $GITHUB_OUTPUT

- name: Use value
  run: |
    echo "Project: ${{ steps.config.outputs.project_name }}"
```

## Implementation Checklist

When adopting this system in workflows:

- [ ] Create `.github/template-config.json` with default placeholders
- [ ] Create `.github/template-config.schema.json` for validation
- [ ] Create `.github/scripts/update_template_config.py` management script
- [ ] Update `initialize-repository.yml` to use config script
- [ ] Update `add-al-app.yml` to use config script  
- [ ] Remove direct placeholder replacement from workflows
- [ ] Remove `workflows: write` permission (no longer needed)
- [ ] Update documentation to explain new system
- [ ] Test initialization workflow
- [ ] Verify config is updated correctly

## Related Documentation

- **Quick Reference**: `docs/TEMPLATE_CONFIG_QUICK_START.md`
- **Implementation**: `docs/cleanup-reports/WORKFLOW_NAMES_FIX_IMPLEMENTATION.md`
- **Copilot Instructions**: `.github/copilot-instructions.md` (section on workflows)
- **Script README**: `.github/scripts/README.md`

---

**Version**: 1.0.0  
**Last Updated**: January 25, 2026  
**Status**: ✅ Ready for implementation
