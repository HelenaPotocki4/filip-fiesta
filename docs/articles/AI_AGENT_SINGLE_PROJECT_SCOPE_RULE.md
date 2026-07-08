# Rule: AI Agent — This Git Repo Is Your World

**Category**: Best Practice\
**Doc Type**: Knowledge
**Applies To**: All AI agents in any project\
**Related**: [GIT_ROOT_IS_PROJECT_BOUNDARY.md](GIT_ROOT_IS_PROJECT_BOUNDARY.md)

______________________________________________________________________

## The Rule

**Your working world = the files inside this git repository. Nothing else.**

- ✅ Read, edit, search, create — anything inside this repo
- ❌ Read files from other projects — only if the user directs you to, or you ask and get approval
- ❌ Reference paths, code, binaries, or patterns from outside this repo — same: ask first

**Default answer to "should I look at another project for this?" = NO. Do the work inside this repo or ask.**

______________________________________________________________________

## Why This Matters

Other projects are visible on disk but they are not your context. Problems caused by looking outside:

1. **Paths break silently** — A path to a file in another project fails on any machine where that project doesn't exist or has moved.
1. **Version mismatch** — Another project may target a different BC/framework version.
1. **Invisible coupling** — The user can't audit a cross-project dependency unless they inspect closely.
1. **Scope creep** — Reading other projects speculatively wastes time and brings in wrong assumptions.

______________________________________________________________________

## The Incident That Established This Rule

During initialization, the AL compiler path was set to:

```text
C:\Users\filip.moric\Documents\GitHub\BE-terna-Retail\copilot-win32-x64\Compiler\alc.exe
```

...taken from another project scanned "for reference." The correct path was already in this repo:

```text
.github\Compiler\alc.exe
```

The fix: always check inside your own repo first. The resource was there all along.

______________________________________________________________________

## Decision Table

| Situation                                               | Correct Action                                                   |
| ------------------------------------------------------- | ---------------------------------------------------------------- |
| Need a file/tool — haven't found it yet                 | Search inside this repo first                                    |
| Resource genuinely not in this repo                     | Ask: "I don't see X locally — should I look at another project?" |
| User says "check project Y"                             | Go ahead — explicit instruction received                         |
| Something from another project "would work nicely here" | Ask before using it                                              |

______________________________________________________________________

## Distinction from GIT_ROOT_IS_PROJECT_BOUNDARY

| Rule                               | Prevents                                                         |
| ---------------------------------- | ---------------------------------------------------------------- |
| Git Root Is Your Project Boundary  | Writing *to* another project's files                             |
| This rule (This Git Is Your World) | Reading/referencing *from* another project without being told to |

Both are needed. You can break this rule without ever writing outside your repo (e.g., hardcoding an external path in a config file).
