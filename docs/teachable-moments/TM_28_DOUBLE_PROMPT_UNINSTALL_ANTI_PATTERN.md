# TM #28: Double-Prompt Anti-Pattern in Multi-Script Uninstall Flows

**Category**: 💡 Teachable Moment
**Tags**: Uninstall, Script Design, UX, Interactive Prompt, PowerShell, Python, Anti-Pattern, Ownership
**Date Added**: 2026-05-31

______________________________________________________________________

## The Lesson

When an uninstall script calls a sub-script or Python module that also asks the user the same question, the user gets prompted twice for the same decision. Establish a single **prompt owner** for each interactive question — the outermost script the user invokes.

______________________________________________________________________

## What Happened

`knowledge-mcp-server/uninstall.ps1` calls `setup_wizard.py --unregister` as a sub-step. Before the fix, both independently asked: "Do you want to delete `knowledge.db`?"

1. `uninstall.ps1`: `"Delete knowledge.db? [y/N]"` → user answers
1. `setup_wizard.py --unregister` runs and asks: `"Remove knowledge.db? [y/N]"` → user asked again

The user had already answered. The second prompt was confusing and could produce a different answer depending on attention.

______________________________________________________________________

## Why It Happens

Multi-layer scripts are built incrementally. The outer script adds a question when it needs to make a cleanup decision. The inner module also makes the same cleanup decision for its own reasons. Neither author checked the full call chain for duplicate prompts.

______________________________________________________________________

## The Fix

**One owner per decision.** The outermost script (the one the user directly runs) owns all interactive questions. Sub-modules/scripts either:

a) Accept command-line flags for decisions already made by the caller:

```powershell
# outer script asks, then passes the answer
$deleteDb = Read-Host "Delete knowledge.db? [y/N]"
python setup_wizard.py --unregister --delete-db ($deleteDb -eq 'y')
```

b) Skip questions that the caller will handle — the sub-module's `--unregister` command skips asking about `knowledge.db` entirely, leaving that to the caller.

In the fix applied here: `uninstall.ps1` asks about `.venv` and `knowledge.db`; `setup_wizard.py --unregister` asks only about `.env` and `config.json` — its own responsibility, not touched by the outer script.

______________________________________________________________________

## How to Detect Before It Ships

Trace every interactive prompt (`Read-Host`, `input()`, `Prompt()`) across the entire call chain of the uninstall flow. Draw a table:

| Question             | Asked by      | Also asked by                           |
| -------------------- | ------------- | --------------------------------------- |
| Delete knowledge.db? | uninstall.ps1 | setup_wizard.py --unregister ← CONFLICT |
| Delete .venv?        | uninstall.ps1 | —                                       |
| Remove .env?         | —             | setup_wizard.py --unregister            |

Any row with two entries is a conflict. Assign ownership to one, remove from the other.

______________________________________________________________________

## How to Apply

Applies to any multi-layer install/uninstall tooling: PowerShell scripts calling Python scripts, Python scripts calling sub-modules, shell scripts calling other shell scripts. The rule is language-agnostic: **one prompt owner per decision, always the outermost caller**.
