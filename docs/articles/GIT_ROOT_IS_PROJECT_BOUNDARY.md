# Rule: Git Root Is Your Project Boundary

**Category**: Best Practice\
**Doc Type**: Knowledge
**Applies To**: All agents, all sessions, all projects

______________________________________________________________________

## The Rule

Your project boundary = the git root (`git rev-parse --show-toplevel`).

- ✅ You may **read** files in another project if the user explicitly says so
- ✅ You may **modify** files in another project ONLY if the user explicitly instructs it
- ❌ You must **NEVER** write to files outside your git root unprompted
- ❌ Never assume "the same file should exist in project X too" and write it there

**Simple test**: If `git status` doesn't show the file, it's not yours to touch.

______________________________________________________________________

## Why This Matters

Writing to another project's files is **invisible damage**:

- No git protection (it won't show up in your repo's diff)
- No rollback path from your current repo
- The other project may have its own version, conventions, or state
- The user cannot audit what changed unless they manually check

______________________________________________________________________

## Origin

This rule was established after an agent wrote `initialize.instructions.md` to
`BE-terna-Retail` while working on `BOSRetail`. The file was a modified version
that overwrote the original without any git safety net in the target repo.
Reverted via `git restore` in BE-terna-Retail.

______________________________________________________________________

## How to Handle Cross-Project Requests

If the user says "update the same file in project X":

1. Confirm explicitly: "You want me to modify `<path>` in project X — correct?"
1. Only then write to that path
1. After writing, tell the user what was changed so they can verify
