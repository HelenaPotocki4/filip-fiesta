#!/usr/bin/env python3
"""
check-instructions-date.py

Validates that the 'Last Updated' date AND 'Template Version' footer in
.github/copilot-instructions.md are current.

Two modes:
  --pr-check   Fails if copilot-instructions.md or TEMPLATE_CHANGELOG.md
               was changed in this PR and the Template Version is behind the
               latest changelog entry, or if copilot-instructions.md was changed
               and the Last Updated date is >7 days stale.
  --stale      Warns (exit 1) if Last Updated is more than 60 days ago, or if the
               Template Version is behind the latest changelog entry, regardless of
               whether the file was recently modified.

Usage:
  python .github/scripts/check-instructions-date.py [--pr-check | --stale]
"""

import argparse
import os
import re
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Optional

INSTRUCTIONS_PATH = Path(__file__).resolve().parent.parent / "copilot-instructions.md"
CHANGELOG_PATH = Path(__file__).resolve().parent.parent.parent / "TEMPLATE_CHANGELOG.md"

DATE_PATTERN = re.compile(r"\*\*Last Updated\*\*:\s*(\d{4}-\d{2}-\d{2})")
TEMPLATE_VERSION_PATTERN = re.compile(r"\*\*Template Version\*\*:\s*(\d+\.\d+\.\d+)")
CHANGELOG_VERSION_PATTERN = re.compile(r"^##\s+\[(\d+\.\d+\.\d+)\]", re.MULTILINE)

PR_STALENESS_DAYS = 7   # Fail if file changed but date not updated within this window
SCHEDULE_STALENESS_DAYS = 60  # Warn on scheduled run if date this old


def parse_version(version_str: str) -> tuple[int, int, int]:
    """Parse a semver string 'X.Y.Z' into a comparable tuple of ints."""
    parts = version_str.strip().split(".")
    if len(parts) != 3:
        raise ValueError(
            f"Expected version format 'X.Y.Z' (three dot-separated integers), got: '{version_str}'"
        )
    try:
        return (int(parts[0]), int(parts[1]), int(parts[2]))
    except ValueError:
        raise ValueError(
            f"Version parts must be integers in format 'X.Y.Z', got: '{version_str}'"
        ) from None


def find_last_updated(text: str) -> Optional[date]:
    match = DATE_PATTERN.search(text)
    if match:
        return datetime.strptime(match.group(1), "%Y-%m-%d").date()
    return None


def find_template_version(text: str) -> Optional[str]:
    """Return the Template Version string from copilot-instructions.md, or None."""
    match = TEMPLATE_VERSION_PATTERN.search(text)
    return match.group(1) if match else None


def find_latest_changelog_version() -> Optional[str]:
    """Return the first (newest) version from TEMPLATE_CHANGELOG.md, or None."""
    if not CHANGELOG_PATH.exists():
        return None
    text = CHANGELOG_PATH.read_text(encoding="utf-8")
    match = CHANGELOG_VERSION_PATTERN.search(text)
    return match.group(1) if match else None


def check_template_version() -> int:
    """
    Compare Template Version in copilot-instructions.md against TEMPLATE_CHANGELOG.md.
    Returns 0 (OK) or 1 (behind / missing / check failed).
    """
    latest_version = find_latest_changelog_version()

    if latest_version is None:
        if not CHANGELOG_PATH.exists():
            print(
                f"❌ {CHANGELOG_PATH.name} not found — "
                f"template version check cannot be performed. "
                f"Restore {CHANGELOG_PATH.name} or the guardrail cannot enforce version currency."
            )
        else:
            print(
                f"❌ Could not parse any version from {CHANGELOG_PATH.name} — "
                f"ensure it has a heading like '## [X.Y.Z]'."
            )
        return 1

    instructions_text = INSTRUCTIONS_PATH.read_text(encoding="utf-8")
    project_version = find_template_version(instructions_text)

    if project_version is None:
        print(
            f"⚠️  No '**Template Version**: X.Y.Z' footer found in copilot-instructions.md.\n"
            f"   Latest template version is {latest_version}.\n"
            f"   Add '**Template Version**: {latest_version}' to the footer after running AI_UPDATE.md."
        )
        return 1

    print(f"📦 Template Version: project={project_version}  latest={latest_version}")

    try:
        project_v = parse_version(project_version)
        latest_v = parse_version(latest_version)
    except (ValueError, IndexError):
        print(
            f"❌ Could not parse version strings (project='{project_version}', "
            f"latest='{latest_version}') — ensure both follow 'X.Y.Z' format."
        )
        return 1

    if project_v < latest_v:
        print(
            f"❌ Template Version is out of date: project is at {project_version} "
            f"but the latest template version is {latest_version}.\n"
            f"   Run AI_UPDATE.md to apply changelog delta and then update the footer:\n"
            f"   **Template Version**: {latest_version}"
        )
        return 1

    if project_v > latest_v:
        print(
            f"⚠️  Template Version {project_version} is ahead of the latest changelog "
            f"entry {latest_version} — changelog may need a new entry."
        )
        return 1

    print(f"✅ Template Version is current ({project_version}).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate copilot-instructions Last Updated date and Template Version"
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--pr-check",
        action="store_true",
        help="Fail if relevant files changed but date/version are stale",
    )
    group.add_argument(
        "--stale",
        action="store_true",
        help="Fail if Last Updated date is older than SCHEDULE_STALENESS_DAYS, or Template Version is behind",
    )
    args = parser.parse_args()
    # Default to PR-check behavior when no flag is provided so ad-hoc local runs
    # exercise the stricter changed-file validation path by default.
    run_pr_check = args.pr_check or not args.stale

    if not INSTRUCTIONS_PATH.exists():
        print(f"❌ File not found: {INSTRUCTIONS_PATH}")
        return 1

    text = INSTRUCTIONS_PATH.read_text(encoding="utf-8")
    last_updated = find_last_updated(text)
    exit_code = 0

    # ── Date check prerequisites ─────────────────────────────────────────────
    if last_updated is None:
        print("❌ Could not find '**Last Updated**: YYYY-MM-DD' in copilot-instructions.md")
        return 1

    today = date.today()

    if last_updated > today:
        print(
            f"❌ 'Last Updated' date {last_updated} is in the future (today: {today}). "
            f"Please correct the footer to a real date."
        )
        return 1

    age_days = (today - last_updated).days
    print(f"📅 Last Updated: {last_updated}  (today: {today}, age: {age_days} days)")

    # ── Scheduled / stale mode ───────────────────────────────────────────────
    if args.stale:
        # Version check always runs on schedule
        if check_template_version() == 1:
            exit_code = 1

        if age_days > SCHEDULE_STALENESS_DAYS:
            print(
                f"⚠️  copilot-instructions.md Last Updated date is {age_days} days old "
                f"(threshold: {SCHEDULE_STALENESS_DAYS} days).\n"
                f"   Please review the file and update '**Last Updated**: {today}' "
                f"if any content has changed."
            )
            exit_code = 1
        else:
            print(
                f"✅ Last Updated date is current "
                f"({age_days} days old, within {SCHEDULE_STALENESS_DAYS}-day threshold)."
            )
        return exit_code

    # ── PR check mode ────────────────────────────────────────────────────────
    # The calling workflow passes file-changed flags via env vars.
    file_changed = os.environ.get("INSTRUCTIONS_FILE_CHANGED", "false").lower() == "true"
    changelog_changed = os.environ.get("CHANGELOG_FILE_CHANGED", "false").lower() == "true"
    if run_pr_check and not file_changed and not changelog_changed:
        print(
            "ℹ️  Neither copilot-instructions.md nor TEMPLATE_CHANGELOG.md was modified "
            "in this PR — skipping date and version checks."
        )
        return 0

    # Version check: runs whenever a relevant file changed in the PR
    if check_template_version() == 1:
        exit_code = 1

    # Date-staleness check: only relevant when copilot-instructions.md itself was modified
    if file_changed:
        if age_days > PR_STALENESS_DAYS:
            print(
                f"❌ copilot-instructions.md was modified in this PR but 'Last Updated' is "
                f"{age_days} days old (threshold: {PR_STALENESS_DAYS} days).\n"
                f"   Please update the footer: **Last Updated**: {today}"
            )
            exit_code = 1
        else:
            print(
                f"✅ copilot-instructions.md was modified "
                f"and Last Updated is current "
                f"({age_days} days old, within {PR_STALENESS_DAYS}-day threshold)."
            )
    elif changelog_changed:
        print(
            f"ℹ️  Only TEMPLATE_CHANGELOG.md was modified — "
            f"skipping Last Updated date check for copilot-instructions.md."
        )

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
