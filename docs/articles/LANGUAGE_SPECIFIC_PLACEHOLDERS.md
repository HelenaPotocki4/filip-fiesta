# Language-Specific Placeholder Handling

**Doc Type**: Knowledge

**Version**: 1.0.0\
**Last Updated**: January 23, 2026

______________________________________________________________________

## Overview

This document explains how the **Initialize Repository** workflow handles placeholders differently for each programming language. Not all technologies use the same concepts, so placeholder values are adapted appropriately.

______________________________________________________________________

## Core Principle

**Different technologies have different architectural patterns and tooling.**

For example:

- Python uses **PyQt6** for desktop GUI
- C# uses **WPF** for desktop GUI
- AL Language uses **Business Central Web Client** (built-in, not selectable)
- TypeScript might use **React** for web UI

The initialization workflow automatically selects appropriate defaults based on the language chosen.

______________________________________________________________________

## Placeholder Categories

### Always Applicable (All Languages)

These placeholders apply to every project regardless of language:

- `{{PROJECT_NAME}}` - Your project's name
- `{{PROJECT_DESCRIPTION}}` - Brief description
- `{{AUTHOR}}` - Author name
- `{{AUTHOR_EMAIL}}` - Author email
- `{{GITHUB_USERNAME}}` - GitHub username
- `{{VERSION}}` - Version number
- `{{LICENSE}}` - License type
- `{{YEAR}}` - Current year
- `{{DATE}}` - Current date

### Language-Dependent (Conditional)

These placeholders get different values depending on the language:

- `{{GUI_FRAMEWORK}}` - GUI/UI framework
- `{{ORM_FRAMEWORK}}` / `{{DATA_ACCESS}}` - Database access method
- `{{TEST_FRAMEWORK}}` - Testing framework
- `{{CODING_STANDARDS}}` - Code style guide
- `{{BUILD_TOOL}}` - Build/compilation tool
- `{{FRAMEWORK}}` - Base framework/runtime

______________________________________________________________________

## Language-Specific Mappings

### Python

| Placeholder            | Default Value      |
| ---------------------- | ------------------ |
| `{{GUI_FRAMEWORK}}`    | PyQt6              |
| `{{ORM_FRAMEWORK}}`    | SQLAlchemy         |
| `{{DATA_ACCESS}}`      | SQLAlchemy ORM     |
| `{{TEST_FRAMEWORK}}`   | pytest             |
| `{{CODING_STANDARDS}}` | PEP 8              |
| `{{BUILD_TOOL}}`       | pip                |
| `{{FRAMEWORK}}`        | Python Application |

**Notes**:

- Traditional desktop/CLI application patterns
- Standard ORM for database access
- Well-established testing ecosystem

______________________________________________________________________

### C# / .NET

| Placeholder            | Default Value                   |
| ---------------------- | ------------------------------- |
| `{{GUI_FRAMEWORK}}`    | WPF                             |
| `{{ORM_FRAMEWORK}}`    | Entity Framework Core           |
| `{{DATA_ACCESS}}`      | Entity Framework Core           |
| `{{TEST_FRAMEWORK}}`   | xUnit                           |
| `{{CODING_STANDARDS}}` | Microsoft C# Coding Conventions |
| `{{BUILD_TOOL}}`       | dotnet                          |
| `{{FRAMEWORK}}`        | .NET 8.0                        |

**Notes**:

- Desktop (WPF) or web (Blazor) applications
- Entity Framework is the standard ORM
- Strong typing and async patterns

______________________________________________________________________

### Java

| Placeholder            | Default Value           |
| ---------------------- | ----------------------- |
| `{{GUI_FRAMEWORK}}`    | JavaFX                  |
| `{{ORM_FRAMEWORK}}`    | Hibernate               |
| `{{DATA_ACCESS}}`      | Hibernate/JPA           |
| `{{TEST_FRAMEWORK}}`   | JUnit                   |
| `{{CODING_STANDARDS}}` | Google Java Style Guide |
| `{{BUILD_TOOL}}`       | Maven                   |
| `{{FRAMEWORK}}`        | Spring Boot             |

**Notes**:

- Enterprise application patterns
- JPA/Hibernate for ORM
- Maven or Gradle for builds

______________________________________________________________________

### TypeScript / Node.js

| Placeholder            | Default Value                 |
| ---------------------- | ----------------------------- |
| `{{GUI_FRAMEWORK}}`    | React                         |
| `{{ORM_FRAMEWORK}}`    | TypeORM                       |
| `{{DATA_ACCESS}}`      | TypeORM/Prisma                |
| `{{TEST_FRAMEWORK}}`   | Jest                          |
| `{{CODING_STANDARDS}}` | Airbnb JavaScript Style Guide |
| `{{BUILD_TOOL}}`       | npm                           |
| `{{FRAMEWORK}}`        | Node.js                       |

**Notes**:

- Web-first (React, Angular, Vue)
- Modern ORM options (TypeORM, Prisma)
- npm/yarn package management

______________________________________________________________________

### BC AL (Business Central)

| Placeholder            | Default Value                            |
| ---------------------- | ---------------------------------------- |
| `{{GUI_FRAMEWORK}}`    | Business Central Web Client (Built-in)   |
| `{{ORM_FRAMEWORK}}`    | N/A (AL Tables & Table Extensions)       |
| `{{DATA_ACCESS}}`      | AL Language (Tables, Records, RecordRef) |
| `{{TEST_FRAMEWORK}}`   | AL Test Codeunits                        |
| `{{CODING_STANDARDS}}` | Microsoft AL Coding Guidelines           |
| `{{BUILD_TOOL}}`       | AL Compiler (alc.exe)                    |
| `{{FRAMEWORK}}`        | Business Central Extensions v2.0+        |

**Notes**:

- **Unique architecture** - Business Central has built-in UI/data layers
- **No traditional GUI framework** - Uses BC Web Client (not selectable)
- **No traditional ORM** - AL Tables are the data model
- **Built-in testing framework** - AL Test Codeunits
- Follows Microsoft's AL Language patterns

**Why AL is Different**:

- BC is an ERP platform with its own architecture
- UI is rendered by BC Web Client automatically
- Data model defined through AL Tables (not mapped via ORM)
- Extensions add functionality to base application

______________________________________________________________________

### Go

| Placeholder            | Default Value          |
| ---------------------- | ---------------------- |
| `{{GUI_FRAMEWORK}}`    | Fyne                   |
| `{{ORM_FRAMEWORK}}`    | GORM                   |
| `{{DATA_ACCESS}}`      | GORM                   |
| `{{TEST_FRAMEWORK}}`   | testing package        |
| `{{CODING_STANDARDS}}` | Go Conventions (gofmt) |
| `{{BUILD_TOOL}}`       | go build               |
| `{{FRAMEWORK}}`        | Go Standard Library    |

**Notes**:

- Minimalist, standard library first
- GORM for database access
- Built-in testing package

______________________________________________________________________

### Rust

| Placeholder            | Default Value              |
| ---------------------- | -------------------------- |
| `{{GUI_FRAMEWORK}}`    | Tauri                      |
| `{{ORM_FRAMEWORK}}`    | Diesel                     |
| `{{DATA_ACCESS}}`      | Diesel ORM                 |
| `{{TEST_FRAMEWORK}}`   | Cargo test                 |
| `{{CODING_STANDARDS}}` | Rust Style Guide (rustfmt) |
| `{{BUILD_TOOL}}`       | cargo                      |
| `{{FRAMEWORK}}`        | Rust                       |

**Notes**:

- Systems programming focus
- Tauri for modern desktop apps
- Cargo for everything

______________________________________________________________________

## Handling "Other" Languages

If you select **"Other"** as the language, placeholders get neutral values:

```json
{{GUI_FRAMEWORK}}      → [Specify GUI framework]
{{ORM_FRAMEWORK}}      → [Specify ORM framework]
{{TEST_FRAMEWORK}}     → [Specify test framework]
{{CODING_STANDARDS}}   → [Specify coding style]
```

You'll need to manually replace these after initialization.

______________________________________________________________________

## Examples of Adaptation

### Example 1: Python vs AL Language

**Python Project**:

```yaml
GUI_FRAMEWORK: PyQt6
DATA_ACCESS: SQLAlchemy ORM
```

→ Traditional desktop application with ORM

**AL Project**:

```yaml
GUI_FRAMEWORK: Business Central Web Client (Built-in)
DATA_ACCESS: AL Language (Tables, Records, RecordRef)
```

→ Business Central extension with built-in UI/data

### Example 2: Desktop vs Web

**C# Desktop**:

```yaml
GUI_FRAMEWORK: WPF
```

**TypeScript Web**:

```yaml
GUI_FRAMEWORK: React
```

Same placeholder, different context-appropriate value.

______________________________________________________________________

## Customization

If the auto-selected defaults don't match your needs, you can:

1. **Provide custom values during workflow run**

   - Fill in the optional "GUI Framework" field
   - Override with your choice

1. **Manually edit after initialization**

   - Review the PR created by the workflow
   - Make adjustments before merging
   - Search for the placeholder and replace again

1. **Use the Python script with custom config**

   ```yaml
   replacements:
     '{{GUI_FRAMEWORK}}': 'My Custom Framework'
   ```

______________________________________________________________________

## Best Practices

### For Template Maintainers

1. **Add new languages** to the workflow's case statement
1. **Research appropriate defaults** for that language
1. **Document language-specific patterns** in this file
1. **Test with actual projects** in that language

### For Template Users

1. **Choose the right language** from the dropdown
1. **Review auto-filled values** in the workflow inputs
1. **Override if needed** using optional fields
1. **Check the PR** before merging to verify values
1. **Update documentation** if you change defaults

______________________________________________________________________

## Future Considerations

### Languages to Add

- **Kotlin** (Android/JVM)
- **Swift** (iOS/macOS)
- **Ruby** (Rails)
- **PHP** (Laravel)
- **Elixir** (Phoenix)
- **Dart** (Flutter)

### Improved Handling

- Sub-choices within languages (e.g., Python: Desktop vs Web)
- Multiple GUI options (e.g., React + Electron for desktop)
- Framework-specific templates (Spring Boot vs Micronaut)

______________________________________________________________________

## Troubleshooting

### Issue: Wrong defaults for my language

**Solution**: Use custom values in workflow inputs or edit after initialization

### Issue: My technology isn't listed

**Solution**:

1. Choose "Other"
1. Run initialization
1. Manually replace `[Specify ...]` placeholders

### Issue: Placeholder doesn't make sense for my language

**Solution**: That's expected! Replace with appropriate value or remove if not applicable

______________________________________________________________________

## Summary

The initialization workflow adapts to your technology choice, providing sensible defaults that match the patterns and tools common to that language/framework. This ensures you get a project structure that feels native to your chosen technology, not a one-size-fits-all template.

**Key Takeaway**: AL Language shows why this matters - its built-in UI/data model doesn't map to traditional GUI/ORM concepts, so we provide AL-appropriate defaults instead.

______________________________________________________________________

**See Also**:

- `docs/PLACEHOLDER_REFERENCE.md` - Complete placeholder list
- `.github/workflows/initialize-repository.yml` - Workflow implementation
- `QUICK_START.md` - How to use initialization
