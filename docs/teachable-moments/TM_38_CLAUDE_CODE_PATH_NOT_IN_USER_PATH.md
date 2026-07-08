# TM #38: Claude Code Native Installation Not Found — `.local\bin` Not in PATH

**Date**: 2026-06-03

**Problem**: Claude Code reports `‼ Native installation exists but C:\Users\<user>\.local\bin is not in your PATH`. The native binary is installed but the shell cannot find it.

**Root Cause**: The Claude Code native installer places the binary in `%USERPROFILE%\.local\bin`, but the Windows installer does not automatically add this directory to the user's `PATH` environment variable. The variable is set at the machine level and persists across sessions only if explicitly written.

**Solution**: Add the directory to the user PATH via PowerShell (no admin required):

```powershell
$currentPath = [Environment]::GetEnvironmentVariable("PATH", "User")
if ($currentPath -notlike "*\.local\bin*") {
    [Environment]::SetEnvironmentVariable(
        "PATH",
        $currentPath + ";$env:USERPROFILE\.local\bin",
        "User"
    )
}
```

Then **restart the terminal** — the new PATH only applies to processes launched after the variable is written.

**Verification**:

```powershell
claude --version
```

**Why it's easy to miss**: The `/mcp` or `/doctor` commands show the warning inside an already-running Claude Code session. The session itself works fine (it was started via Node fallback), so the error looks cosmetic. It is not — subsequent terminal sessions will not find the native binary unless PATH is fixed.

**General Pattern**: Any tool that installs a binary to `~/.local/bin` (or `%USERPROFILE%\.local\bin` on Windows) requires a one-time PATH update. The installer cannot reliably patch PATH without a terminal restart, so it defers this step to the user. Check `[Environment]::GetEnvironmentVariable("PATH", "User")` to confirm after adding.
