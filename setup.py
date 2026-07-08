"""
Project Setup Script (Python Variant)

Run this script to initialize a Python project structure.
For other languages, use the appropriate scaffolding tool:
  - C#:         dotnet new console
  - Java:       mvn archetype:generate
  - TypeScript: npm init
  - Go:         go mod init
  - AL:         Use VS Code AL extension

This script is the PYTHON language variant. It creates a 3-layer
architecture (GUI → Services → Database) with testing support.
"""

import os
import sys
from pathlib import Path

# Project configuration (replaced during initialization)
PROJECT_NAME = "{{PROJECT_NAME}}"
PROJECT_DESCRIPTION = "{{PROJECT_DESCRIPTION}}"
AUTHOR = "{{AUTHOR}}"


def create_directory_structure():
    """Create standard Python project directories."""
    directories = [
        'src',
        'src/database',
        'src/services',
        'src/gui',
        'src/gui/screens',
        'src/gui/dialogs',
        'src/gui/widgets',
        'src/utils',
        'tests',
        'tests/test_database',
        'tests/test_services',
        'tests/test_gui',
        'tests/test_utils',
        'logs',
        'data',
        'backups',
        '.github/docs',
        'docs/pending-updates',
        'docs/development',
        'docs/deployment',
        'docs/archive',
    ]

    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ Created directory: {directory}")


def create_init_files():
    """Create __init__.py files in all Python packages."""
    packages = [
        'src',
        'src/database',
        'src/services',
        'src/gui',
        'src/gui/screens',
        'src/gui/dialogs',
        'src/gui/widgets',
        'src/utils',
        'tests',
        'tests/test_database',
        'tests/test_services',
        'tests/test_gui',
        'tests/test_utils',
    ]

    for package in packages:
        init_file = Path(package) / '__init__.py'
        if not init_file.exists():
            init_file.write_text('')
            print(f"✓ Created: {init_file}")


def create_env_example():
    """Create .env.example file."""
    env_content = f"""# {PROJECT_NAME} Configuration

# Application
APP_NAME={PROJECT_NAME}
APP_VERSION=1.0.0
DEBUG=False

# Database
DATABASE_URL=sqlite:///data/{PROJECT_NAME.lower()}.db

# Logging
LOG_LEVEL_CONSOLE=INFO
LOG_LEVEL_FILE=DEBUG
LOG_DIRECTORY=logs

# Security
SECRET_KEY=change-this-in-production
"""

    Path('.env.example').write_text(env_content)
    print("✓ Created: .env.example")


def show_next_steps():
    """Display next steps for user."""
    print("\n" + "=" * 60)
    print(f"🎉 {PROJECT_NAME} project structure created successfully!")
    print("=" * 60)
    print("\n📋 NEXT STEPS:\n")
    print("1. Customize .github/copilot-instructions.md for your domain")
    print("2. Update .github/agents/ for your project context")
    print("3. Create virtual environment: python -m venv .venv")
    print("4. Activate venv: .\\.venv\\Scripts\\Activate.ps1 (Windows)")
    print("5. Install dependencies: pip install -r requirements.txt")
    print("6. Define your database models in src/database/models.py")
    print("7. Start coding!")
    print("\n💡 TIP: Use Copilot agents for faster development")
    print("   Developer agent - For implementation")
    print("   Reviewer agent - For specs and reviews")
    print("\n📚 Documentation: docs/development/")
    print("🤖 Agents: .github/agents/")
    print("📝 Session Log: SESSION_LOG.md")
    print("\n" + "=" * 60)


def main():
    """Main setup function."""
    print("\n" + "=" * 60)
    print(f"Setting up {PROJECT_NAME} (Python)")
    print("=" * 60 + "\n")

    print("Creating directory structure...")
    create_directory_structure()

    print("\nCreating Python package files...")
    create_init_files()

    print("\nCreating .env.example...")
    create_env_example()

    show_next_steps()


if __name__ == "__main__":
    main()
