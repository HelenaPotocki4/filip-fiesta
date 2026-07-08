# TM #109 — An Auto-Reformat Pass Corrupted Markdown, Caught Only By Reading the Diff (Concise)

**What happened**: While committing 2 unrelated quality fixes, `git status` showed several other
recently-added articles modified by a background process. Most were harmless (list renumbering,
hr-style normalization). One, `TM_106_COPILOT_HOOK_FAIL_OPEN_TRAPS.md`, had every normal-length
line split into its own paragraph and several mid-sentence `**bold**` markers escaped to
`\*\*bold\*\*` — still valid Markdown, still passed the quality gate, but semantically wrong.

**Root cause**: an unattended reformat/normalization process corrupted content without producing
an error. The file stayed syntactically valid, so nothing automated flagged it.

**Prevention**: never assume a batch of "modified by a background process" files are uniformly
safe — check each file's diff *stat*, not just that a few were confirmed harmless. Read the
actual diff content for any surprisingly large change, not just its size. A file passing
structural/quality checks does not mean its content is intact. When corruption is found, restore
from the last committed-good version (`git restore`) rather than hand-patching a corrupted diff.

**Full version**: `docs/articles/teachable-moments/TM_109_AUTOREFORMAT_CORRUPTED_MARKDOWN_CAUGHT_BY_DIFF_REVIEW.md`
