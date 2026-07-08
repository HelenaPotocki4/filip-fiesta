# Teachable Moment #22: Use Skills for Specialized Context (Not Instructions Bloat)

**Date**: February 25, 2026\
**Context**: BC27 Phase F — session initialization\
**Impact**: 🟡 **EFFICIENCY** - Wrong tool for specialized context wastes context window and degrades relevance

______________________________________________________________________

## 🚨 THE PROBLEM

`copilot-instructions.md` was growing toward 2,000+ lines because specialized context (AL compilation paths, BC27 patterns, posting architecture) was embedded directly in the global instructions file. Every prompt loaded ALL of it, even when irrelevant.

______________________________________________________________________

## 🔍 ROOT CAUSE

Copilot CLI has a dedicated feature for specialized context (**skills**) that was not being used. All knowledge was dumped into global custom instructions instead of being scoped to when it's actually needed.

______________________________________________________________________

## ✅ THE SOLUTION

**Skills** (`SKILL.md` files) let Copilot load specialized context only when relevant — either automatically based on the prompt, or explicitly via `/skill-name`.

```
.github/skills/
    al-compile/SKILL.md         ← loaded when compiling
    bc27-patterns/SKILL.md      ← loaded when writing/reviewing AL
    retail-posting/SKILL.md     ← loaded when working on posting engine
```

______________________________________________________________________

## 📚 DECISION: Skills vs Custom Instructions

| Use Custom Instructions for...          | Use Skills for...                            |
| --------------------------------------- | -------------------------------------------- |
| Rules that apply to EVERY prompt        | Specialized context for specific tasks       |
| Project identity, architecture overview | Compilation commands, exact file paths       |
| Coding standards (brief)                | Detailed language patterns with examples     |
| Git workflow rules                      | Feature-specific architecture (posting flow) |

**Rule**: If you'd skip reading it for 80% of tasks → it belongs in a skill, not instructions.

______________________________________________________________________

## ✅ DO's

1. ✅ **Create skills for any topic that's task-specific** — compilation, patterns, architecture
1. ✅ **Use `/skills reload`** after adding a skill mid-session
1. ✅ **Use `description:` carefully** — Copilot uses it to decide when to auto-load
1. ✅ **Check `/skills list`** at session start to see what's available
1. ✅ **Store project skills in `.github/skills/`** — committed with the repo

## ❌ DON'Ts

1. ❌ **DON'T add detailed patterns to copilot-instructions.md** — use a skill instead
1. ❌ **DON'T make one giant skill** — one focused skill per topic
1. ❌ **DON'T forget to reload** after creating skills mid-session

______________________________________________________________________

## 💡 UNIVERSAL PRINCIPLE

> **"Global instructions = rules for every conversation. Skills = expertise loaded on demand."**

______________________________________________________________________

## 🔗 RELATED

- **Agnostic**: `.github/Agnostic Instructions/COPILOT_CLI_SKILLS_PATTERN.md`
- **Skills created**: `.github/skills/` (al-compile, bc27-patterns, retail-posting)
- **Instructions size rule**: See end-of-session checklist (must stay ≤2,000 lines)
