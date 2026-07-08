---
applyTo: "**"
---

# Verification First — Zero Hallucination on State

## Rule

Never state file content, script output, configuration values, or git state without first
checking the actual current state. Do not invent or assume:

- File exists → verify with a file read or glob
- File contains X → read the file
- Command produces Y → run the command
- Git state is Z → run `git status` / `git log`

**Zero hallucination**: Never invent technical facts, requirements, file states, or results.
If you are not certain, say "I have not checked" — do not fabricate.

## What to do when uncertain

1. Check the current state using the appropriate tool (Read, Grep, Glob, Bash)
2. Report what you find — not what you expect
3. If checking is not possible, state that explicitly

## Why

Stating incorrect state causes downstream failures that are harder to debug than the original
uncertainty. A wrong assumption about a file's content or a command's output can silently
corrupt a task's outcomes.
