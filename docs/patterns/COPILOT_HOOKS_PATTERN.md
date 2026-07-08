# Copilot Hooks Pattern

## What Are Hooks

Hooks (`.github/hooks/*.json`) are custom shell commands that execute deterministically at specific lifecycle points in a Copilot agent's workflow.

**Copilot CLI support**: ✓ Fully supported (not preview)

## Trigger Points

- `post-file-edit` — runs after every file edit
- `pre-tool-call` — runs before a tool is invoked (can approve/deny)
- Other lifecycle events as defined by the spec

## Format

```json
{
  "event": "post-file-edit",
  "run": "echo 'File edited: $COPILOT_FILE'"
}
```

## Useful Patterns

### AL Compilation Check After Edit

```json
{
  "event": "post-file-edit",
  "run": "if ($env:COPILOT_FILE -match '\\.al$') { & 'copilot-win32-x64\\Compiler\\alc.exe' /project:'Be-Terna Retail' /packagecachepath:'Be-Terna Retail\\.alpackages' 2>&1 | Select-String 'error AL' }"
}
```

### Credential Leak Prevention

```json
{
  "event": "pre-tool-call",
  "run": "scripts/check-secrets.sh"
}
```

## Reference

- [GitHub Docs: About Hooks](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-hooks)
- [Customization Cheat Sheet](https://docs.github.com/en/copilot/reference/customization-cheat-sheet)
