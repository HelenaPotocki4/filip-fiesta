# 🔄 Migrating an Existing Project to Claude Code

> **For**: Projects that already have code, history, and structure — NOT fresh repos from this template.

## Overview

This guide helps you adopt Claude Code in a project that already exists. You'll add the `.claude/` infrastructure without disrupting your existing workflow.

## Quick Start (5 minutes)

If you just want Claude Code working fast:

**Linux/macOS/Git Bash:**
```bash
# 1. Copy the minimum files from this template into your project
cp -r .claude/ /path/to/your-project/.claude/
cp CLAUDE.md /path/to/your-project/CLAUDE.md
cp .mcp.json /path/to/your-project/.mcp.json
cp CLAUDE.local.md.example /path/to/your-project/CLAUDE.local.md.example

# 2. Add to .gitignore
echo "CLAUDE.local.md" >> /path/to/your-project/.gitignore
echo ".claude/settings.local.json" >> /path/to/your-project/.gitignore
```

**Windows PowerShell:**
```powershell
# 1. Copy the minimum files
Copy-Item -Recurse .claude\ \path\to\your-project\.claude\
Copy-Item CLAUDE.md, .mcp.json, CLAUDE.local.md.example \path\to\your-project\

# 2. Add to .gitignore
Add-Content \path\to\your-project\.gitignore "CLAUDE.local.md`n.claude/settings.local.json"
```

```
# 3. Open Claude Code in your project and run:
# "Read .claude/AI_INIT.md and initialize this project for Claude Code."
```

That's it. Claude will detect your stack and configure everything.

---

## Detailed Migration (Full Feature Set)

### Step 1: Assess What You Already Have

Check if your project already has any AI configuration:

| If you have... | Action |
|----------------|--------|
| `.github/copilot-instructions.md` | Keep it — Claude reads it via `includeGitInstructions` |
| `.cursorrules` | Keep it — Claude ignores it, no conflict |
| Existing `CLAUDE.md` | Back it up, replace with template version |
| `.claude/` directory | Back it up, merge with template version |
| `.mcp.json` | Merge — don't overwrite your existing servers |

### Step 2: Copy Infrastructure

**Minimum required files** (Claude Code will work with just these):

```
your-project/
├── CLAUDE.md                      ← Project memory (auto-loaded every session)
├── CLAUDE.local.md.example        ← Personal override template
├── .mcp.json                      ← MCP servers (sequential-thinking)
└── .claude/
    └── settings.json              ← Permissions, model, env
```

**Full feature set** (recommended):

```
your-project/
├── CLAUDE.md
├── CLAUDE.local.md.example
├── .mcp.json
├── AI_CONTEXT.md                  ← Optional: AI-agnostic entry point
└── .claude/
    ├── settings.json
    ├── AI_INIT.md                 ← This initialization prompt
    ├── AI_UPDATE.md               ← Maintenance/update prompt
    ├── agents/                    ← 7 specialized agents
    │   ├── developer.md
    │   ├── reviewer.md
    │   ├── spec-writer.md
    │   ├── workflow.md
    │   ├── researcher.md
    │   ├── localization.md
    │   └── manual-writer.md
    ├── rules/                     ← Rules (always-on or path-scoped)
    │   ├── agent_handoff.md       ← always-on (no globs)
    │   ├── documentation.md
    │   ├── mcp_tools.md           ← always-on (no globs)
    │   ├── security.md
    │   ├── specification.md
    │   └── testing.md
    └── skills/                    ← Reusable task workflows
        ├── initialize/SKILL.md
        ├── shutdown/SKILL.md
        ├── review/SKILL.md
        ├── create-spec/SKILL.md
        └── pre-commit/SKILL.md
```

### Step 3: Adapt CLAUDE.md for Your Project

Open `CLAUDE.md` and replace ALL `{{PLACEHOLDER}}` tokens with your project's actual values:

```markdown
## Project Overview
- **Name**: My Real Project          ← was {{PROJECT_NAME}}
- **Language**: Python                ← was {{LANGUAGE}}
- **Framework**: FastAPI              ← was {{FRAMEWORK}}
...
```

**Critical sections to customize:**

1. **Quick Commands** — Replace with YOUR actual build/test/lint commands
2. **Key File Locations** — Update paths to match YOUR directory structure
3. **Project-Specific Notes** — Add entry points, env vars, local URLs

> **Tip**: If your project doesn't have `docs/` or `docs/manuals/`, remove those rows from the Key File Locations table. Only list what actually exists.

### Step 4: Tune settings.json

Edit `.claude/settings.json`:

1. **Allow list** — Add commands specific to your project:
   ```json
   {
     "permissions": {
       "allow": [
         "Bash(git status)",
         "Bash(make *)",
         "Bash(docker compose *)",
         "Bash(python manage.py *)",
         "Bash(rails *)"
       ]
     }
   }
   ```
   *(Add only the entries relevant to your stack)*

2. **Deny list** — Review defaults, add project-specific dangerous commands:
   ```json
   {
     "permissions": {
       "deny": [
         "Bash(rm -rf *)",
         "Bash(dropdb *)",
         "Bash(kubectl delete *)"
       ]
     }
   }
   ```

3. **Model** — `"sonnet"` is a good default. Use `"opus"` for complex architectural work.

### Step 5: Handle Agents

The template agents reference `.github/agents/` via `@import`. For existing projects:

**Option A: You also have `.github/agents/`** (e.g., using GitHub Copilot)
- Agents will work as-is — they import from your canonical agent definitions
- Verify paths: `@../../.github/agents/developer-agent.md` resolves from `.claude/agents/`

**Option B: You DON'T have `.github/agents/`**
- The inline prompts in each agent file are self-sufficient (hybrid format)
- Delete or comment out the `@import` line at the bottom of each agent file
- The agent will work using only its inline instructions

**Option C: You want minimal agents**
- Keep only the agents you'll actually use (e.g., just `developer.md` and `reviewer.md`)
- Delete the rest — there's no requirement to have all 7

### Step 6: Adapt Rules for Your Project

Rules in `.claude/rules/` use `globs:` to trigger on specific file paths. Update these:

```yaml
# In .claude/rules/testing.md — change globs to match YOUR test directories
---
globs: tests/**,spec/**,__tests__/**    ← adapt to your structure
---
```

If a rule doesn't apply to your project (e.g., `specification.md` if you don't use `docs/specs/pending/`), simply delete it.

### Step 7: Update .gitignore

Add these entries to your `.gitignore`:

```gitignore
# Claude Code local files (personal, not shared)
CLAUDE.local.md
.claude/settings.local.json
```

### Step 8: Verify and Test

Run Claude Code in your project:

```
claude
> Read CLAUDE.md and verify the setup is correct. Check that all paths in Key File Locations exist, Quick Commands work, and settings.json is valid.
```

---

## What You DON'T Need

If you're migrating an existing project, you probably **don't need** these template features:

| Feature | Skip if... |
|---------|------------|
| `AI_CONTEXT.md` | You only use Claude Code (not multiple AI tools) |
| `.claude/AI_INIT.md` | You're doing manual setup (this guide) |
| `.claude/AI_UPDATE.md` | You maintain configuration manually |
| `SESSION_LOG.md` | You have your own session tracking |
| `docs/specs/pending/` | You use GitHub Issues for planning |
| Skills (`initialize`, `shutdown`) | You prefer giving instructions directly |

## Minimal Viable Setup

The absolute minimum for Claude Code to work well:

```
your-project/
├── CLAUDE.md          ← 30 lines: overview + key commands + file locations
└── .claude/
    └── settings.json  ← permissions only
```

Everything else is optional enhancement.

---

## FAQ

**Q: Will this conflict with my existing GitHub Copilot setup?**
A: No. Claude Code reads `.github/copilot-instructions.md` (via `includeGitInstructions: true`) but never modifies it. Both tools can coexist.

**Q: Do I need to change my directory structure?**
A: No. Adapt CLAUDE.md to describe YOUR structure — don't restructure your project to match the template.

**Q: What if my project uses a monorepo?**
A: Put `CLAUDE.md` and `.claude/` at the repo root. Use the Project-Specific Notes section to document sub-packages. Consider separate rules per package via `globs:` patterns.

**Q: Can I use only some agents?**
A: Yes. Keep only what's useful. `developer.md` + `reviewer.md` is a good minimal pair.

**Q: Do I need MCP servers?**
A: Sequential-thinking is optional but helpful for complex reasoning. If you don't want it, skip `.mcp.json` entirely — Claude Code works fine without MCP.

**Q: My team uses different AI tools — will this cause issues?**
A: No. `.claude/` is Claude-specific and ignored by other tools. Use `AI_CONTEXT.md` as the universal entry point if you want a single "start here" for any AI tool.
