"""Knowledge MCP Server — first-run setup wizard.

Usage:
    python setup_wizard.py              # interactive setup
    python setup_wizard.py --check      # validate current config, no changes
    python setup_wizard.py --unregister # remove scheduled task + config files
    python setup_wizard.py --service    # non-interactive: (re)install Windows Service
                                        #   from existing .env + config.json
                                        #   requires: .env present, .venv present, Admin
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

_HERE = Path(__file__).parent

# ANSI colours (disabled on non-TTY or Windows without ANSI support)
_COLOUR = sys.stdout.isatty() and (os.name != "nt" or os.environ.get("WT_SESSION") or os.environ.get("TERM_PROGRAM"))

def _c(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if _COLOUR else text

def ok(msg: str)   -> None: print(_c("32", "  [OK] ") + msg)
def warn(msg: str) -> None: print(_c("33", "  [!!] ") + msg)
def info(msg: str) -> None: print(_c("36", "  [..] ") + msg)
def err(msg: str)  -> None: print(_c("31", "  [ERR] ") + msg)


# ---------------------------------------------------------------------------
# Repo root detection
# ---------------------------------------------------------------------------

def _find_repo_root() -> Path | None:
    """Walk up from the wizard script until a .git directory is found."""
    for parent in [_HERE] + list(_HERE.parents):
        git = parent / ".git"
        if git.is_dir():   # must be a directory, not a submodule .git file
            return parent
    return None


# ---------------------------------------------------------------------------
# Prompt helpers
# ---------------------------------------------------------------------------

def _prompt(label: str, default: str) -> str:
    hint = _c("2", f"[{default}]") if default else ""
    answer = input(f"  {label} {hint}: ").strip()
    return answer if answer else default


def _prompt_yn(label: str, default: bool) -> bool:
    hint = "[Y/n]" if default else "[y/N]"
    answer = input(f"  {label} {hint}: ").strip().lower()
    if not answer:
        return default
    return answer.startswith("y")


# ---------------------------------------------------------------------------
# .gitignore check
# ---------------------------------------------------------------------------

def _env_is_gitignored(repo_root: Path) -> bool:
    gitignore = repo_root / ".gitignore"
    if not gitignore.exists():
        # also check server-local .gitignore
        gitignore = _HERE / ".gitignore"
    if not gitignore.exists():
        return False
    lines = gitignore.read_text(encoding="utf-8").splitlines()
    return any(ln.strip() in (".env", "*.env", "knowledge-mcp-server/.env") for ln in lines)


# ---------------------------------------------------------------------------
# Windows Task Scheduler
# ---------------------------------------------------------------------------

_SERVICE_NAME = "KnowledgeMCP"


def _is_admin() -> bool:
    """Return True if the current process has administrator privileges."""
    try:
        import ctypes
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def _find_nssm():
    """Return the path to nssm.exe, or None if not installed."""
    result = subprocess.run(["where.exe", "nssm"], capture_output=True, text=True)
    if result.returncode == 0:
        return result.stdout.strip().splitlines()[0]
    return None


def _install_service(
    python_exe: Path, server_py: Path, log_file: Path,
    enable_watch: bool = True, fts_only: bool = False,
) -> bool:
    """Install and start KnowledgeMCP as a Windows Service via NSSM."""
    nssm = _find_nssm()
    if not nssm:
        err("nssm not found. Install it with: winget install nssm")
        return False

    # Build AppParameters: script path + optional mode flags
    params_parts = [str(server_py)]
    if not enable_watch:
        params_parts.append("--no-watch")
    if fts_only:
        params_parts.append("--fts-only")
    app_params = " ".join(params_parts)

    steps = [
        [nssm, "install", _SERVICE_NAME, str(python_exe)],
        [nssm, "set", _SERVICE_NAME, "AppParameters", app_params],
        [nssm, "set", _SERVICE_NAME, "AppDirectory", str(server_py.parent)],
        [nssm, "set", _SERVICE_NAME, "AppStdout", str(log_file)],
        [nssm, "set", _SERVICE_NAME, "AppStderr", str(log_file)],
        [nssm, "set", _SERVICE_NAME, "AppRotateFiles", "1"],
        [nssm, "set", _SERVICE_NAME, "AppRotateBytes", "10485760"],
        [nssm, "set", _SERVICE_NAME, "Start", "SERVICE_AUTO_START"],
    ]
    for cmd in steps:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            err(f"nssm {cmd[1]} failed: {result.stderr.strip() or result.stdout.strip()}")
            return False

    # If OllamaService is registered, make KnowledgeMCP start after it
    sc_result = subprocess.run(
        ["sc.exe", "query", "OllamaService"],
        capture_output=True, text=True
    )
    if sc_result.returncode == 0:   # 0 = exists; 1060 = not found; other = SCM error
        dep_result = subprocess.run([nssm, "set", _SERVICE_NAME, "DependOnService", "OllamaService"],
                                    capture_output=True, text=True)
        if dep_result.returncode == 0:
            ok("OllamaService detected — KnowledgeMCP will start after it")
        else:
            # warn() prints even in unattended runs; _install_service() still returns True
            # because the service itself installed successfully — only the boot-ordering
            # link is missing. The user can set it manually: nssm set KnowledgeMCP DependOnService OllamaService
            warn(f"Could not set DependOnService: {dep_result.stderr.strip() or dep_result.stdout.strip()}")

    # Start immediately and verify
    start_result = subprocess.run([nssm, "start", _SERVICE_NAME], capture_output=True, text=True)
    if start_result.returncode != 0:
        warn(f"Service installed but failed to start: {start_result.stderr.strip() or start_result.stdout.strip()}")
        warn(f"Start manually: sc start {_SERVICE_NAME}")
    return True


def _remove_service() -> bool:
    """Stop and remove the KnowledgeMCP Windows Service via NSSM."""
    nssm = _find_nssm()
    if not nssm:
        err("nssm not found -- remove manually: sc delete " + _SERVICE_NAME)
        return False
    subprocess.run([nssm, "stop", _SERVICE_NAME], capture_output=True, text=True)
    result = subprocess.run(
        [nssm, "remove", _SERVICE_NAME, "confirm"],
        capture_output=True, text=True,
    )
    return result.returncode == 0


# ---------------------------------------------------------------------------
# .mcp.json registration
# ---------------------------------------------------------------------------

def _register_mcp_json(repo_root: Path, port: int) -> None:
    mcp_json = repo_root / ".mcp.json"
    entry = {"type": "http", "url": f"http://127.0.0.1:{port}/mcp"}
    if mcp_json.exists():
        try:
            data = json.loads(mcp_json.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            data = {}
    else:
        data = {}
    data.setdefault("mcpServers", {})["knowledge"] = entry
    mcp_json.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    ok(f"Registered in {mcp_json.relative_to(repo_root)}")


# ---------------------------------------------------------------------------
# --check mode
# ---------------------------------------------------------------------------

def cmd_check() -> int:
    print("\nValidating current Knowledge MCP Server configuration...\n")
    issues = 0

    env_file = _HERE / ".env"
    config_file = _HERE / "config.json"

    if not env_file.exists():
        warn(".env not found — run setup_wizard.py to create it")
        issues += 1
    else:
        ok(".env exists")

    if not config_file.exists():
        warn("config.json not found")
        issues += 1
    else:
        ok("config.json exists")
        try:
            cfg = json.loads(config_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            err(f"config.json is not valid JSON: {e}")
            issues += 1
            cfg = {}

        repo_root_env = None
        if env_file.exists():
            for line in env_file.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line.startswith("KNOWLEDGE_REPO_ROOT="):
                    repo_root_env = line.partition("=")[2].strip().strip('"').strip("'")
                    break

        repo_root = Path(repo_root_env) if repo_root_env else _HERE.parent

        articles = repo_root / cfg.get("articles_dir", "docs/articles")
        if articles.exists():
            ok(f"articles_dir exists: {articles}")
        else:
            err(f"articles_dir not found: {articles}")
            issues += 1

        github = repo_root / cfg.get("instruction_dir", ".github")
        if github.exists():
            ok(f"instruction_dir exists: {github}")
        else:
            warn(f"instruction_dir not found: {github}")

    venv = _HERE / ".venv"
    if venv.exists():
        ok(".venv found")
    else:
        warn(".venv not found — run install.ps1 first")
        issues += 1

    db = _HERE / "knowledge.db"
    if db.exists():
        size_mb = round(db.stat().st_size / (1024 * 1024), 1)
        ok(f"knowledge.db exists ({size_mb} MB)")
    else:
        info("knowledge.db not found — will be created on first run")

    print()
    if issues == 0:
        ok("All checks passed.")
    else:
        warn(f"{issues} issue(s) found.")
    return 0 if issues == 0 else 1


# ---------------------------------------------------------------------------
# --unregister mode
# ---------------------------------------------------------------------------

def cmd_unregister() -> int:
    print("\nUnregistering Knowledge MCP Server...\n")

    if not _is_admin():
        warn("Administrator privileges required to remove a Windows Service.")
        warn(f"Re-run as Administrator, or remove manually: sc delete {_SERVICE_NAME}")
    elif _remove_service():
        ok(f"Windows Service '{_SERVICE_NAME}' removed")
    else:
        warn(f"Could not remove service '{_SERVICE_NAME}' (may not exist or nssm not found)")

    env_file = _HERE / ".env"
    if env_file.exists() and _prompt_yn("Delete .env?", False):
        env_file.unlink()
        ok(".env deleted")

    config_file = _HERE / "config.json"
    if config_file.exists() and _prompt_yn("Delete config.json?", False):
        config_file.unlink()
        ok("config.json deleted")

    print()
    ok("Done. Unregister the MCP server in Claude Code settings if still registered.")
    return 0


# ---------------------------------------------------------------------------
# Main interactive setup
# ---------------------------------------------------------------------------

def cmd_setup() -> int:
    print()
    print(_c("1", "  Knowledge MCP Server — Setup Wizard"))
    print(_c("2", "  " + "─" * 40))
    print()

    # 1. Detect repo root
    detected = _find_repo_root()
    default_root = str(detected) if detected else str(_HERE.parent)
    info(f"Auto-detected repo root: {default_root}")
    print()

    repo_root_str = _prompt("Repo root path", default_root)
    repo_root = Path(repo_root_str).expanduser().resolve()
    if not repo_root.exists():
        err(f"Path does not exist: {repo_root}")
        return 1

    # 2. Validate key subdirs
    articles_dir = repo_root / "docs" / "articles"
    github_dir   = repo_root / ".github"
    if not articles_dir.exists():
        warn(f"docs/articles/ not found in {repo_root} — server will watch it once created")
    else:
        ok(f"docs/articles/ found")
    if not github_dir.exists():
        warn(f".github/ not found in {repo_root} — instruction indexing will be skipped")
    else:
        ok(f".github/ found")

    print()

    # 3. Server config prompts
    port = int(_prompt("Port", "9130"))
    host = _prompt("Host", "127.0.0.1")
    model_ttl = int(_prompt("Model TTL (seconds idle before unload; 0=never)", "600"))
    enable_watch = _prompt_yn("Enable file watcher?", True)
    fts_only = _prompt_yn("FTS-only mode (no semantic embeddings)?", False)

    print()

    # 4. Preview
    print(_c("1", "  Configuration to write:"))
    print(f"    Repo root  : {repo_root}")
    print(f"    Host:Port  : {host}:{port}")
    print(f"    Model TTL  : {model_ttl}s")
    print(f"    Watcher    : {'on' if enable_watch else 'off'}")
    print(f"    FTS-only   : {'yes' if fts_only else 'no (hybrid search)'}")
    print()

    if not _prompt_yn("Write these settings?", True):
        info("Aborted — no files changed.")
        return 0

    # 5. Write .env
    env_file = _HERE / ".env"
    if not _env_is_gitignored(repo_root) and not ((_HERE / ".gitignore").exists() and
            ".env" in (_HERE / ".gitignore").read_text()):
        warn(".env may not be gitignored — check your .gitignore before committing")

    env_lines = [
        f"KNOWLEDGE_REPO_ROOT={repo_root}",
        f"KNOWLEDGE_HOST={host}",
        f"KNOWLEDGE_PORT={port}",
        f"KNOWLEDGE_MODEL_TTL={model_ttl}",
    ]
    env_file.write_text("\n".join(env_lines) + "\n", encoding="utf-8")
    ok(f"Written: {env_file}")

    # 6. Update config.json (partial merge — preserve unknown keys)
    config_file = _HERE / "config.json"
    if config_file.exists():
        try:
            cfg = json.loads(config_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            cfg = {}
    else:
        cfg = {}

    cfg["enable_watch"] = enable_watch
    cfg["fts_only"] = fts_only
    # Only set path keys to defaults if they're not already present
    cfg.setdefault("articles_dir", "docs/articles")
    cfg.setdefault("index_md", "docs/articles/INDEX.md")
    cfg.setdefault("guide_dirs", ["docs/domains", "docs/languages", "docs/development"])
    cfg.setdefault("instruction_dir", ".github")
    cfg.setdefault("instruction_globs", [
        "HOW_TO_*.md", "REPOSITORY_SETUP.md", "QUICK_START*.md",
        "TEMPLATE_FEATURES.md", "README.md",
    ])
    config_file.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    ok(f"Written: {config_file}")

    # 7. Register in .mcp.json
    if _prompt_yn("Register in .mcp.json (Claude Code integration)?", True):
        _register_mcp_json(repo_root, port)

    # 8. Windows Service (NSSM)
    server_py = _HERE / "server.py"
    python_exe = _HERE / ".venv" / "Scripts" / "python.exe"
    if os.name == "nt" and server_py.exists() and python_exe.exists() and _prompt_yn(
        "Install as a Windows Service (starts at boot, auto-restarts on crash)?", False
    ):
        if not _is_admin():
            warn("Administrator privileges required to install a Windows Service.")
            print()
            info("Re-run this wizard as Administrator, or install manually:")
            print(f'    nssm install {_SERVICE_NAME} "{python_exe}" "{server_py}"')
            print(f'    nssm set {_SERVICE_NAME} AppDirectory "{_HERE}"')
            print(f"    nssm set {_SERVICE_NAME} Start SERVICE_AUTO_START")
            print(f"    nssm start {_SERVICE_NAME}")
        else:
            nssm = _find_nssm()
            if not nssm:
                warn("nssm is not installed. Install it first, then re-run this wizard.")
                print()
                info("Install nssm:")
                print("    winget install nssm")
                print("    # or download from: nssm.cc")
            else:
                log_dir = _HERE / "logs"
                log_dir.mkdir(exist_ok=True)
                log_file = log_dir / "service.log"
                if _install_service(python_exe, server_py, log_file, enable_watch, fts_only):
                    ok(f"Windows Service '{_SERVICE_NAME}' installed and started")
                    print()
                    info("Manage the service:")
                    print(f"    sc start {_SERVICE_NAME}")
                    print(f"    sc stop  {_SERVICE_NAME}")
                    print(f"    sc query {_SERVICE_NAME}")
                    print(f"    Logs: {log_file}")
                    print()
                    info("To remove later:  python setup_wizard.py --unregister")
                else:
                    warn("Service installation failed -- start manually with .\\start.ps1")

    # 9. Next steps
    print()
    print(_c("1", "  Setup complete! Next steps:"))
    print()
    if not (_HERE / ".venv").exists():
        print("    1. Install dependencies:")
        if os.name == "nt":
            print(f"       .\\install.ps1")
        else:
            print(f"       ./install.sh")
        print()
        print("    2. Start the server:")
    else:
        print("    Start the server:")
    if os.name == "nt":
        print(f"       cd {_HERE}")
        print(f"       .\\start.ps1")
    else:
        print(f"       cd {_HERE}")
        print(f"       ./start.sh")
    print()
    print(f"    Dashboard : http://{host}:{port}/ui")
    print(f"    MCP       : http://{host}:{port}/mcp")
    print()

    return 0


# ---------------------------------------------------------------------------
# --service mode (non-interactive re/install)
# ---------------------------------------------------------------------------

def cmd_service() -> int:
    """Non-interactive: (re)install KnowledgeMCP Windows Service from existing config.

    Preconditions (fails with a clear error if not met):
      - .env must exist  (run interactive wizard first for initial config)
      - .venv must exist (run install.ps1 first)
      - must be running as Administrator
    """
    print("\nInstalling KnowledgeMCP Windows Service (non-interactive)...\n")

    if os.name != "nt":
        err("--service is Windows-only.")
        return 1

    if not _is_admin():
        err("Administrator privileges required. Re-run as Administrator.")
        return 1

    env_file = _HERE / ".env"
    if not env_file.exists():
        err("No .env found in " + str(_HERE))
        err("Run 'python setup_wizard.py' for initial interactive setup first.")
        return 1

    python_exe = _HERE / ".venv" / "Scripts" / "python.exe"
    if not python_exe.exists():
        err(f"Virtual environment not found: {python_exe}")
        err("Run install.ps1 first.")
        return 1

    server_py = _HERE / "server.py"

    # Read config.json for enable_watch / fts_only (defaults if absent)
    config_file = _HERE / "config.json"
    cfg: dict = {}
    if config_file.exists():
        try:
            cfg = json.loads(config_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            warn("config.json is not valid JSON -- using defaults (watch=on, fts_only=off)")
    enable_watch: bool = cfg.get("enable_watch", True)
    fts_only: bool     = cfg.get("fts_only", False)

    nssm = _find_nssm()
    if not nssm:
        err("nssm not found. Install with: winget install nssm")
        return 1

    # Remove existing service if already registered (clean reinstall)
    sc_query = subprocess.run(["sc.exe", "query", _SERVICE_NAME], capture_output=True, text=True)
    if sc_query.returncode == 0:
        info(f"Existing {_SERVICE_NAME} found -- stopping and removing before reinstall...")
        subprocess.run([nssm, "stop", _SERVICE_NAME], capture_output=True, text=True)
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            r = subprocess.run(["sc.exe", "query", _SERVICE_NAME], capture_output=True, text=True)
            if "STOPPED" in r.stdout:
                break
            time.sleep(1)
        rm = subprocess.run([nssm, "remove", _SERVICE_NAME, "confirm"], capture_output=True, text=True)
        if rm.returncode != 0:
            warn(f"nssm remove returned {rm.returncode}: {rm.stderr.strip() or rm.stdout.strip()}")

    log_dir  = _HERE / "logs"
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / "service.log"

    if _install_service(python_exe, server_py, log_file, enable_watch, fts_only):
        ok(f"Windows Service '{_SERVICE_NAME}' installed and started")
        print()
        info("Manage the service:")
        print(f"    sc start {_SERVICE_NAME}")
        print(f"    sc stop  {_SERVICE_NAME}")
        print(f"    sc query {_SERVICE_NAME}")
        print(f"    Logs: {log_file}")
        print()
        info("To remove later:  python setup_wizard.py --unregister")
        return 0
    else:
        err("Service installation failed -- start manually with .\\start.ps1")
        return 1


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description="Knowledge MCP Server setup wizard")
    parser.add_argument("--check",      action="store_true", help="Validate current config without making changes")
    parser.add_argument("--unregister", action="store_true", help="Remove Windows Service and config files")
    parser.add_argument("--service",    action="store_true",
                        help="Non-interactive: (re)install Windows Service from existing .env + config.json")
    args = parser.parse_args()

    if args.check:
        return cmd_check()
    if args.unregister:
        return cmd_unregister()
    if args.service:
        return cmd_service()
    return cmd_setup()


if __name__ == "__main__":
    sys.exit(main())
