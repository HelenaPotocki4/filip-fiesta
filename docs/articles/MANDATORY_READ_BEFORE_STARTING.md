# ⚠️ MANDATORY READ — EXECUTE EVERY COMMAND BLOCK (not optional)

**Doc Type**: Knowledge

**🔴 HARD LIMIT: ≤80 lines. Adding content → remove something first.**

______________________________________________________________________

## 🔴 1. STARTUP CHECKS — EXECUTE AND SHOW OUTPUT

```powershell
# STEP 1: git root — OUTPUT REQUIRED (trust .git, not session — TM #9)
git rev-parse --show-toplevel

# STEP 2: branch — OUTPUT REQUIRED — STOP if "main"
git branch --show-current

# STEP 3: Serena — OUTPUT REQUIRED: must show TCP 0.0.0.0:{{SERENA_PORT}} LISTENING
$listening = netstat -an | Select-String ":{{SERENA_PORT}} "
if (-not $listening) {
    $repo = (git rev-parse --show-toplevel).Replace('/', '\')
    $uv = (where.exe uv | Select-Object -First 1)
    Start-Process $uv -ArgumentList "--directory C:\serena run serena start-mcp-server --transport streamable-http --port {{SERENA_PORT}} --context agent --project `"$repo`"" -WindowStyle Hidden
    Start-Sleep 5
}
netstat -an | Select-String ":{{SERENA_PORT}} "   # SHOW THIS OUTPUT — then /mcp reload

# STEP 4: Read SESSION_LOG.md ACTIVE WORK section first (TM #4)
# STEP 5: serena-list_memories → serena-read_memory (ones relevant to current task)
```

**TM #25: Read = Execute. Show output proof before moving on.**

______________________________________________________________________

## 🔴 2. AL COMPILATION (Before compiling)

```powershell
Get-ChildItem -Path . -Directory -Filter ".alpackages" -Recurse
# CORRECT: {{PROJECT_NAME}}\.alpackages | Compiler: {{AL_COMPILER_PATH}}\alc.exe
```

______________________________________________________________________

## 🔴 3. ERROR DIAGNOSIS (When error occurs)

**Pattern**: Check docs → Run commands → Verify → Explain (NOT: Assume → Explain)

- Check relevant docs/instructions FIRST, then run diagnostic commands

______________________________________________________________________

## 🔴 4. DELEGATION (When user says "delegate")

- ✅ Delegate ALL work immediately (TM #18 — Don't do "just one part" first)
- ✅ Use clear prompts with verification requirements (TM #10)

______________________________________________________________________

## 🔴 5. VERIFICATION (After any work)

```powershell
$errors = $output | Select-String "error AL"  # TM #10
if ($errors.Count -ne 0) { "FAILED" }
Test-Path "path\to\file.al"    # Verify files exist
git status --short             # Check changes ALWAYS
```

**After delegation**: Verify files (git status, view) — TM #1: fake success is common

______________________________________________________________________

## 🔴 6. CRITICAL PATTERNS

- **Branch first, then code** (before ANY changes)
- **Read ACTIVE WORK first** (SESSION_LOG.md top = current status)
- **Verify before assuming + count errors explicitly** (No shortcuts — TM #19; success = errorCount === 0)
- **Serena-first for ALL code tasks** (find_symbol → search_for_pattern → read_file; grep/glob only for non-code or docs; read `object_id_registry` memory before creating objects)
- **New finding → SESSION_LOG.md + commit + push IMMEDIATELY | End of session → update Serena memories (TM #29)**

______________________________________________________________________

**If you skipped any section → GO BACK AND READ IT!**
