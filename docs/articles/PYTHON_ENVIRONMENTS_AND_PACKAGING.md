# Python Virtual Environments & Packaging

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, venv, pip, requirements.txt, virtual environment, packaging, pyproject.toml, dependencies
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Python virtual environments isolate project dependencies — each project gets its own Python interpreter and package set. This prevents version conflicts between projects and makes environments reproducible.

______________________________________________________________________

## The Problem Virtual Environments Solve

```text
Project A needs requests==2.28.0
Project B needs requests==2.31.0
System Python can only have ONE version installed
```

Without virtual environments, upgrading for Project B breaks Project A.

______________________________________________________________________

## Creating a Virtual Environment

```powershell
# Windows
python -m venv .venv

# macOS / Linux
python3 -m venv .venv
```

**Naming convention**: use `.venv` (hidden, avoids conflict with `.env` files).

```powershell
# Create with a specific Python version
py -3.11 -m venv .venv          # Windows (py launcher)
python3.11 -m venv .venv        # Unix
```

Add `.venv/` to `.gitignore` — never commit the virtual environment directory.

______________________________________________________________________

## Activating and Deactivating

```powershell
# Windows — PowerShell
.\.venv\Scripts\Activate.ps1

# Windows — Command Prompt
.\.venv\Scripts\activate.bat

# macOS / Linux
source .venv/bin/activate
```

After activation, your shell prompt shows the venv name: `(.venv) $`

```bash
# Deactivate (any platform)
deactivate
```

Activation modifies `PATH` to put `.venv/Scripts/` (or `.venv/bin/`) first. All `python` and `pip` commands now refer to the venv.

______________________________________________________________________

## Installing Packages with pip

```bash
# Always use python -m pip, not bare pip
# (ensures you're using the correct environment's pip)

python -m pip install requests
python -m pip install "requests==2.31.0"        # exact version
python -m pip install "requests>=2.28,<3.0"     # version range
python -m pip install --upgrade requests         # upgrade to latest

python -m pip uninstall requests
python -m pip install requests urllib3 certifi   # multiple at once

# Install from requirements file
python -m pip install -r requirements.txt

# Install project in editable mode (local development)
python -m pip install -e .
```

______________________________________________________________________

## Managing Dependencies

```bash
# Export current environment to requirements.txt
python -m pip freeze > requirements.txt

# requirements.txt format
requests==2.31.0
urllib3==2.0.7
certifi==2023.11.17
```

```bash
# Restore environment from requirements.txt (e.g., on a new machine or CI)
python -m pip install -r requirements.txt
```

**Pin versions for production/deployment** — ensures reproducible installs.\
**Use looser constraints for libraries** you publish — pin only transitive deps in `requirements.txt`.

______________________________________________________________________

## Inspecting the Environment

```bash
python -m pip list                  # all installed packages
python -m pip show requests         # metadata: version, location, dependencies
python -m pip check                 # verify all dependencies are satisfied
python -m pip list --outdated       # packages with newer versions available
```

______________________________________________________________________

## `pyproject.toml` (Modern Standard)

For projects you publish or share as libraries (PEP 517/518):

```toml
[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.backends.legacy:build"

[project]
name = "mypackage"
version = "1.0.0"
requires-python = ">=3.10"
dependencies = [
    "requests>=2.28",
    "click>=8.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "mypy>=1.0",
]
```

```bash
# Install with dev dependencies
python -m pip install -e ".[dev]"
```

______________________________________________________________________

## Gitignore Checklist

```gitignore
# Python virtual environments
.venv/
venv/
env/

# Compiled Python
__pycache__/
*.pyc
*.pyo
*.pyd

# Distribution
dist/
build/
*.egg-info/

# Environment files (may contain secrets)
.env
```

______________________________________________________________________

## Workflow Summary

```bash
# Start a new project
mkdir myproject && cd myproject
python -m venv .venv
source .venv/bin/activate          # or .\.venv\Scripts\Activate.ps1

# Install dependencies
python -m pip install requests click

# Freeze for reproducibility
python -m pip freeze > requirements.txt

# Commit requirements.txt (NOT .venv/)
git add requirements.txt
git commit -m "pin dependencies"

# Reproduce on another machine
git clone ...
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

______________________________________________________________________

## See Also

- `BUILD_VENV_HANG_WINDOWS_PATTERN.md` — Windows-specific: venv creation hangs due to antivirus file scanning + silent pip progress; diagnose and fix with `-KeepVenv` flag or antivirus exclusion.

______________________________________________________________________

## Key Points

- Use `.venv` as the virtual environment directory name (convention; hidden; distinct from `.env`)
- Always `python -m pip`, never bare `pip` — ensures the correct environment's pip runs
- Add `.venv/` to `.gitignore`; commit `requirements.txt` to version control
- `pip freeze > requirements.txt` captures exact versions; `pip install -r requirements.txt` restores them
- Pin exact versions for deployment; use ranges for published libraries
- `python -m pip show pkg` shows where a package is installed — useful to confirm the venv is active
- Each activated venv modifies `PATH`; `deactivate` restores it

______________________________________________________________________

## New venv and Import Features (3.13–3.15)

### `venv` Auto-Creates `.gitignore` (3.13)

Python 3.13+ creates a `.gitignore` inside the virtual environment automatically:

```bash
python -m venv .venv
# Creates .venv/.gitignore with content:
# *
# This ensures the entire .venv directory is ignored by git
```

If you use a different VCS or manage ignores manually:

```bash
python -m venv .venv --without-scm-ignore-files
```

This replaces the need to manually add `.venv/` to your root `.gitignore` (though keeping the root `.gitignore` entry is still good practice for tools that scan the repo root).

### PEP 810 — Lazy Imports (proposed for 3.15)

> **Status**: PEP 810 is a draft proposal. The `lazy import` syntax is not yet in a stable release — it will raise `SyntaxError` on current Python versions.

Defer module loading until first use — speeds up startup for programs with large optional imports:

```python
# Standard import — module code runs immediately
import json

# Lazy import — module loads on first attribute access
lazy import json
lazy from pathlib import Path

# Usage is identical — lazy loads transparently
data = json.loads('{"x": 1}')  # json loads here
```

```python
# Useful for CLI tools with heavy optional imports
def main():
    lazy import matplotlib.pyplot as plt
    lazy import numpy as np
    plt.plot(np.arange(10))
    plt.show()
```

Control globally:

```python
import sys
sys.set_lazy_imports(True)    # all subsequent imports are lazy
sys.set_lazy_imports(False)   # revert
```

Environment variable: `PYTHON_LAZY_IMPORTS=1`

**Caveat**: Side effects in module-level code (registrations, monkey-patches) are deferred — this can change behavior for some libraries.

### PEP 829 — `.start` Files Replace `.pth` Import Lines (proposed for 3.15)

> **Status**: PEP 829 is a draft proposal. This behavior is not yet in a stable Python release.

`.pth` files in `site-packages` previously supported `import foo` lines to run code at startup. These are **soft-deprecated in 3.15**.

The replacement is `.start` files — explicit entry point files that Python runs at interpreter startup:

```python
# mypackage.start (placed in site-packages)
import mypackage._startup
```

`.start` files are safer: they are explicit, auditable, and don't silently execute arbitrary import side effects. The old `import` lines in `.pth` files continue to work in 3.15 but emit a `DeprecationWarning`.
