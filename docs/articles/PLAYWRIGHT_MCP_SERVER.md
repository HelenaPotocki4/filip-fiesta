# Playwright MCP Server

**Doc Type**: Knowledge

**Source**: [microsoft/playwright-mcp on GitHub](https://github.com/microsoft/playwright-mcp)\
**Date Captured**: 2026-05-24\
**Package**: `@playwright/mcp` (npm)\
**Execution Profile**: 100% Local — launches a headless/headed browser binary on the host machine\
**Privacy**: ✅ Complete — operates entirely within the local OS environment\
**License**: Apache 2.0 (free, maintained by Microsoft)\
**No 3rd-party data transfer**: ✅ Only makes requests to URLs you explicitly direct it to

______________________________________________________________________

## ⚡ Quick Summary

Playwright MCP exposes browser control APIs to an LLM through MCP tools. Instead of using screenshots, it operates on **structured accessibility snapshots** — the same data screen readers use. This makes it fast, token-efficient, and usable without vision models.

**Primary use case in this project**: Automated end-to-end (E2E) verification loop after code changes — navigate to `localhost`, interact with UI, read console logs, and confirm behavior without manual testing.

______________________________________________________________________

## Key Features

| Feature                        | Description                                                 |
| ------------------------------ | ----------------------------------------------------------- |
| Accessibility-tree driven      | No screenshots or vision models required                    |
| Deterministic                  | Structured data avoids ambiguity of pixel-based approaches  |
| Local browser                  | Chrome, Firefox, WebKit, or Edge — all run on your machine  |
| Persistent or isolated profile | Reuse logged-in sessions or start fresh each time           |
| Console log capture            | Read browser `console.error` / `console.log` output         |
| Code generation                | Generates TypeScript Playwright test code from interactions |
| Network control                | Proxy support, origin allow/block lists                     |
| Device emulation               | Test mobile viewports (e.g., `--device "iPhone 15"`)        |

______________________________________________________________________

## Common Tools Exposed

The server exposes tools for browser navigation, interaction, and inspection. Key examples:

| Tool category | What it does                                               |
| ------------- | ---------------------------------------------------------- |
| Navigate      | `goto`, `goBack`, `goForward`, `reload`                    |
| Interact      | `click`, `fill`, `select`, `check`, `hover`, `dragAndDrop` |
| Read          | `snapshot` (accessibility tree), `innerHTML`, `innerText`  |
| Console       | Capture console messages at configurable log levels        |
| Screenshot    | `screenshot` (optional, requires `--caps vision`)          |
| PDF           | `pdf` (optional, requires `--caps pdf`)                    |
| Network       | Monitor requests, block/allow origins                      |

______________________________________________________________________

## Configuration

### Prerequisites

Node.js 18 or newer.

### VS Code (GitHub Copilot)

**User-level** (recommended — not committed):\
`Ctrl+Shift+P` → `MCP: Open User Configuration`

```json
{
  "servers": {
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp@latest"]
    }
  }
}
```

**Workspace-level** — `.vscode/mcp.json` (do NOT commit — add to `.gitignore`):\
Same JSON structure as above.

**VS Code CLI shortcut**:

```bash
code --add-mcp '{"name":"playwright","command":"npx","args":["-y","@playwright/mcp@latest"]}'
```

### Copilot CLI — `~/.copilot/mcp-config.json`

```json
{
  "mcpServers": {
    "playwright": {
      "type": "local",
      "command": "npx",
      "args": ["-y", "@playwright/mcp@latest"],
      "tools": ["*"]
    }
  }
}
```

Run `/mcp reload` inside Copilot CLI after editing.

### Claude Desktop

```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp@latest"]
    }
  }
}
```

### Codex CLI

```bash
codex mcp add playwright npx "@playwright/mcp@latest"
```

Or `~/.codex/config.toml`:

```toml
[mcp_servers.playwright]
command = "npx"
args = ["@playwright/mcp@latest"]
```

______________________________________________________________________

## Key Configuration Options

Pass these as additional `args` entries after `"@playwright/mcp@latest"`:

| Option                                        | Description                                      |
| --------------------------------------------- | ------------------------------------------------ |
| `--headless`                                  | Run browser without visible UI (default: headed) |
| `--browser chrome\|firefox\|webkit\|msedge`   | Choose browser engine                            |
| `--viewport-size 1280x720`                    | Set viewport dimensions                          |
| `--device "iPhone 15"`                        | Emulate a mobile device                          |
| `--isolated`                                  | Each session in a fresh profile (no state saved) |
| `--user-data-dir <path>`                      | Override profile storage location                |
| `--blocked-origins <list>`                    | Semicolon-separated origins to block             |
| `--allowed-origins <list>`                    | Restrict to specific trusted origins             |
| `--caps vision`                               | Enable screenshot capability                     |
| `--caps pdf`                                  | Enable PDF generation capability                 |
| `--caps devtools`                             | Enable DevTools access                           |
| `--console-level error\|warning\|info\|debug` | Console message capture level                    |
| `--output-dir <path>`                         | Directory for saved sessions/snapshots           |
| `--save-session`                              | Persist session data to output directory         |
| `--codegen typescript\|none`                  | Generate Playwright test code from interactions  |

### Example: headless, localhost-only, error logs only

```json
{
  "servers": {
    "playwright": {
      "command": "npx",
      "args": [
        "-y",
        "@playwright/mcp@latest",
        "--headless",
        "--allowed-origins", "http://localhost:3000;http://localhost:8080",
        "--console-level", "error"
      ]
    }
  }
}
```

______________________________________________________________________

## Profile Modes

### Persistent (default)

Browser profile saved to disk and reused across sessions. Useful when the app requires login — sign in once, reuse the session.

Profile location:

- **Windows**: `%USERPROFILE%\AppData\Local\ms-playwright\mcp-{channel}-{workspace-hash}`
- **macOS**: `~/Library/Caches/ms-playwright/mcp-{channel}-{workspace-hash}`
- **Linux**: `~/.cache/ms-playwright/mcp-{channel}-{workspace-hash}`

> ⚠️ Only one browser instance can use a persistent profile at a time. For parallel MCP clients, use `--isolated` or separate `--user-data-dir` paths.

### Isolated

Each session starts fresh (no cookies, no local storage). Ideal for repeatable automated E2E checks.

```json
"args": ["-y", "@playwright/mcp@latest", "--isolated"]
```

______________________________________________________________________

## Recommended E2E Verification Workflow

Use Playwright MCP as the final step in the automated development loop:

```text
1. Code Index MCP     → find and understand what changed
2. Sequential Thinking → plan the change step-by-step
3. Serena MCP         → apply the code change
4. Playwright MCP     → navigate to localhost, verify UI behavior, check console logs
```

Example prompts:

```text
Navigate to http://localhost:3000 and take an accessibility snapshot of the dashboard.
```

```text
Click the "Submit" button and verify there are no console errors.
```

```text
Fill in the login form with test credentials and confirm the redirect to /home.
```

______________________________________________________________________

## Privacy & Security Notes

- All browser activity runs on your machine — no data is sent to Microsoft or any third party.
- Use `--allowed-origins` or `--blocked-origins` to prevent the browser from accidentally reaching external services during automated testing.
- `--isolated` mode prevents any session data from persisting between runs.
- Do NOT expose the MCP server port (`--port`) on a shared or public network — it has full browser control.

______________________________________________________________________

## Relation to Other Tools in This Project

| Tool                        | Role                                                                  |
| --------------------------- | --------------------------------------------------------------------- |
| **Serena MCP**              | Symbol navigation and code editing                                    |
| **Code Index MCP**          | Fast broad search and structural metadata                             |
| **Sequential Thinking MCP** | Structured reasoning before and during changes                        |
| **Playwright MCP**          | Runtime validation — confirms the app behaves correctly after changes |

______________________________________________________________________

## Related Knowledge

- [Code Index MCP Server](tools/CODE_INDEX_MCP_SERVER.md)
- [Sequential Thinking MCP Server](SEQUENTIAL_THINKING_MCP_SERVER.md)
- [Serena MCP Setup Guide](tools/SERENA_MCP_COPILOT_CLI_SETUP.md)
- [GitHub Copilot Customization — MCP Servers section](tools/COPILOT_CUSTOMIZATION_CHEAT_SHEET.md)
- [Official VS Code MCP docs](https://code.visualstudio.com/docs/copilot/customization/mcp-servers)
- [microsoft/playwright-mcp source](https://github.com/microsoft/playwright-mcp)
