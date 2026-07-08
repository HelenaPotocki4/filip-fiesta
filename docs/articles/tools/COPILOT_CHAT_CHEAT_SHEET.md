# GitHub Copilot Chat — Quick Reference

**Doc Type**: Knowledge
**Tags**: GitHub Copilot, Copilot Chat, Slash Commands, Quick Reference, VS Code, JetBrains, Xcode, Visual Studio

**Source**: [GitHub Copilot Chat Cheat Sheet](https://docs.github.com/en/copilot/reference/chat-cheat-sheet)\
**Date Captured**: 2026-03-17\
**Applies To**: GitHub.com, VS Code, Visual Studio, JetBrains, Xcode

______________________________________________________________________

## ⚡ Quick Summary

| Feature           | Where      | Example                              |
| ----------------- | ---------- | ------------------------------------ |
| Slash commands    | All IDEs   | `/fix`, `/tests`, `/explain`         |
| Chat variables    | VS Code    | `#file`, `#selection`                |
| Chat participants | VS Code    | `@workspace`, `@github`, `@terminal` |
| `@mentions`       | GitHub.com | `@` → Issues, PRs, Files, Repos      |
| MCP skills        | GitHub.com | Create branch, push files, merge PR  |

______________________________________________________________________

## 📍 Slash Commands

### VS Code

| Command           | What It Does                             |
| ----------------- | ---------------------------------------- |
| `/explain`        | Explain how the active editor code works |
| `/fix`            | Propose fix for selected code problems   |
| `/fixTestFailure` | **Find and fix a failing test** ⭐       |
| `/tests`          | Generate unit tests for selected code    |
| `/new`            | Create a new project                     |
| `/clear`          | Start a new chat session                 |
| `/help`           | Quick reference                          |

### Visual Studio

| Command     | What It Does                         |
| ----------- | ------------------------------------ |
| `/doc`      | Add documentation comment for symbol |
| `/explain`  | Explain code                         |
| `/fix`      | Fix problems                         |
| `/optimize` | Analyze and improve performance      |
| `/tests`    | Generate unit tests                  |

### JetBrains / Xcode

- `/explain`, `/fix`, `/tests`, `/help`
- Xcode adds `/doc` and `/simplify`

**💡 Tip**: Type `/` in the chat box to see ALL currently available commands — list may expand over time.

______________________________________________________________________

## 🔵 Chat Variables (VS Code only)

Use `#` followed by variable name to inject specific context:

| Variable     | Injects Into Prompt                                  |
| ------------ | ---------------------------------------------------- |
| `#file`      | A specific file you pick by name (autocomplete list) |
| `#selection` | Currently selected text                              |

**Example usage**:

```text
Fix the bug in #selection
Explain how #file works
```

**💡 Tip**: Type `#` in the chat box to see ALL currently supported variables — the list may expand over time.

______________________________________________________________________

## 👥 Chat Participants (VS Code only)

Use `@` to route your question to a specialist:

| Participant  | Expertise                                                   |
| ------------ | ----------------------------------------------------------- |
| `@workspace` | Your project structure, code relationships, design patterns |
| `@github`    | GitHub-specific Copilot skills (search code, issues, PRs)   |
| `@terminal`  | VS Code terminal shell and commands                         |
| `@vscode`    | VS Code commands and features                               |
| `@azure`     | Azure services, deployment, management _(public preview)_   |

**When to use which**:

- Code questions → `@workspace` (knows your codebase)
- GitHub search/issues → `@github`
- Shell commands → `@terminal`
- VS Code settings/shortcuts → `@vscode`

______________________________________________________________________

## 🌐 GitHub.com — at-Mentions (`@`)

In Copilot Chat on GitHub.com, type `@` to attach context:

- **Discussions** — link a discussion for context
- **Files** — attach a specific file
- **Issues** — reference an issue
- **Pull requests** — reference a PR
- **Repositories** — reference another repo
- **Extensions** — installed Copilot extensions

______________________________________________________________________

## 🔧 GitHub MCP Skills (GitHub.com)

These skills are available in Copilot Chat on GitHub.com via the built-in GitHub MCP server. You don't need to name the skill — just describe what you want:

| Skill                        | Example Prompt                                                      |
| ---------------------------- | ------------------------------------------------------------------- |
| `create_branch`              | "Create a new branch called `feature/login` in my repo"             |
| `create_or_update_file`      | "Add a file `hello.md` with content 'Hello world' to branch `main`" |
| `push_files`                 | "Push `test.md` with content 'Testing' to branch `dev`"             |
| `update_pull_request_branch` | "Update PR #42 with the latest changes from the base branch"        |
| `merge_pull_request`         | "Merge PR #42 in my repo"                                           |
| `get_me`                     | "Tell me about my GitHub account"                                   |
| `search_users`               | "Find users named 'Mona'"                                           |

**Reference**: [Using the GitHub MCP Server](https://docs.github.com/en/copilot/how-tos/context/model-context-protocol/using-the-github-mcp-server)

______________________________________________________________________

## 🌟 Hidden Gems (Often Overlooked)

### 1. `/fixTestFailure` (VS Code)

Automatically finds which test is failing, reads the error, and proposes a fix. More targeted than `/fix` — use when a specific test is red.

### 2. `@github` participant (VS Code)

Lets Copilot search GitHub directly — find examples in your org's repos, check issue history, search code across repositories.

### 3. GitHub MCP `merge_pull_request`

You can literally type "merge PR #42" in GitHub.com Copilot Chat and it will do it. No UI clicking needed.

______________________________________________________________________

## 📝 Best Practices for This Template

When using Copilot with this template's agents:

1. **Always use `@workspace`** when invoking agents from VS Code:

   ```
   @workspace Use the Developer agent to implement Feature X
   ```

1. **Use `#file` for agent instruction files**:

   ```
   @workspace Review .github/agents/developer-agent.md (#file) and implement...
   ```

1. **Use `/tests` after implementing** a new feature — generates unit tests matching your code style.

1. **Use `/explain` on compressed agent files** to understand what they do before modifying.

1. **Use `@github` to search for examples** before implementing a new pattern:

   ```
   @github Find examples of Python SQLAlchemy repository pattern in public repos
   ```

______________________________________________________________________

## 🔗 Related Knowledge

- [Serena MCP + Copilot CLI Setup](SERENA_MCP_COPILOT_CLI_SETUP.md) — Local MCP server for deeper code intelligence
- [Ollama Local API Setup](OLLAMA_LOCAL_API_SETUP.md) — Local LLM for offline use
- [GitHub MCP Server docs](https://docs.github.com/en/copilot/how-tos/context/model-context-protocol/using-the-github-mcp-server)
- [Full Cheat Sheet](https://docs.github.com/en/copilot/reference/chat-cheat-sheet)
