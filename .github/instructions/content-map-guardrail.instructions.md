---
applyTo: "**"
---

# Content Map Guardrail

## Rule

When navigating or referencing the knowledge base, use `docs/CONTENT_MAP.md` as the primary
navigation entry point. Do not guess file paths or construct paths from memory.

## How to use the Content Map

1. Open `docs/CONTENT_MAP.md` when you need to find a KB article
2. The map organizes articles by domain with exact relative paths
3. Copy the path directly — do not reconstruct it from article titles

## Why

KB article paths follow conventions that are not always deducible from titles. Guessed paths
fail silently (file-not-found), while paths from CONTENT_MAP are verified.

The map is kept in sync with the actual file tree; it is more reliable than Glob or Grep
for navigating the KB.

## Source

TM #80 — June 2026. Guardrail #18.
