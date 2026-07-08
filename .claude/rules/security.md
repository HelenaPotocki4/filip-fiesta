---
globs:
  - "src/**"
  - "**/*.py"
  - "**/*.cs"
  - "**/*.ts"
  - "**/*.js"
  - "**/*.al"
  - "**/*.java"
  - "**/*.go"
---

# Security & Code Quality Rules

## Mandatory Pre-Commit Checks
Before committing code, verify ALL of the following:
- Imports/References: Run compiler/build and clear missing-symbol issues
- Forward References: Variables initialized before use
- RBAC: Sensitive methods start with permission checks
- Datetime: Use correct inclusive/exclusive comparisons
- Type Safety: Add type hints/annotations where supported
- Error Handling: Guard risky operations appropriately

## Security Requirements
- ALL sensitive methods MUST have permission checks at the start
- Never commit secrets or credentials to source code
- Validate all external input
- Use parameterized queries for database access
- Log security-relevant operations at appropriate levels

## Code Quality
- Use enums instead of magic strings for status values and constants
- Always prefer type-safe patterns (interfaces/protocols over runtime dispatching)
- Configure and respect language-specific static analyzers
- Externalize all user-facing text (use localization functions)
