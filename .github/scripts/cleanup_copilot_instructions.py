#!/usr/bin/env python3
"""
Post-initialization cleanup for copilot-instructions.md.

STEP 0: Analyzes repository state (language configured, already cleaned, etc.)
STEP 1: Identifies language-specific example blocks to remove
STEP 2: Removes blocks for languages other than the selected one
STEP 3: Removes language-specific build scripts and setup files

Run after `initialize-copilot-instructions-plan-b.yml` completes.
"""
import re
import sys
import shutil
from collections import Counter
from pathlib import Path
from typing import Any, Dict, FrozenSet, List

# ---------------------------------------------------------------------------
# Language matching helpers
# ---------------------------------------------------------------------------

# Canonical language name → list of aliases that should be treated as the same
_ALIASES: Dict[str, List[str]] = {
    "al language": ["bc al", "al"],
    "c#": ["c#/.net"],
    "typescript": ["node.js", "nodejs", "javascript"],
}

# Workflow input → canonical name used in copilot-instructions.md examples
_WORKFLOW_MAPPING: Dict[str, str] = {
    "BC AL": "AL Language",
}

# Display-form aliases → canonical display key used in _FILES_TO_REMOVE.
# Applied after _WORKFLOW_MAPPING so that supported workflow aliases
# (Node.js, C#/.NET) resolve to the same cleanup config as their canonical form.
_DISPLAY_ALIASES: Dict[str, str] = {
    "Node.js": "TypeScript",
    "C#/.NET": "C#",
}

# Languages that are explicitly supported by the cleanup script.
# Anything not in this set (e.g. "Other") skips all cleanup to avoid
# accidentally removing all example blocks from the file.
_KNOWN_LANGUAGES: FrozenSet[str] = frozenset({
    "Python", "C#", "C#/.NET", "Java", "TypeScript",
    "Node.js", "AL Language", "Go", "Rust",
})


def _normalize(lang: str) -> str:
    return lang.strip().lower()


def _canonical(lang: str) -> str:
    """Return the canonical form of a language name."""
    norm = _normalize(lang)
    for canonical, aliases in _ALIASES.items():
        if norm in aliases:
            return canonical
    return norm


def _normalize_language(raw: str) -> str:
    """
    Normalize a configured PRIMARY_LANGUAGE value to the canonical display form
    used by _FILES_TO_REMOVE, language_extensions, and _KNOWN_LANGUAGES.

    Applies three normalization steps in order:
      1. _WORKFLOW_MAPPING  (e.g. "BC AL" → "AL Language")
      2. Case fix via case-insensitive lookup in _KNOWN_LANGUAGES
         (e.g. "python" → "Python")
      3. _DISPLAY_ALIASES   (e.g. "Node.js" → "TypeScript", "C#/.NET" → "C#")
    """
    # Step 1: workflow-input mapping
    lang = _WORKFLOW_MAPPING.get(raw, raw)

    # Step 2: case-insensitive match against _KNOWN_LANGUAGES
    lower = lang.lower()
    for known in _KNOWN_LANGUAGES:
        if known.lower() == lower:
            lang = known
            break

    # Step 3: display-form aliases (resolves e.g. "Node.js" → "TypeScript")
    lang = _DISPLAY_ALIASES.get(lang, lang)

    return lang


def language_matches(block_lang: str, selected_lang: str) -> bool:
    """
    Return True if *block_lang* (from the example header in the file) should
    be kept when the project uses *selected_lang*.
    """
    return _canonical(block_lang) == _canonical(selected_lang)


# ---------------------------------------------------------------------------
# STEP 0 – Repository and application analysis
# ---------------------------------------------------------------------------

def analyze_repository() -> Dict[str, Any]:
    """
    Analyze repository state before performing any cleanup.

    Returns a dict with:
        language       : str  – configured PRIMARY_LANGUAGE after normalization (display form)
        initialized    : bool – whether initialization completed
        existing_files : list – sample language-specific files found
        cleanup_needed : bool – whether cleanup should proceed
        status         : str  – "fresh_template" | "existing_app" | "already_cleaned"
        warnings       : list – non-fatal warnings collected during analysis
    """
    analysis: Dict[str, Any] = {
        "language": None,
        "initialized": False,
        "existing_files": [],
        "cleanup_needed": False,
        "status": "unknown",
        "warnings": [],
    }

    print("=" * 70)
    print("STEP 0: REPOSITORY AND APPLICATION ANALYSIS")
    print("=" * 70)

    config_file = Path(".github/copilot-instructions.md")
    if not config_file.exists():
        analysis["warnings"].append("copilot-instructions.md not found")
        print("❌ .github/copilot-instructions.md not found")
        return analysis

    content = config_file.read_text(encoding="utf-8")

    # ------------------------------------------------------------------
    # Extract PRIMARY_LANGUAGE
    # ------------------------------------------------------------------
    match = re.search(r'PRIMARY_LANGUAGE:\s*"([^"]+)"', content)
    if not match:
        print("❌ PRIMARY_LANGUAGE not configured (initialization not complete)")
        return analysis

    raw_language = match.group(1).strip()

    # Detect template placeholder – initialization has not been run yet
    if raw_language.startswith("{{") and raw_language.endswith("}}"):
        print(f"❌ PRIMARY_LANGUAGE is still a template placeholder ('{raw_language}')")
        print("   Run the initialization workflow first, then re-run cleanup.")
        return analysis

    # Apply workflow-input mapping and alias normalization
    # (e.g. "BC AL" → "AL Language", "Node.js" → "TypeScript", "python" → "Python")
    language = _normalize_language(raw_language)
    analysis["language"] = language
    analysis["initialized"] = True
    print(f"✅ Configuration found: PRIMARY_LANGUAGE = '{language}'")

    # ------------------------------------------------------------------
    # Detect unsupported / "Other" language – skip all cleanup to avoid
    # removing every example block from the documentation.
    # ------------------------------------------------------------------
    if language not in _KNOWN_LANGUAGES:
        print(
            f"\nℹ️  '{language}' is not a recognised template language.\n"
            "   Documentation cleanup will be skipped to avoid removing all examples.\n"
            "   File cleanup will also be skipped (no config for this language)."
        )
        analysis["status"] = "unsupported_language"
        return analysis

    # ------------------------------------------------------------------
    # Determine whether documentation cleanup is needed
    # ------------------------------------------------------------------
    all_known_languages = sorted(_KNOWN_LANGUAGES)
    language_counts: Dict[str, int] = {}
    for lang in all_known_languages:
        pattern = rf"\*\*Example for {re.escape(lang)}:\*\*"
        count = len(re.findall(pattern, content))
        if count > 0:
            language_counts[lang] = count

    print("\nLanguage examples found in documentation:")
    for lang, count in sorted(language_counts.items()):
        kept = language_matches(lang, language)
        marker = "✓" if kept else "✗"
        print(f"  {marker} {lang}: {count} examples")

    other_languages = [
        lang for lang in language_counts if not language_matches(lang, language)
    ]
    if not other_languages:
        analysis["status"] = "already_cleaned"
        print(f"\n✅ Already cleaned – only {language} examples present")
    else:
        analysis["cleanup_needed"] = True
        analysis["status"] = "fresh_template"
        print(
            f"\n🧹 Cleanup needed: found examples for "
            f"{len(other_languages)} other language(s): {', '.join(other_languages)}"
        )

    # ------------------------------------------------------------------
    # Detect existing application files (context only, does not block cleanup)
    # ------------------------------------------------------------------
    language_extensions: Dict[str, List[str]] = {
        "Python": [".py"],
        "C#": [".cs"],
        "Java": [".java"],
        "TypeScript": [".ts", ".tsx"],
        "AL Language": [".al"],
        "Go": [".go"],
        "Rust": [".rs"],
    }
    # Find extensions using canonical comparison so aliases like "BC AL" → "AL Language" work.
    extensions: List[str] = language_extensions.get(language, [])
    if not extensions:
        canonical_lang = _canonical(language)
        for key, exts in language_extensions.items():
            if _canonical(key) == canonical_lang:
                extensions = exts
                break
    for ext in extensions:
        files = [
            f for f in Path(".").rglob(f"*{ext}")
            if not any(p in f.parts for p in [".git", "node_modules", "venv", ".venv"])
        ]
        if files:
            analysis["existing_files"].extend([str(f) for f in files[:5]])
            break  # one extension is enough to determine context

    if analysis["existing_files"]:
        analysis["status"] = "existing_app"
        print(f"\n📁 Detected existing application files ({language})")
    else:
        print("\n📄 No application files yet (fresh template)")

    print("=" * 70)
    print()
    return analysis


# ---------------------------------------------------------------------------
# STEP 1 – Identify example blocks
# ---------------------------------------------------------------------------

_EXAMPLE_HEADER_RE = re.compile(r"^\*\*Example for ([^:]+):\*\*\s*$", re.MULTILINE)


def identify_example_blocks(content: str) -> List[Dict[str, Any]]:
    """Return list of all language-specific example block headers found."""
    return [
        {"language": m.group(1).strip(), "start": m.start(), "match": m}
        for m in _EXAMPLE_HEADER_RE.finditer(content)
    ]


# ---------------------------------------------------------------------------
# STEP 2 – Remove irrelevant blocks (core logic)
# ---------------------------------------------------------------------------

def _is_block_terminator(line: str) -> bool:
    """
    Return True when *line* signals the end of a language example block.

    Terminators (when outside a code fence):
    - Markdown headings  (## Heading, ### Sub-heading, …)
    - Horizontal rules   (---, ***, ___)
    - Bold section headers that are NOT "Example for …"
      e.g. "**Benefits of Enums:**", "**Where Version is Used:**"
    """
    stripped = line.strip()

    # Markdown heading
    if re.match(r"^#{1,6}\s", line):
        return True

    # Horizontal rule
    if stripped in ("---", "***", "___"):
        return True

    # Bold section header (but NOT another "Example for" – that's handled separately).
    # Must start AND end with bold markers, and must contain a colon (section-header
    # pattern like "**Benefits of Enums:**" or "**Where Version is Used:**").
    if (
        re.match(r"^\*\*(?!Example for)", stripped)
        and stripped.startswith("**")
        and (stripped.endswith("**:") or (stripped.endswith("**") and ":" in stripped))
    ):
        return True

    return False


def remove_irrelevant_blocks(content: str, selected_language: str) -> str:
    """
    Remove language-specific example blocks whose language does not match
    *selected_language*.  Returns the cleaned content string.

    Algorithm (line-by-line state machine):
      * When a "**Example for X:**" header is encountered:
        - If X matches selected_language → switch to KEEP mode, emit the line.
        - Otherwise → switch to SKIP mode, discard the line.
      * In SKIP mode:
        - Track code-fence open/close to avoid false terminator matches inside code.
        - When a block-terminator line is detected (outside a fence) → switch to
          KEEP mode and emit the line.
        - All other lines → discard.
      * In KEEP mode → emit every line as-is.
    After processing, collapse 3+ consecutive blank lines to 2.
    """
    lines = content.split("\n")
    result: List[str] = []
    in_skip_block = False
    in_code_fence = False

    for line in lines:
        # ----------------------------------------------------------------
        # Check for a language example header
        # ----------------------------------------------------------------
        header_match = re.match(r"^\*\*Example for ([^:]+):\*\*\s*$", line)
        if header_match:
            lang = header_match.group(1).strip()
            if language_matches(lang, selected_language):
                in_skip_block = False
                in_code_fence = False
                result.append(line)
            else:
                in_skip_block = True
                in_code_fence = False
                # Do NOT append – skipping this block
            continue

        # ----------------------------------------------------------------
        # Skip-mode logic
        # ----------------------------------------------------------------
        if in_skip_block:
            if line.startswith("```"):
                in_code_fence = not in_code_fence
                # Discard the fence line itself
                continue
            if not in_code_fence and _is_block_terminator(line):
                # Block ended – switch back to keep mode
                in_skip_block = False
                in_code_fence = False
                result.append(line)
            # else: still inside the skip block – discard
            continue

        # ----------------------------------------------------------------
        # Keep mode
        # ----------------------------------------------------------------
        # Track code fences so that terminators inside code aren't mis-parsed
        # (only matters for the next skip-block we encounter)
        if line.startswith("```"):
            in_code_fence = not in_code_fence
        result.append(line)

    cleaned = "\n".join(result)
    # Collapse 3+ consecutive blank lines → 2 blank lines
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned


# ---------------------------------------------------------------------------
# STEP 3 – Remove language-specific build scripts and setup files
# ---------------------------------------------------------------------------

# Files / directories at repository root that are Python-specific tooling.
# These are removed for non-Python projects so developers aren't confused.
_PYTHON_TOOLING: List[str] = [
    "setup.py",
    "requirements.txt",
    "build-all.ps1",
    "build-translations.ps1",
    "build-all.sh",
]

# For each language, list what should be removed from repo root
_FILES_TO_REMOVE: Dict[str, List[str]] = {
    "Python": [],  # Python keeps all its files
    "AL Language": _PYTHON_TOOLING,
    "C#": _PYTHON_TOOLING,
    "Java": _PYTHON_TOOLING,
    "TypeScript": ["setup.py", "requirements.txt", "build-all.ps1"],
    "Go": _PYTHON_TOOLING,
    "Rust": _PYTHON_TOOLING,
}


def cleanup_language_specific_files(language: str) -> List[str]:
    """
    Remove build scripts and setup files not needed for *language*.
    Returns a list of paths that were actually removed.
    """
    removed: List[str] = []

    files_to_remove = _FILES_TO_REMOVE.get(language)
    if files_to_remove is None:
        print(f"⚠️  No file-cleanup config for '{language}', skipping file removal")
        return removed

    if not files_to_remove:
        print(f"ℹ️  {language} keeps all tooling files")
        return removed

    for name in files_to_remove:
        path = Path(name)
        if not path.exists():
            continue
        try:
            if path.is_dir():
                shutil.rmtree(path)
                print(f"  ✗ Removed directory: {path}")
            else:
                path.unlink()
                print(f"  ✗ Removed file:      {path}")
            removed.append(str(path))
        except OSError as exc:
            print(f"  ⚠️  Could not remove {path}: {exc}")

    return removed


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def main() -> None:
    print("=" * 70)
    print("POST-INITIALIZATION CLEANUP: copilot-instructions.md")
    print("=" * 70)
    print()

    # -----------------------------------------------------------------------
    # STEP 0: Analyze repository
    # -----------------------------------------------------------------------
    analysis = analyze_repository()

    if not analysis["initialized"]:
        print("⚠️  Initialization not complete – skipping cleanup")
        sys.exit(0)

    language = analysis["language"]

    # Unsupported / "Other" language: skip all cleanup.
    if analysis["status"] == "unsupported_language":
        print("⚠️  Unsupported language – all cleanup skipped")
        sys.exit(0)

    print(f"🎯 Target language: {language}")
    print(f"📊 Repository status: {analysis['status']}")
    print()

    # -----------------------------------------------------------------------
    # STEP 1 + 2: Remove irrelevant documentation examples (when needed)
    # -----------------------------------------------------------------------
    kept_count = 0
    removed_count = 0

    if not analysis["cleanup_needed"]:
        print("✅ Documentation is already clean – skipping example removal")
        print()
    else:
        # STEP 1: Read file and identify blocks
        file_path = Path(".github/copilot-instructions.md")
        content = file_path.read_text(encoding="utf-8")

        blocks = identify_example_blocks(content)
        print(f"📝 Found {len(blocks)} language-specific example block(s)")

        language_counts = Counter(b["language"] for b in blocks)
        for lang, count in sorted(language_counts.items()):
            kept = language_matches(lang, language)
            marker = "✓ KEEP  " if kept else "✗ REMOVE"
            print(f"  {marker}: {lang} ({count} example(s))")
        print()

        # STEP 2: Remove irrelevant blocks
        print("🧹 Cleaning up irrelevant language examples...")
        cleaned = remove_irrelevant_blocks(content, language)

        # Create backup (only once – don't overwrite an existing backup)
        backup_path = file_path.with_suffix(".md.cleanup-backup")
        if not backup_path.exists():
            shutil.copy2(file_path, backup_path)
            print(f"💾 Backup saved to: {backup_path}")
        else:
            print(f"ℹ️  Backup already exists: {backup_path}")

        file_path.write_text(cleaned, encoding="utf-8")

        kept_count = sum(
            cnt for lang, cnt in language_counts.items()
            if language_matches(lang, language)
        )
        removed_count = len(blocks) - kept_count
        print(f"✅ Documentation cleaned: kept {kept_count}, removed {removed_count} example(s)")

    # -----------------------------------------------------------------------
    # STEP 3: Remove language-specific build files
    # (Runs even when docs were already clean so tooling is always tidied up)
    # -----------------------------------------------------------------------
    print()
    print("🗑️  Cleaning up language-specific build scripts and files...")
    removed_files = cleanup_language_specific_files(language)

    if removed_files:
        print(f"✅ Removed {len(removed_files)} language-specific file(s)")
    else:
        print("ℹ️  No language-specific files to remove")

    # -----------------------------------------------------------------------
    # Summary
    # -----------------------------------------------------------------------
    print()
    print("=" * 70)
    print("✅ POST-INITIALIZATION CLEANUP COMPLETE")
    print("=" * 70)
    print(f"Language  : {language}")
    print(f"Docs      : Kept {kept_count}, removed {removed_count} example block(s)")
    print(f"Files     : Removed {len(removed_files)} language-specific file(s)")
    print(f"Status    : Repository focused and ready for {language} development")
    print("=" * 70)


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as exc:
        print(f"❌ File not found: {exc}")
        sys.exit(1)
    except (OSError, UnicodeDecodeError) as exc:
        print(f"❌ I/O error during cleanup: {exc}")
        print("⚠️  Keeping original file unchanged")
        sys.exit(0)  # Soft exit – don't fail the initialization workflow
    except Exception as exc:  # noqa: BLE001 – catch-all for truly unexpected errors
        print(f"❌ Unexpected error during cleanup: {type(exc).__name__}: {exc}")
        print("⚠️  Keeping original file unchanged")
        sys.exit(0)  # Soft exit – don't fail the initialization workflow
