# Application User Manuals

This directory contains user manuals for all applications in this repository.

**Last Updated**: 2026-05-28  
**Total Applications Documented**: 1

---

## 📋 Available Manuals

| Application | Description | Manual Link | Last Updated | Status |
|-------------|-------------|-------------|--------------|--------|
| Knowledge MCP Server | Local MCP server that indexes the knowledge base and exposes 5 queryable tools to any Claude Code session | [KNOWLEDGE_MCP_SERVER_MANUAL.md](KNOWLEDGE_MCP_SERVER_MANUAL.md) | 2026-05-28 | ✅ Complete |

---

## 📝 Manual Standards

All manuals in this directory follow these standards:

### Audience
- **Written for**: Non-technical end users (beginners)
- **Assumes**: ZERO technical knowledge
- **Purpose**: Enable anyone to use the application successfully

### Content Requirements
- ✅ Plain English explanations (no jargon)
- ✅ Step-by-step instructions with numbered actions
- ✅ Visual guides (ASCII art or screenshots)
- ✅ Complete example walkthroughs
- ✅ FAQ section
- ✅ Troubleshooting / Common Problems section

### Quality Standards
- **The "Grandmother Test"**: Could someone's grandmother (who doesn't use computers much) follow these instructions?
- **User-Tested**: All manuals tested with real non-technical users
- **Approved**: User confirmation that manual is clear and complete

---

## 🚫 What is NOT Documented Here

This directory is for **APPLICATION user manuals ONLY**. It does NOT include:

- ❌ Repository initialization or cloning
- ❌ Development tasks (building, testing, linting)
- ❌ CI/CD workflows or GitHub Actions  
- ❌ Configuration files or setup scripts
- ❌ Test applications or demo apps

**For developer documentation**: See `docs/development/`  
**For technical guides**: See `docs/` directory

---

## 📂 Directory Structure

```
manuals/
├── INDEX.md                       # This file - central index
├── [app-name-1]/                  # First application
│   ├── MANUAL.md                  # Markdown source (edit this)
│   ├── MANUAL.docx                # DOCX output (generated)
│   └── assets/                    # Screenshots, diagrams (optional)
├── [app-name-2]/                  # Second application
│   ├── MANUAL.md
│   └── MANUAL.docx
└── templates/                     # DOCX templates (optional)
    └── DEFAULT_TEMPLATE.docx      # If exists, used for DOCX formatting
```

---

## 🔄 Updating Manuals

### When to Update
Update manuals when:
- Application features change
- User workflow changes
- Bugs are fixed that affect user experience
- UI/UX changes
- User reports confusion or unclear steps

### How to Update
1. **Edit the Markdown**: Update `manuals/[app-name]/MANUAL.md` (source of truth)
2. **Regenerate DOCX**: If DOCX exists, regenerate from updated MD
3. **Test Changes**: Have non-technical user test updated manual
4. **Update This Index**: Update "Last Updated" date in table above
5. **Commit Changes**: Include clear description of what was updated

**⚠️ NEVER edit DOCX directly** - Always edit MD and regenerate DOCX

---

## 📞 How to Request a Manual

### For Existing Application
If an application exists but has no manual:

1. **Create an issue**: Use "Auto-generate Manual" issue template
2. **Specify application name**: Exact name of the application
3. **Provide context**: Brief description of what it does
4. **Manual Writer Agent**: Will analyze and create manual

### For New Application
When developing a new application:

1. **After implementation**: Trigger manual creation
2. **Manual Writer Agent**: Creates beginner-friendly manual
3. **User testing**: Non-technical user tests manual
4. **Iteration**: Update based on feedback
5. **Approval**: Manual marked complete after user approval

---

## 🎯 Manual Quality Checklist

Before marking a manual as "Complete":

- [ ] Application clearly identified (not repo operation or test app)
- [ ] Located in `manuals/[app-name]/` directory
- [ ] Linked in this INDEX.md
- [ ] Markdown source (MANUAL.md) exists
- [ ] All steps have clear, specific instructions
- [ ] Visual guides show what user will see
- [ ] At least one complete example walkthrough
- [ ] Common problems documented with solutions
- [ ] FAQ answers obvious questions
- [ ] No unexplained technical terms
- [ ] User-tested by non-technical person
- [ ] User approved ("ok", "looks good")
- [ ] DOCX generated (if template exists or requested)

---

## 📚 Related Resources

- **Manual Template**: `docs/test-scenarios/USER_MANUAL_TEMPLATE.md` (structure guide)
- **DOCX Templates**: `manuals/templates/` (formatting templates)
- **Manual Writer Agent**: `.github/agents/manual-writer-agent.md` (AI agent for manual creation)
- **Project Configuration**: `.github/copilot-instructions.md` (application details)

---

## 📧 Support

**For questions about manuals or applications**:
- Create an issue in the repository
- Label: `documentation` or `manual`
- Manual Writer Agent can help with updates

---

**Remember**: Great manuals make applications accessible to everyone! 🎯
