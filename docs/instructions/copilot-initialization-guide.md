# Copilot Project Initialization Guide

> **⚡ Quickest way**: Tell your AI assistant `Read 'docs/instructions/AI_INIT.md' and initialize this project.`
> See [AI_INIT.md](AI_INIT.md) for the self-contained AI initialization prompt.

## Overview

This guide documents the process for initializing GitHub Copilot configuration for a new project based on the ISSUE_TEMPLATE approach.

## Initialization Process

### Step 1: Locate Configuration Files

Find the copilot configuration files in your project:

```
<project-root>/.github/copilot-instructions.md
<project-root>/.github/copilot-agents.yml
```

### Step 2: Analyze Project Metadata

Examine these files to understand the project:

#### For Business Central AL Projects:

- **app.json** - Contains:
  - `name`: Project name
  - `publisher`: Author/organization
  - `version`: Current version
  - `brief`: Short description
  - `description`: Full description
  - `dependencies`: Technology dependencies
  - `idRanges`: Object ID ranges

#### For Other Project Types:

- **package.json** (Node.js/TypeScript)
- **requirements.txt** + **setup.py** (Python)
- **pom.xml** / **build.gradle** (Java)
- **Cargo.toml** (Rust)
- **go.mod** (Go)
- \***.csproj** (C#/.NET)

#### Additional Context Files:

- **README.md** - Project overview, features, architecture
- **src/** folder structure - Understanding feature modules

### Step 3: Extract Configuration Values

Based on the ISSUE_TEMPLATE format, gather these values:

#### Core Project Information:

```yaml
PROJECT_NAME: "Extracted from app.json 'name' or package metadata"
PROJECT_DESCRIPTION: "Extracted from app.json 'description' or README"
AUTHOR: "Extracted from 'publisher' or 'author' field"
AUTHOR_EMAIL: "Developer email (if available)"
GITHUB_USERNAME: "Repository owner"
```

#### Technology Stack:

```yaml
PRIMARY_LANGUAGE: "BC AL | Python | C# | Java | TypeScript | Go | Rust"
TECH_STACK: "List key technologies, frameworks, libraries"
FRAMEWORK: "Main framework (e.g., BC Extensions v2.0, React, Django)"
GUI_FRAMEWORK: "UI framework if applicable"
DATABASE: "Database system (SQL Server, PostgreSQL, MongoDB, etc.)"
DATA_ACCESS: "ORM or data access layer (e.g., AL Tables, Entity Framework)"
ARCHITECTURE_PATTERN: "Layered | Clean | MVC | MVVM | Microservices"
TEST_FRAMEWORK: "Testing framework used"
AUTH_METHOD: "Authentication method"
DEPLOYMENT: "Deployment method/package format"
```

#### Project Context:

```yaml
TARGET_AUDIENCE: "Who uses this software"
DEPLOYMENT_MODEL: "How it's deployed"
DEPLOYMENT_ENVIRONMENT: "Where it runs"
PRIMARY_GOALS: "Main objectives of the project"
```

#### Feature Areas (4 main areas):

```yaml
FEATURE_AREA_1: "Feature category name"
FEATURE_DESCRIPTION_1: "What this feature does"
FEATURE_AREA_2: "..."
FEATURE_DESCRIPTION_2: "..."
FEATURE_AREA_3: "..."
FEATURE_DESCRIPTION_3: "..."
FEATURE_AREA_4: "..."
FEATURE_DESCRIPTION_4: "..."
```

#### Optional Settings:

```yaml
NEEDS_LOCALIZATION: true/false
VERSION: "Current version from metadata"
LICENSE: "MIT | Proprietary | Apache-2.0 | etc."
```

### Step 4: Create Backup

**ALWAYS** create a backup before making changes:

```powershell
Copy-Item ".github/copilot-instructions.md" ".github/copilot-instructions.md.backup"
```

### Step 5: Update Configuration

Replace the YAML configuration block in `copilot-instructions.md`:

1. Locate the section between:

   ````
   ## 📋 Project Configuration

   ```yaml
   # === CORE PROJECT INFORMATION ===
   ...
   ````

1. Replace **only** the YAML block (keep the markdown headers)

1. Keep all other sections unchanged (git workflow, checklists, etc.)

### Step 6: Update Agents (Optional)

If customizing agent names in `copilot-agents.yml`:

```yaml
agents:
  spec-writer:
    name: "ProjectName Spec Writer"  # Add project name prefix
    description: "Updated description..."
    instructions_file: ".github/agents/spec-writer-agent.md"
```

**Important**: Do NOT modify agent instruction files (\*.md in .github/agents/) - they remain generic.

## Language-Specific Defaults

### BC AL Projects:

```yaml
PRIMARY_LANGUAGE: "BC AL"
TECH_STACK: "AL Language, Business Central Extensions v2.0, BC Platform X.0+"
FRAMEWORK: "BC Extensions v2.0"
GUI_FRAMEWORK: "Business Central Web Client"
DATABASE: "SQL Server (BC managed)"
DATA_ACCESS: "AL Tables"
TEST_FRAMEWORK: "AL Test Tool"
AUTH_METHOD: "BC Authentication"
DEPLOYMENT: "BC App Package (.app)"
```

### Python Projects:

```yaml
PRIMARY_LANGUAGE: "Python"
TECH_STACK: "Python 3.x, [GUI Framework], [ORM], [Key Libraries]"
FRAMEWORK: "Django | Flask | FastAPI | PyQt6"
GUI_FRAMEWORK: "PyQt6 | Tkinter | Web UI"
DATABASE: "PostgreSQL | SQLite | MySQL"
DATA_ACCESS: "SQLAlchemy | Django ORM"
TEST_FRAMEWORK: "pytest | unittest"
DEPLOYMENT: "PyInstaller | Docker | pip package"
```

### C# Projects:

```yaml
PRIMARY_LANGUAGE: "C#"
TECH_STACK: ".NET 8.0+, [Framework], [Key Libraries]"
FRAMEWORK: "ASP.NET Core | WPF | Blazor"
GUI_FRAMEWORK: "WPF | Blazor | Windows Forms"
DATABASE: "SQL Server | PostgreSQL"
DATA_ACCESS: "Entity Framework Core"
TEST_FRAMEWORK: "xUnit | NUnit | MSTest"
DEPLOYMENT: ".NET Publish | Docker"
```

### TypeScript Projects:

```yaml
PRIMARY_LANGUAGE: "TypeScript"
TECH_STACK: "TypeScript 5.x, React | Vue | Angular, [Key Libraries]"
FRAMEWORK: "React | Next.js | Electron"
GUI_FRAMEWORK: "React | Material-UI | Electron"
DATABASE: "PostgreSQL | MongoDB | SQLite"
DATA_ACCESS: "TypeORM | Prisma"
TEST_FRAMEWORK: "Jest | Vitest"
DEPLOYMENT: "npm build | Docker | Electron Builder"
```

## EDocBET.code Example (Reference)

### Source Data:

**From app.json:**

```json
{
  "name": "BE-terna E-Document Integrations",
  "publisher": "BE-terna",
  "version": "27.0.40242.0",
  "brief": "Seamless electronic document integration...",
  "description": "Effortlessly exchange electronic documents...",
  "dependencies": [
    {
      "name": "E-Document Core",
      "publisher": "Microsoft"
    }
  ],
  "idRanges": [{"from": 13067275, "to": 13067324}]
}
```

**From README.md:**

- Session log codes (HTTP 200, 201, error handling)
- Preprocessor symbols (DBG, CLSOBS)
- Password handling specifics

**From src/ structure:**

- EDocumentServiceIntegration
- FormatReader
- ExtendedObject
- GlobalObject

### Resulting Configuration:

```yaml
PROJECT_NAME: "BE-terna E-Document Integrations"
PROJECT_DESCRIPTION: "Seamless electronic document integration with Business Central..."
AUTHOR: "BE-terna"
PRIMARY_LANGUAGE: "BC AL"
TECH_STACK: "AL Language, Business Central Extensions v2.0, E-Document Core (Microsoft), BC Platform 27.0+"
ARCHITECTURE_PATTERN: "Layered Architecture (E-Document Service Integration)"

FEATURE_AREA_1: "E-Document Service Integration"
FEATURE_DESCRIPTION_1: "Core integration framework for connecting BC with external e-document services"
FEATURE_AREA_2: "Format Reader & Processing"
FEATURE_DESCRIPTION_2: "Reading, parsing, and processing various electronic document formats"
FEATURE_AREA_3: "HTTP Communication Handler"
FEATURE_DESCRIPTION_3: "RESTful API integration with comprehensive HTTP status handling"
FEATURE_AREA_4: "Extended Object Framework"
FEATURE_DESCRIPTION_4: "Business Central object extensions for seamless integration"

VERSION: "27.0.40242.0"
LICENSE: "Proprietary"
```

## Quick Reference Checklist

- [ ] Locate `.github/copilot-instructions.md`
- [ ] Analyze project metadata (app.json, package.json, etc.)
- [ ] Review README.md for feature descriptions
- [ ] Examine src/ folder structure
- [ ] Extract all configuration values
- [ ] Create backup: `copilot-instructions.md.backup`
- [ ] Update YAML configuration block only
- [ ] Verify: PROJECT_NAME, TECH_STACK, FEATURE_AREA_1-4
- [ ] Update VERSION from metadata
- [ ] Set appropriate LICENSE
- [ ] Optional: Update agent names in `copilot-agents.yml`

## Tips

1. **Be Accurate**: Use exact values from project metadata, not assumptions
1. **Feature Areas**: Identify 4 main feature categories from src/ folder or README
1. **Tech Stack**: Include major dependencies, not every library
1. **Keep Generic Instructions**: Only update the YAML config block, leave instructional content generic
1. **Test After**: Verify Copilot understands the project by asking basic questions

## Command to Run

For quick initialization via Copilot:

```
there is yml in @<project-root>/.github/ISSUE_TEMPLATE/initialize-project.yml 
mock run it to initialize yourself. 
Dont change data outside <copilot-folder> 
and scope of analysis is <project-source-folder>
```

## Files Modified

✅ `.github/copilot-instructions.md` - Configuration YAML block only\
✅ `.github/copilot-agents.yml` - Optional agent name customization\
❌ `.github/agents/*.md` - NEVER modify (remain generic)

______________________________________________________________________

**Last Updated**: 2026-01-30\
**Process Version**: 1.0\
**Based on**: EDocBET.code initialization
