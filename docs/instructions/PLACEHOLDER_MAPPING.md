# Template Placeholder Mapping Reference

This document maps placeholders between template, schema, and workflow inputs for the New-Project-Template initialization system.

## Quick Reference Table

| Template Placeholder                      | Schema Property                  | Workflow Input           | Auto-Set | Notes                                |
| ----------------------------------------- | -------------------------------- | ------------------------ | -------- | ------------------------------------ |
| `{{PROJECT_NAME}}`                        | `project.name`                   | `project_name`           | No       | Required                             |
| `{{PROJECT_DESCRIPTION}}`                 | `project.description`            | `project_description`    | No       | Default provided                     |
| `{{AUTHOR}}`                              | `author.name`                    | `author`                 | No       | Required                             |
| `{{AUTHOR_EMAIL}}`                        | `author.email`                   | `author_email`           | No       | Default provided                     |
| `{{GITHUB_USERNAME}}`                     | `author.github_username`         | `github_username`        | No       | Optional                             |
| `{{LANGUAGE}}` / `{{PRIMARY_LANGUAGE}}`\* | `technical.primary_language`     | `primary_language`       | No       | Required (choice)                    |
| `{{TECH_STACK}}`                          | `technical.tech_stack`           | `tech_stack`             | No       | Required                             |
| `{{FRAMEWORK}}`                           | `technical.framework`            | (derived)                | **Yes**  | Language-specific                    |
| `{{GUI_FRAMEWORK}}`                       | `technical.gui_framework`        | (derived)                | **Yes**  | Language-specific                    |
| `{{DATABASE}}`                            | `technical.database`             | `database`               | No       | Default: SQLite                      |
| `{{DATA_ACCESS}}`                         | `technical.data_access`          | (derived)                | **Yes**  | Language-specific                    |
| `{{ARCHITECTURE_PATTERN}}`                | `technical.architecture_pattern` | `architecture`           | No       | Required (choice)                    |
| `{{TEST_FRAMEWORK}}`                      | `technical.test_framework`       | (derived)                | **Yes**  | Language-specific                    |
| `{{AUTH_METHOD}}`                         | `technical.auth_method`          | (derived)                | **Yes**  | Language-specific                    |
| `{{DEPLOYMENT}}`                          | `technical.deployment`           | (derived)                | **Yes**  | Language-specific                    |
| `{{TARGET_AUDIENCE}}`                     | `context.target_audience`        | `target_audience`        | No       | Default: "users"                     |
| `{{DEPLOYMENT_MODEL}}`                    | `context.deployment_model`       | `deployment_model`       | No       | Default: "Self-Hosted"               |
| `{{DEPLOYMENT_ENVIRONMENT}}`              | `context.deployment_environment` | `deployment_environment` | No       | Default: "Desktop"                   |
| `{{PRIMARY_GOALS}}`                       | `context.primary_goals`          | `primary_goals`          | No       | Default: "reliability and usability" |
| `{{USER_PERSONAS}}`                       | `context.user_personas`          | (not in workflow)        | No       | Not currently used                   |
| `{{FEATURE_AREA_1}}`                      | `features.feature_1.area`        | (not in workflow)        | No       | Hardcoded default                    |
| `{{FEATURE_DESCRIPTION_1}}`               | `features.feature_1.description` | (not in workflow)        | No       | Hardcoded default                    |
| `{{FEATURE_AREA_2}}`                      | `features.feature_2.area`        | (not in workflow)        | No       | Hardcoded default                    |
| `{{FEATURE_DESCRIPTION_2}}`               | `features.feature_2.description` | (not in workflow)        | No       | Hardcoded default                    |
| `{{FEATURE_AREA_3}}`                      | `features.feature_3.area`        | (not in workflow)        | No       | Hardcoded default                    |
| `{{FEATURE_DESCRIPTION_3}}`               | `features.feature_3.description` | (not in workflow)        | No       | Hardcoded default                    |
| `{{FEATURE_AREA_4}}`                      | `features.feature_4.area`        | (not in workflow)        | No       | Hardcoded default                    |
| `{{FEATURE_DESCRIPTION_4}}`               | `features.feature_4.description` | (not in workflow)        | No       | Hardcoded default                    |
| `{{VERSION}}`                             | `project.version`                | (not in workflow)        | No       | Not replaced by workflow             |
| `{{LICENSE}}`                             | `metadata.license`               | (not in workflow)        | No       | Not replaced by workflow             |
| `{{DATE}}`                                | `metadata.date`                  | (not in workflow)        | No       | Not replaced by workflow             |
| `{{YEAR}}`                                | `metadata.year`                  | (not in workflow)        | No       | Not replaced by workflow             |
| `{{ENTITY_NAME}}`                         | `metadata.entity_name`           | (not in workflow)        | No       | Generic example name                 |

**Note**: `{{LANGUAGE}}` is the placeholder used in template YAML; `PRIMARY_LANGUAGE` is the YAML key name. Schema uses `primary_language` (snake_case).

## Language-Specific Auto-Set Values

When you select a primary language in the workflow, these values are automatically set:

### Python

- **Framework**: Flask or FastAPI
- **GUI Framework**: PyQt6
- **Data Access**: SQLAlchemy
- **Test Framework**: pytest
- **Auth Method**: bcrypt
- **Deployment**: PyInstaller

### C\#

- **Framework**: ASP.NET Core
- **GUI Framework**: WPF
- **Data Access**: Entity Framework Core
- **Test Framework**: xUnit
- **Auth Method**: Identity Framework
- **Deployment**: .NET Publish

### Java

- **Framework**: Spring Boot
- **GUI Framework**: JavaFX
- **Data Access**: Hibernate
- **Test Framework**: JUnit
- **Auth Method**: Spring Security
- **Deployment**: Maven/JAR

### TypeScript

- **Framework**: Node.js/Express
- **GUI Framework**: React or Electron
- **Data Access**: TypeORM
- **Test Framework**: Jest
- **Auth Method**: Passport.js
- **Deployment**: npm build

### BC AL

- **Framework**: BC Extensions v2.0
- **GUI Framework**: Business Central Web Client
- **Data Access**: AL Tables
- **Test Framework**: AL Test Tool
- **Auth Method**: BC Authentication
- **Deployment**: BC App Package

### Go

- **Framework**: Go standard library
- **GUI Framework**: Fyne
- **Data Access**: GORM
- **Test Framework**: testing package
- **Auth Method**: JWT
- **Deployment**: Go Build

### Rust

- **Framework**: Actix or Rocket
- **GUI Framework**: Tauri
- **Data Access**: Diesel
- **Test Framework**: Cargo test
- **Auth Method**: JWT
- **Deployment**: Cargo Build

## Workflow Execution Flow

```
User inputs in GitHub Actions
         ↓
[Set language-specific defaults] (Step: defaults)
         ↓
[Update configuration using sed] (Step: update config)
         ↓
copilot-instructions.md updated
         ↓
Commit directly to default branch
```

## Schema Structure

```json
{
  "project": { name, description, version },
  "author": { name, email, github_username },
  "technical": { 
    primary_language, tech_stack, framework, gui_framework,
    database, data_access, architecture_pattern, 
    test_framework, auth_method, deployment 
  },
  "context": { 
    target_audience, deployment_model, 
    deployment_environment, primary_goals, user_personas 
  },
  "features": { 
    feature_1: { area, description },
    feature_2: { area, description },
    feature_3: { area, description },
    feature_4: { area, description }
  },
  "options": { needs_localization },
  "metadata": { license, year, date, entity_name }
}
```

## Adding New Placeholders

To add a new placeholder:

1. **Add to template** (`copilot-instructions.md`):

   ```yaml
   NEW_PLACEHOLDER: "{{NEW_PLACEHOLDER}}"
   ```

1. **Add to schema** (`template-config.schema.json`):

   ```json
   "appropriate_section": {
     "new_property": {
       "type": "string",
       "description": "Description here"
     }
   }
   ```

1. **Add to config** (`template-config.json`):

   ```json
   "appropriate_section": {
     "new_property": "{{NEW_PLACEHOLDER}}"
   }
   ```

1. **Add to workflow** (`initialize-copilot-instructions-plan-b.yml`):

   ```yaml
   inputs:
     new_input:
       description: 'Description'
       required: false
       type: string
   ```

   And in sed section:

   ```bash
   sed -i "s/^NEW_PLACEHOLDER: .*/NEW_PLACEHOLDER: \"$(escape_sed \"${{ github.event.inputs.new_input }}\")\"/" "$FILE"
   ```

1. **Run validation**:

   ```bash
   python .github/scripts/validate-template-config.py
   ```

## Troubleshooting

### Placeholder Not Replaced

- Check spelling matches exactly (case-sensitive)
- Verify workflow input is passed to sed command
- Check sed escape function handles special characters

### Schema Validation Failed

- Run: `python .github/scripts/validate-template-config.py`
- Check all placeholders have corresponding schema properties
- Verify property names match (snake_case in schema, UPPER_CASE in template)

### Workflow Fails

- Check sed syntax (patterns must match line start: `^KEY:`)
- Verify escape_sed function is called for all dynamic values
- Test locally with actual values containing special characters

## Related Files

- **Template**: `.github/copilot-instructions.md`
- **Schema**: `.github/template-config.schema.json`
- **Config**: `.github/template-config.json`
- **Workflow**: `.github/workflows/initialize-copilot-instructions-plan-b.yml`
- **Validation**: `.github/scripts/validate-template-config.py`

## Last Updated

January 2026 - Version 1.0.0
