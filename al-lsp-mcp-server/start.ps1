# AL LSP MCP Server — STDIO transport, no persistent process needed.
#
# This server is launched automatically by Claude Code when an al-lsp tool is
# called.  There is nothing to "start" manually.
#
# One-time setup:  .\install.ps1
# Registration:    already in .mcp.json as "al-lsp"
# Configuration:   set AL_LSP_PROJECTS (and optionally AL_LSP_PACKAGE_CACHE)
#                  in your shell or in the env block in .mcp.json

Write-Host ""
Write-Host "AL LSP MCP Server uses stdio transport — Claude Code spawns it automatically." -ForegroundColor Cyan
Write-Host ""
Write-Host "One-time setup:   .\install.ps1" -ForegroundColor Yellow
Write-Host "No manual start needed." -ForegroundColor DarkGray
Write-Host ""
