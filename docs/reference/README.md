# 📚 AI Reference Documentation

## Overview

This directory contains learning materials and reference documentation to help any AI assistant better understand your project's domain, technologies, and specific requirements. By placing relevant documentation here, you improve AI assistants' ability to provide accurate, context-aware assistance.

---

## What to Put Here

### 1. Technology Documentation
- **Framework guides**: Specific patterns or conventions for your chosen framework
- **API documentation**: Third-party APIs, SDKs, or services you integrate with
- **Architecture diagrams**: System architecture, data flow diagrams (as markdown, images, or PlantUML)
- **Library references**: Key library documentation excerpts relevant to your project

### 2. Domain Knowledge
- **Business logic**: Industry-specific rules, calculations, or workflows
- **Terminology glossary**: Domain-specific terms and their definitions
- **Compliance requirements**: Regulatory or compliance rules (GDPR, HIPAA, SOX, etc.)
- **Business processes**: Step-by-step process documentation

### 3. Project-Specific Guides
- **Coding patterns**: Project-specific patterns or conventions not in main docs
- **Decision records**: Architecture Decision Records (ADRs)
- **Migration guides**: If migrating from legacy system, document old vs new patterns
- **Integration guides**: How to integrate with specific systems or services

### 4. Examples & Tutorials
- **Code examples**: Working examples of complex features
- **Tutorial documents**: Step-by-step guides for common tasks
- **Best practices**: Language/framework-specific best practices
- **Troubleshooting guides**: Common issues and solutions

---

## File Organization

```
docs/reference/
├── README.md (this file)
├── technology/
│   ├── framework-patterns.md
│   ├── api-references.md
│   └── library-guides.md
├── domain/
│   ├── business-rules.md
│   ├── terminology.md
│   └── compliance.md
├── architecture/
│   ├── system-architecture.md
│   ├── data-models.md
│   └── integration-patterns.md
├── examples/
│   ├── complex-feature-example.md
│   ├── integration-example.md
│   └── testing-example.md
└── references/
    ├── external-docs.md
    └── useful-links.md
```

---

## How AI Assistants Use This

When you work with AI assistants (Copilot, Claude Code, Cursor, etc.) in your repository:

1. **Context Awareness**: AI tools can reference documentation in this folder to understand your specific context
2. **Better Suggestions**: More accurate code suggestions based on your documented patterns
3. **Domain Understanding**: Better variable names, function names, and logic based on domain knowledge
4. **Consistency**: Suggestions that align with your documented conventions

---

## Best Practices

### ✅ Do

- **Keep it focused**: Only include documentation directly relevant to development
- **Use markdown**: Easier for AI tools to parse and understand
- **Update regularly**: Keep documentation current with code changes
- **Be specific**: Include concrete examples and code snippets
- **Use clear structure**: Well-organized headings and sections
- **Include context**: Explain "why" not just "what"

### ❌ Don't

- **Avoid duplicates**: Don't copy docs that are already in main `docs/` folders
- **No sensitive data**: Never include passwords, keys, or confidential information
- **Avoid large files**: Keep individual files under 500KB for best performance
- **Skip generic content**: Don't include basic language/framework docs (AI tools already know those)

---

## Example: Adding AL Language Learning Material

For AL Language (Business Central) development, you might add:

### `docs/reference/technology/al-business-central.md`
```markdown
# AL Language Business Central Patterns

## Custom Number Series Pattern
When implementing number series in BC:

[code example]

## Extension Object Naming
Our convention for extension objects:
- Tables: `[AppPrefix]_[ObjectName]` (e.g., `MYAPP_Customer`)
- Pages: `[AppPrefix]_[ObjectName]` (e.g., `MYAPP_CustomerCard`)

[more examples]
```

### `docs/reference/domain/retail-business-rules.md`
```markdown
# Retail Business Rules

## Discount Calculation Logic
1. Member discounts apply before promotional discounts
2. Maximum discount per transaction: 50%
3. Discounts don't stack beyond 3 levels

[specific formulas and code examples]
```

---

## Template for New Documents

When creating a new learning document, use this template:

```markdown
# [Topic Name]

## Purpose
Brief description of what this document covers and why it's important.

## Key Concepts
- Concept 1: Definition
- Concept 2: Definition

## Examples

### Example 1: [Specific Use Case]
Description...

[code snippet]

### Example 2: [Another Use Case]
Description...

[code snippet]

## Common Patterns
Pattern 1...
Pattern 2...

## Pitfalls to Avoid
1. [Pitfall]: [Explanation]
2. [Pitfall]: [Explanation]

## References
- [External link or doc reference]
- [Related internal doc]
```

---

## Integration with Main Documentation

This folder complements (not replaces) the main documentation structure:

- **`.github/copilot-instructions.md`**: General development guidelines and patterns
- **`docs/development/`**: Development setup, architecture, standards
- **`docs/user-guide/`**: End-user documentation
- **`docs/reference/`**: ⭐ Additional context for AI assistants (this folder)

Think of this as your "AI assistant's reference library" - focused, practical, and project-specific.

---

## Getting Started

### Step 1: Identify Knowledge Gaps
Where does your AI assistant struggle? What domain knowledge does it lack?

### Step 2: Create Focused Documents
Start with 2-3 small, focused documents addressing those gaps.

### Step 3: Test and Iterate
Work with your AI assistant and see if suggestions improve. Refine documentation as needed.

### Step 4: Grow Gradually
Add more documentation over time as you identify additional needs.

---

## Example Scenarios

### Scenario 1: Industry-Specific Calculations
If your project involves complex financial calculations specific to your industry:
→ Create `docs/reference/domain/calculation-rules.md` with formulas and examples

### Scenario 2: Legacy System Migration
If migrating from a legacy system with unique patterns:
→ Create `docs/reference/references/legacy-to-new-mapping.md` documenting the translation

### Scenario 3: Third-Party API Integration
If integrating with a less-common API:
→ Create `docs/reference/technology/[api-name]-integration.md` with patterns and examples

### Scenario 4: Custom Framework Extensions
If you've extended a framework in unique ways:
→ Create `docs/reference/technology/framework-extensions.md` documenting your extensions

---

## Maintenance

### Regular Review
- **Monthly**: Review and update documentation for accuracy
- **After major changes**: Update docs when architecture or patterns change
- **On team feedback**: Add docs when team members struggle with AI suggestions

### Documentation Lifecycle
1. **Draft**: Initial version, may have gaps
2. **Review**: Team reviews and provides feedback
3. **Active**: Current and actively used
4. **Archive**: If pattern/technology is deprecated, move to `docs/archive/`

---

## Need Help?

- **Main docs guidelines**: See main `README.md` for overall documentation standards
- **Copilot instructions**: See `.github/copilot-instructions.md` for agent configuration
- **Questions**: Create an issue with `[DOCS]` prefix

---

**Remember**: The goal is to make your AI assistant a more effective pair programmer by giving it the context it needs to understand YOUR specific project, not generic programming knowledge.

**Last Updated**: January 23, 2026
