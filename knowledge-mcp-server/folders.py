"""folders.py — Virtual folder classification for knowledge-mcp-server.

Must NOT import from server.py. Dependencies (ollama_fn, logger) are injected as parameters.
"""

from __future__ import annotations

import re
from pathlib import Path

# ---------------------------------------------------------------------------
# Taxonomy constants
# ---------------------------------------------------------------------------

VALID_FOLDERS: frozenset[str] = frozenset({
    'patterns', 'instructions', 'teachable-moments', 'guides', 'knowledge',
    'python', 'al', 'csharp', 'maui', 'dev-tools',
})

DOCTYPE_TO_FOLDER: dict[str, str] = {
    'pattern':          'patterns',
    'instruction':      'instructions',
    'teachable_moment': 'teachable-moments',  # underscore in doc_type, hyphen+plural in folder slug
    'guide':            'guides',
    'knowledge':        'knowledge',
    'python':           'python',
    'al':               'al',
    'csharp':           'csharp',
    'maui':             'maui',
    'dev_tool':         'dev-tools',
}

VALID_DOC_TYPES: frozenset[str] = frozenset(DOCTYPE_TO_FOLDER.keys())

# TM_ and HOW_TO_ checked first — they are unambiguous prefixes.
# PATTERN/WORKFLOW/etc. checked last to avoid misclassifying e.g. TM_65_SOME_PATTERN.md → patterns.
FILENAME_PATTERNS: list[tuple[re.Pattern, str]] = [
    (re.compile(r'^TM_', re.IGNORECASE), 'teachable-moments'),
    (re.compile(r'^HOW_TO_', re.IGNORECASE), 'instructions'),
    (re.compile(r'(^|_)(PATTERN|WORKFLOW|PRINCIPLE|ARCHITECTURE)(_|$)', re.IGNORECASE), 'patterns'),
]

OLLAMA_FOLDER_PROMPT = (
    'Classify this knowledge base article into a folder and doc_type.\n'
    'Article title: "{title}"\n'
    'Tags: "{tags}"\n'
    'First 200 characters: "{excerpt}"\n'
    'Available folders: patterns, instructions, teachable-moments, guides, knowledge, '
    'python, al, csharp, maui, dev-tools\n'
    'Available doc_types: pattern, knowledge, teachable_moment, instruction, guide, '
    'python, al, csharp, maui, dev_tool\n'
    'Output exactly one line in this format:\n'
    '  <folder_slug>|<doc_type>|<confidence>\n'
    'Where confidence is a float between 0.0 and 1.0.\n'
    'Example: al|al|0.92\n'
    'Example: teachable-moments|teachable_moment|0.95'
)


# ---------------------------------------------------------------------------
# Level 1 — filename pattern match
# ---------------------------------------------------------------------------

def _classify_by_filename(filename: str) -> str | None:
    stem = Path(filename).stem.upper()
    for pattern, folder in FILENAME_PATTERNS:
        if pattern.search(stem):
            return folder
    return None


# ---------------------------------------------------------------------------
# Level 2 — doc_type lookup
# ---------------------------------------------------------------------------

def _classify_by_doc_type(doc_type: str | None) -> str | None:
    if doc_type is None:
        return None
    return DOCTYPE_TO_FOLDER.get(doc_type.lower())


# ---------------------------------------------------------------------------
# Level 3 — Ollama fallback
# ---------------------------------------------------------------------------

def _parse_ollama_folder(response: str) -> tuple[str, float] | None:
    """Returns (folder_slug, confidence) or None if parse fails. Preserved for backward compatibility."""
    try:
        parts = response.strip().split('|')
        if len(parts) != 2:
            return None
        slug, conf = parts[0].strip(), float(parts[1].strip())
        if slug not in VALID_FOLDERS or not (0.0 <= conf <= 1.0):
            return None
        return slug, conf
    except (ValueError, AttributeError):
        return None


def _parse_ollama_classify(response: str) -> tuple[str | None, str | None, float]:
    """Parse a 3-part Ollama classify response: folder_slug|doc_type|confidence.
    Returns (folder_slug, doc_type, confidence). On parse failure returns (None, None, 0.0).
    folder_slug validated against VALID_FOLDERS; doc_type validated against VALID_DOC_TYPES;
    confidence clamped to [0.0, 1.0]."""
    try:
        parts = [p.strip() for p in response.strip().split('|')]
        if len(parts) != 3:
            return None, None, 0.0
        folder   = parts[0] if parts[0] and parts[0] in VALID_FOLDERS else None
        doc_type = parts[1] if parts[1] and parts[1] in VALID_DOC_TYPES else None
        conf     = max(0.0, min(1.0, float(parts[2])))
        return folder, doc_type, conf
    except (ValueError, IndexError):
        return None, None, 0.0


def _classify_by_ollama(doc: dict, ollama_fn, logger) -> tuple[str | None, str | None, float, str] | None:
    """ollama_fn and logger are injected — folders.py must NOT import server.py.
    Returns (folder_slug, doc_type, confidence, reason) or None if classification failed."""
    excerpt = (doc.get('content') or '')[:200]
    prompt = OLLAMA_FOLDER_PROMPT.format(
        title=doc.get('title', ''),
        tags=doc.get('tags', ''),
        excerpt=excerpt
    )
    response = ollama_fn(prompt, timeout_s=10.0)
    if response is None:
        logger.warning("Ollama folder classification returned None for doc %s", doc['id'])
        return None
    folder, doc_type, conf = _parse_ollama_classify(response)
    if folder is None:
        logger.warning(
            "Ollama classify returned no valid folder for doc %s. Raw: %r", doc['id'], response
        )
        return None
    return folder, doc_type, conf, 'ollama'


# ---------------------------------------------------------------------------
# Full 3-level cascade
# ---------------------------------------------------------------------------

def classify_document(
    doc: dict, ollama_fn, logger
) -> tuple[str | None, str | None, float, str] | None:
    """Returns (folder_slug, doc_type, confidence, reason) or None if unclassifiable.
    doc_type is None for filename/doc_type classification paths (Ollama not involved).

    ollama_fn: callable matching _sync_ollama_generate(prompt, timeout_s) -> str | None
    logger: standard logger instance
    """
    folder = _classify_by_filename(doc.get('filename', ''))
    if folder:
        return folder, None, 1.0, 'filename_pattern'

    folder = _classify_by_doc_type(doc.get('doc_type'))
    if folder:
        return folder, None, 0.8, 'doc_type'

    return _classify_by_ollama(doc, ollama_fn, logger)
