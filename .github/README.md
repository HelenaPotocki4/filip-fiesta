# GitHub Configuration Template

This directory contains generic template files for GitHub Copilot configuration.

## Files

### copilot-instructions.md

**Comprehensive, language-agnostic GitHub Copilot instructions template** (~1,940 lines)

This is a fully generic version of the BOS-Retail project's copilot-instructions.md, designed to be customized for any software project.

#### Key Features

- **Generic & Customizable**: All project-specific content replaced with placeholders
- **Multi-Language Support**: Examples for Python, C#, Java, TypeScript, AL Language, and more
- **Comprehensive Coverage**: All essential development practices and patterns
- **Production-Ready**: Based on real-world, battle-tested instructions
- **Knowledge Base**: 50 curated patterns and best practice articles
- **7 Copilot Agents**: Developer, Reviewer, Spec Writer, Localization, Manual Writer, Workflow, Researcher
- **AI Auto-Init**: Single-command initialization via `AI_INIT.md`

#### Template Sections

1. **Pre-Work Checklist** - Session log, specs, pending updates
2. **Project Context** - Customizable project description
3. **Technical Stack** - Language-agnostic with specific examples
4. **System Architecture** - Generic patterns (MVC, Clean, Layered, etc.)
5. **Database Schema** - Generic guidelines and examples
6. **Coding Standards** - Language-specific best practices
7. **Mandatory Code Quality Checks** - Security, RBAC, validation
8. **Localization (i18n)** - Multi-language support patterns
9. **Error Handling** - Exception hierarchies and patterns
10. **Logging** - Structured logging examples
11. **Testing** - Unit, integration, E2E patterns
12. **Security** - OWASP Top 10, password hashing, validation
13. **Database Migrations** - Idempotent migration patterns
14. **Configuration Management** - Environment-specific configs
15. **Deployment Checklist** - Pre/post-deployment steps
16. **Session Hygiene** - Documentation and handoff

#### How to Use This Template

1. **Copy to your project:**
   ```bash
   cp _PROJECT_TEMPLATE/.github/copilot-instructions.md .github/copilot-instructions.md
   ```

2. **Search for TODO comments** - There are clear `<!-- TODO: ... -->` markers throughout

3. **Replace all placeholders:**
   - `{{PROJECT_NAME}}` - Your project name
   - `{{TECH_STACK}}` - Your primary technology stack
   - `{{LANGUAGE}}` - Your programming language(s)
   - `{{GUI_FRAMEWORK}}` - Your GUI framework (if applicable)
   - `{{DATABASE}}` - Your database system
   - `{{ARCHITECTURE_PATTERN}}` - Your architecture pattern
   - `{{TARGET_AUDIENCE}}` - Who will use your software
   - `{{DEPLOYMENT_MODEL}}` - How you deploy (cloud, on-prem, etc.)
   - And many more...

4. **Remove irrelevant sections** - If you don't need certain features (e.g., GUI, API, localization), remove those sections

5. **Add project-specific guidelines** - Customize with your team's conventions and practices

6. **Keep it updated** - As your project evolves, update the instructions

#### Example Customization

**Before:**
```markdown
## Project Context

This project involves developing a **{{PROJECT_NAME}}** for {{TARGET_AUDIENCE}}.
```

**After:**
```markdown
## Project Context

This project involves developing a **Task Management System** for software development teams.
```

#### Why Use This Template?

- ✅ **Saves Time**: Don't start from scratch - ~1,940 lines of proven patterns
- ✅ **Best Practices**: Based on real-world production system
- ✅ **Comprehensive**: Covers everything from coding standards to deployment
- ✅ **Language-Agnostic**: Works for Python, C#, Java, TypeScript, AL Language, and more
- ✅ **Maintainable**: Clear structure with TODOs for customization
- ✅ **Scalable**: Suitable for small projects to enterprise systems

#### Source

This template is derived from the BOS-Retail project's copilot-instructions.md (4819 lines), with all retail/POS-specific content removed and replaced with generic, reusable patterns.

**Original:** BOS-Retail/.github/copilot-instructions.md  
**Template:** _PROJECT_TEMPLATE/.github/copilot-instructions.md  
**Template Version:** 2.5.2  
**Last Updated:** May 2026

---

## Additional Files

You may want to also customize these files from the parent project:

- `copilot-agents.yml` - Agent configuration (if using custom agents)
- `MENTION_POLICY.md` - GitHub mention handling policy
- `workflows/` - GitHub Actions workflows

---

**Questions or suggestions?** Update this template based on your needs and contribute improvements back to the project template.
