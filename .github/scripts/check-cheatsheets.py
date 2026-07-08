#!/usr/bin/env python3
"""
check-cheatsheets.py

Checks that cheatsheet files (documents with both a '**Date Captured**' and a
'**Source**' metadata line) are not stale.

Two checks are performed per file:

  1. Age check   — warns when Date Captured is older than STALENESS_DAYS.
  2. Upstream check — performs an HTTP HEAD on the Source URL and, when the
     server returns a Last-Modified header, warns if the upstream page was
     modified after Date Captured.  Network errors are non-fatal.

Discovery:
  All .md files under SEARCH_ROOT that contain both metadata lines are included
  automatically — no hardcoding required.

Two modes:
  --stale   (default) Exits 1 if any cheatsheet is stale or has an upstream update.
  --report  Prints the same findings but always exits 0 (informational only).

Usage:
  python .github/scripts/check-cheatsheets.py [--stale | --report]
"""

import argparse
import ipaddress
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Optional

# Root to search for cheatsheet files (relative to this script's location)
SEARCH_ROOT = Path(__file__).resolve().parent.parent

# Days after which a cheatsheet is considered stale (not yet refreshed from source)
STALENESS_DAYS = 90

# Patterns to extract metadata
DATE_CAPTURED_PATTERN = re.compile(
    r"\*\*Date Captured\*\*:\s*(\d{4}-\d{2}-\d{2})"
)
SOURCE_URL_PATTERN = re.compile(
    r"\*\*Source\*\*:\s*\[.*?\]\((https?://[^)]+)\)"
)

# Timeout for upstream HEAD requests (seconds)
HTTP_TIMEOUT = 10


def _is_restricted_ip_address(
    address: ipaddress.IPv4Address | ipaddress.IPv6Address,
) -> bool:
    """Return True when the address points to a local or non-public network."""
    return (
        address.is_private
        or address.is_loopback
        or address.is_link_local
        or address.is_multicast
        or address.is_reserved
        or address.is_unspecified
    )


def validate_source_url(url: str) -> tuple[bool, bool, str]:
    """Allow only safe HTTPS URLs.

    Returns `(is_safe, report_issue, message)` where:
    - `is_safe` indicates whether the upstream check may proceed.
    - `report_issue` indicates whether the caller should record a validation issue.
    - `message` contains the log line to print when the URL is not safe.
    """
    parsed = urllib.parse.urlparse(url)
    host = parsed.hostname

    if parsed.scheme != "https":
        return (
            False,
            True,
            "  ❌ Unsafe **Source** URL — only HTTPS URLs are allowed for upstream checks.",
        )

    if not host:
        return False, True, "  ❌ Unsafe **Source** URL — hostname is missing."

    normalized_host = host.lower()
    if normalized_host == "localhost" or normalized_host.endswith(".localhost"):
        return False, True, "  ❌ Unsafe **Source** URL — localhost targets are not allowed."

    try:
        ip_address = ipaddress.ip_address(normalized_host)
    except ValueError:
        try:
            resolved_addresses = {
                ipaddress.ip_address(result[4][0])
                for result in socket.getaddrinfo(host, parsed.port or 443, type=socket.SOCK_STREAM)
            }
        except socket.gaierror as exc:
            return (
                False,
                False,
                f"  ⚠️  Could not resolve **Source** hostname ({exc}) — skipping upstream check.",
            )

        for resolved in resolved_addresses:
            if _is_restricted_ip_address(resolved):
                return (
                    False,
                    True,
                    f"  ❌ Unsafe **Source** URL — resolved host maps to blocked address {resolved}.",
                )
    else:
        if _is_restricted_ip_address(ip_address):
            return (
                False,
                True,
                f"  ❌ Unsafe **Source** URL — resolved host maps to blocked address {ip_address}.",
            )

    return True, False, ""


def parse_date_captured(text: str) -> Optional[date]:
    """Extract the first YYYY-MM-DD from the **Date Captured** line."""
    match = DATE_CAPTURED_PATTERN.search(text)
    if match:
        return datetime.strptime(match.group(1), "%Y-%m-%d").date()
    return None


def parse_source_url(text: str) -> Optional[str]:
    """Extract the URL from the **Source** metadata line."""
    match = SOURCE_URL_PATTERN.search(text)
    return match.group(1) if match else None


def discover_cheatsheets() -> list[tuple[Path, date, str | None]]:
    """Return all .md files under SEARCH_ROOT that have both metadata lines.

    Each entry is a tuple of (path, captured_date, source_url) so callers
    avoid re-reading file contents for metadata extraction.
    """
    found: list[tuple[Path, date, str | None]] = []
    for path in SEARCH_ROOT.rglob("*.md"):
        text = path.read_text(encoding="utf-8", errors="replace")
        if not (DATE_CAPTURED_PATTERN.search(text) and SOURCE_URL_PATTERN.search(text)):
            continue
        captured = parse_date_captured(text)
        if captured is None:
            continue
        source_url = parse_source_url(text)
        found.append((path, captured, source_url))
    return sorted(found, key=lambda t: t[0])


def check_upstream(url: str, captured: date) -> tuple[str, bool]:
    """
    HEAD the URL and compare Last-Modified against captured date.

    Returns (message, updated_upstream).
    updated_upstream is True when the server confirms the page changed after capture.
    """
    try:
        req = urllib.request.Request(url, method="HEAD")
        req.add_header(
            "User-Agent",
            "check-cheatsheets/1.0 (github-actions staleness-check)"
        )
        with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as resp:
            last_modified_str = resp.headers.get("Last-Modified")
            if not last_modified_str:
                return "  🌐 Upstream HEAD OK — no Last-Modified header, cannot compare.", False
            try:
                last_modified_dt = parsedate_to_datetime(last_modified_str)
            except (TypeError, ValueError):
                return (
                    f"  ⚠️  Could not parse Last-Modified header "
                    f"'{last_modified_str}' — skipping upstream check.",
                    False,
                )
            if last_modified_dt is None:
                return "  ⚠️  Last-Modified header was empty — skipping upstream check.", False
            last_modified = last_modified_dt.date()
            if last_modified > captured:
                return (
                    f"  🔄 Upstream updated on {last_modified} "
                    f"(captured {captured}) — refresh recommended.",
                    True,
                )
            return (
                f"  ✅ Upstream Last-Modified {last_modified} "
                f"≤ captured {captured} — no upstream change detected.",
                False,
            )
    except urllib.error.HTTPError as exc:
        return f"  ⚠️  Upstream HEAD returned HTTP {exc.code} — skipping upstream check.", False
    except (urllib.error.URLError, socket.timeout, OSError) as exc:
        return f"  ⚠️  Upstream HEAD failed ({exc}) — skipping upstream check.", False


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check cheatsheet files for staleness and upstream updates"
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--stale",
        action="store_true",
        help="Exit 1 if any cheatsheet is stale or has an upstream update (default)",
    )
    group.add_argument(
        "--report",
        action="store_true",
        help="Print findings but always exit 0",
    )
    args = parser.parse_args()
    # Derive exit behaviour: --report → informational (exit 0 always);
    # --stale or neither flag → fail on issues (exit 1).
    fail_on_issues = args.stale or not args.report

    cheatsheets = discover_cheatsheets()

    if not cheatsheets:
        print(
            "ℹ️  No cheatsheet files found (no .md files with both "
            "'**Date Captured**' and '**Source**' metadata)."
        )
        return 0

    today = date.today()
    issues: list[str] = []

    for path, captured, source_url in cheatsheets:
        rel = path.relative_to(SEARCH_ROOT)

        print(f"\n📄 {rel}")

        age_days = (today - captured).days
        print(f"  📅 Date Captured: {captured}  (age: {age_days} days)")

        # Age check
        if age_days > STALENESS_DAYS:
            msg = (
                f"  ⚠️  Stale — captured {age_days} days ago "
                f"(threshold: {STALENESS_DAYS} days). "
                f"Review {source_url or 'source'} and update the file."
            )
            print(msg)
            issues.append(f"{rel}: stale ({age_days}d > {STALENESS_DAYS}d threshold)")
        else:
            print(
                f"  ✅ Date Captured is within threshold "
                f"({age_days} days, limit {STALENESS_DAYS} days)."
            )

        # Upstream check
        if source_url:
            safe_source_url, report_issue, validation_message = validate_source_url(source_url)
            if not safe_source_url:
                print(validation_message)
                if report_issue:
                    issues.append(f"{rel}: unsafe source URL blocked")
            else:
                upstream_msg, upstream_updated = check_upstream(source_url, captured)
                print(upstream_msg)
                if upstream_updated:
                    issues.append(f"{rel}: upstream updated after {captured}")
        else:
            print("  ℹ️  No **Source** URL found — skipping upstream check.")

    # Summary
    print(f"\n{'='*60}")
    if issues:
        print(f"⚠️  {len(issues)} issue(s) found:")
        for issue in issues:
            print(f"   • {issue}")
        if not fail_on_issues:
            return 0
        return 1

    print(f"✅ All {len(cheatsheets)} cheatsheet(s) are current.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
