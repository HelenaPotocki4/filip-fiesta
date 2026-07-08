# Bug Fix: Template Script Path Resolution (`.github/scripts/`)

**Doc Type**: Knowledge
**Category**: Bug Fix
**Tags**: scripts, path-resolution, validate-template-config, CI
**Date**: 2026-05-01
**Source**: AI_UPDATE v2.4.0 session for BE-Retail

---

## Problem

Scripts copied from the template into `.github/scripts/` use `Path(__file__).parent.parent`
to locate the repository root. This is **wrong** — `.github/scripts/` is **3 levels** below
the repo root, not 2:

```
repo-root/          ← level 0 (where we want to be)
  .github/          ← level 1
    scripts/        ← level 2 (script lives here)
      my_script.py  ← __file__
```

Using `.parent.parent` points to `.github/`, not the repo root. The script then builds
paths like `.github/.github/template-config.json` which don't exist, causing silent
failure or always-true validation.

---

## Fix

In any script located at `.github/scripts/`, use:

```python
from pathlib import Path

# ✅ CORRECT — 3 levels up from .github/scripts/script.py
REPO_ROOT = Path(__file__).resolve().parent.parent.parent

# ❌ WRONG — only 2 levels (points to .github/, not repo root)
REPO_ROOT = Path(__file__).parent.parent
```

The `.resolve()` call is also important — it resolves symlinks and makes the path absolute,
preventing subtle issues when the script is run from different working directories.

---

## Secondary Issue: Placeholder Scan Must Skip Code Blocks

The `validate-template-config.py` script scans `copilot-instructions.md` for unfilled
`{{PLACEHOLDER}}` tokens. However, the file contains code examples *inside fenced code
blocks* that show what a placeholder looks like:

```markdown
# This is a code example — NOT a real unfilled placeholder:
sed -i "s/{{PROJECT_NAME}}/my-project/g" file.txt
```

Without stripping code blocks first, the script falsely reports these as unfilled tokens.

**Fix**: Strip fenced code blocks before scanning:

```python
import re

def strip_code_blocks(content: str) -> str:
    return re.sub(r"```.*?```", "", content, flags=re.DOTALL)

content = strip_code_blocks(raw_content)
matches = re.findall(r"\{\{[A-Z_]+\}\}", content)
```

---

## Lesson Learned

After copying any new scripts from the template, **always run them locally** before
committing to confirm they pass:

```bash
python .github/scripts/validate-knowledge-references.py
python .github/scripts/validate-template-config.py
```

Bugs like wrong path depth or false-positive detection only manifest at runtime, not
during a static review of the code.

---

## Files Affected

- `.github/scripts/validate-template-config.py` — both bugs fixed (path depth + code block stripping)
- `.github/scripts/validate-knowledge-references.py` — path was correct; no fix needed
