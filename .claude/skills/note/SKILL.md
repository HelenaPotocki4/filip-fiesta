---
description: Quick-capture a thought, idea, or pending discussion topic without interrupting the current session
allowed-tools: Read Write Edit Bash
model: inherit
effort: low
---

# Note Capture

Capture the note in `{{args}}` to the session's pending notes file. Fast — do not start a discussion or ask follow-up questions. Just capture and confirm.

## Step 1 — Determine note text

If `{{args}}` is non-empty, use it verbatim as the note text.

If `{{args}}` is empty, ask the user in one sentence: "What would you like to note?"
Wait for their response, then use that as the note text.

## Step 2 — Classify (one word, inferred)

Pick the most fitting label from: `discuss` · `research` · `idea` · `bug` · `reminder` · `pending`

Infer it from the text — do not ask the user. When in doubt, use `pending`.

## Step 3 — Append to `docs/notes/PENDING_NOTES.md`

Get today's date from Bash: `date +%Y-%m-%d`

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
