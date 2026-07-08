# Serena Inter-Project Memory Sync Pattern

## Problem

Two independent Serena instances (each mapped to a different codebase) need to share
common AI memory files (coding rules, architectural patterns, global constraints) without
manual copy-paste or drift between projects.

## Solution: Asymmetric Master→Replica Push

One instance is the **Master** (owns the shared memories); the other is the **Replica**
(consumes them read-only). The Master pushes on change; the Replica never modifies shared files.

## Architecture

```
Master Project (.serena/memories/)
    └── shared/
        ├── global_auth_pattern.md
        ├── error_handling_standard.md
        └── api_contracts.md
            │
            │  PowerShell push script
            ▼
Replica Project (.serena/memories/from_master/)
    ├── global_auth_pattern.md   ← READ-ONLY (never edited by Replica agent)
    ├── error_handling_standard.md
    └── api_contracts.md
```

## sync-config.json (Master side)

```json
{
  "replica": {
    "path": "C:\\path\\to\\replica-project\\.serena\\memories\\from_master"
  },
  "shared_memories": [
    "shared/global_auth_pattern.md",
    "shared/error_handling_standard.md",
    "shared/api_contracts.md"
  ],
  "checksum_algorithm": "SHA256"
}
```

## Push Script Pattern (PowerShell)

```powershell
# push-memories.ps1 — run from Master project root
param([string]$ConfigPath = ".serena\sync-config.json")

$config = Get-Content $ConfigPath | ConvertFrom-Json
$replicaPath = $config.replica.path
$errors = @()

foreach ($memoryFile in $config.shared_memories) {
    $src = Join-Path (Get-Location) ".serena\memories\$memoryFile"
    $dst = Join-Path $replicaPath (Split-Path $memoryFile -Leaf)

    if (-not (Test-Path $src)) {
        $errors += "MISSING: $src"
        continue
    }

    # Checksum comparison — skip if unchanged
    $srcHash = (Get-FileHash $src -Algorithm SHA256).Hash
    if (Test-Path $dst) {
        $dstHash = (Get-FileHash $dst -Algorithm SHA256).Hash
        if ($srcHash -eq $dstHash) { continue }
    }

    Copy-Item $src $dst -Force
    Write-Host "SYNCED: $memoryFile"
}

if ($errors) {
    Write-Host "ERRORS:" -ForegroundColor Red
    $errors | ForEach-Object { Write-Host "  $_" -ForegroundColor Red }
    exit 1
}
Write-Host "Sync complete."
```

## Replica Agent Rules

Add to the Replica project's copilot-instructions.md or Serena memory:

```
Files in .serena/memories/from_master/ are READ-ONLY.
Do NOT edit, rename, or delete them.
They are owned by the Master project and synced automatically.
To propose a change, raise it with the Master project owner.
```

## When to Push

- After updating any shared memory in the Master
- Before starting a cross-project implementation session
- As part of the Master's end-of-session checklist

## Security Considerations

- If projects are on different machines, use a shared network path or a git submodule
  for the `from_master/` directory instead of direct filesystem copy
- For remote sync over HTTP, add SHA-256 checksum validation on the Replica side
  before accepting any payload (reject if hash mismatch)
- Never sync memories that contain secrets, credentials, or per-machine paths

## Anti-Patterns

| ❌ Wrong                    | ✅ Correct                                      |
| --------------------------- | ----------------------------------------------- |
| Replica edits a synced file | Replica reads only; proposes changes via Master |
| Push on every file save     | Push after deliberate memory update             |
| Sync all memories           | Sync only explicitly listed shared memories     |
| No checksum check           | Always compare hashes — skip if unchanged       |
