#!/usr/bin/env python3
"""
Block direct pushes to the main branch.
Used as a pre-commit local hook with stages: [pre-push].
"""

import subprocess
import sys

result = subprocess.run(
    ["git", "branch", "--show-current"],
    capture_output=True,
    text=True,
)
branch = result.stdout.strip()

if branch == "main":
    print("ERROR: Direct push to 'main' is blocked.")
    print("Create a feature branch first: git checkout -b feature/your-name")
    sys.exit(1)

sys.exit(0)
