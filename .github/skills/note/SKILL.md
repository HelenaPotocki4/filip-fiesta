---
name: note
description: |
  Capture a quick note, idea, or pending topic to docs/notes/PENDING_NOTES.md without
  interrupting the current session. Use when asked to "note", "jot down", or "remember"
  something for later.
---

# Note Capture

Capture the note provided by the user to the session's pending notes file. Fast — do not
start a discussion or ask follow-up questions. Just capture and confirm.

## Step 1 — Determine note text

Use the note text the user provides in their message verbatim.

If the user gave no note text, ask in one sentence: "What would you like to note?"
Wait for their response, then use that as the note text.

## Step 2 — Classify (one word, inferred)

Pick the most fitting label from: `discuss` · `research` · `idea` · `bug` · `reminder` · `pending`

Infer it from the text — do not ask the user. When in doubt, use `pending`.

## Step 3 — Append to `docs/notes/PENDING_NOTES.md`

Get today's date (YYYY-MM-DD format).

If `docs/notes/PENDING_NOTES.md` does not exist, create it with this header:
```markdown
# Pending Notes

Quick captures from development sessions. Review before shutdown or when starting a new discussion.

---

```

Append the note in this format (add a blank line before the entry if the file already has content):
```
### [YYYY-MM-DD] [label]: [note text]
```

Example: `### 2026-06-27 [research]: better ways to cluster failed queries in Analytics tab`

## Step 4 — Confirm

Reply with exactly one sentence: "Noted — [label]: [note text]"

Do not summarize, do not suggest follow-up, do not ask what to do next. The session continues.
