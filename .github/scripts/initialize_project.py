#!/usr/bin/env python3
"""
Project Initialization Script

Replaces placeholders in a generated distribution with user-specific values.
Interactive mode asks for values, or use config file for automation.

Usage:
    python scripts/initialize_project.py                    # Interactive mode
    python scripts/initialize_project.py --config init.yml  # From config file
    python scripts/initialize_project.py --dry-run          # Show what would change

Author: Template Development Team
Version: 1.0.0
"""

import os
import sys
import argparse
from pathlib import Path
from typing import Dict, List

# Make PyYAML optional with friendly error message
try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


class ProjectInitializer:
    """Initializes a project by replacing placeholders"""
    
    def __init__(self, project_dir: Path, dry_run: bool = False):
        self.project_dir = project_dir
        self.dry_run = dry_run
        self.replacements: Dict[str, str] = {}
        self.files_modified = 0
        self.replacements_made = 0
        
    def load_config(self, config_file: Path) -> Dict[str, str]:
        """Load configuration from YAML file"""
        if not HAS_YAML:
            print("❌ PyYAML is required to load config files.")
            print("   Install it with: pip install pyyaml")
            sys.exit(1)
        
        try:
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
                
            # Handle empty or invalid YAML structures explicitly so we can
            # provide clear error messages instead of generic attribute errors.
            if config is None:
                config_dict = {}
            elif isinstance(config, dict):
                config_dict = config
            else:
                print(
                    f"❌ Invalid config structure in '{config_file}': "
                    "top-level YAML value must be a mapping/object."
                )
                sys.exit(1)

            replacements = config_dict.get('replacements', {})
            if not isinstance(replacements, dict):
                print(
                    f"❌ Invalid config structure in '{config_file}': "
                    "'replacements' must be a mapping/object of placeholder keys to values."
                )
                sys.exit(1)

            return {str(k): str(v) for k, v in replacements.items()}
        except Exception as e:
            print(f"❌ Error loading config '{config_file}': {e}")
            sys.exit(1)
    
    def interactive_mode(self) -> Dict[str, str]:
        """Interactively ask user for placeholder values"""
        print("\n" + "="*60)
        print("Project Initialization - Interactive Mode")
        print("="*60 + "\n")
        
        print("Please provide values for the following placeholders:")
        print("(Press Enter to skip optional fields)\n")
        
        replacements = {}
        
        # Core placeholders
        replacements['{{PROJECT_NAME}}'] = self._ask(
            "Project Name",
            "MyAwesomeProject",
            required=True
        )
        
        replacements['{{PROJECT_DESCRIPTION}}'] = self._ask(
            "Project Description",
            "A brief description of what this project does"
        )
        
        replacements['{{AUTHOR}}'] = self._ask(
            "Author Name",
            "Your Name"
        )
        
        replacements['{{AUTHOR_EMAIL}}'] = self._ask(
            "Author Email",
            "your.email@example.com"
        )
        
        replacements['{{GITHUB_USERNAME}}'] = self._ask(
            "GitHub Username",
            "yourusername"
        )
        
        # Technical placeholders
        print("\nTechnical Configuration:")
        
        replacements['{{PROGRAMMING_LANGUAGE}}'] = self._ask(
            "Programming Language",
            "Python 3.10+"
        )
        
        replacements['{{TECH_STACK}}'] = self._ask(
            "Technology Stack",
            "PyQt6, SQLAlchemy, pytest"
        )
        
        replacements['{{GUI_FRAMEWORK}}'] = self._ask(
            "GUI Framework",
            "PyQt6"
        )
        
        replacements['{{DATABASE_FRAMEWORK}}'] = self._ask(
            "Database Framework",
            "SQLAlchemy"
        )
        
        replacements['{{TEST_FRAMEWORK}}'] = self._ask(
            "Testing Framework",
            "pytest"
        )
        
        replacements['{{ARCHITECTURE_PATTERN}}'] = self._ask(
            "Architecture Pattern",
            "Layered Architecture (Presentation → Business Logic → Data)"
        )
        
        # Optional placeholders
        print("\nOptional Configuration:")
        
        replacements['{{VERSION}}'] = self._ask(
            "Initial Version",
            "0.1.0"
        )
        
        replacements['{{LICENSE}}'] = self._ask(
            "License",
            "MIT"
        )
        
        replacements['{{YEAR}}'] = self._ask(
            "Year",
            "2026"
        )
        
        # Filter out empty values
        return {k: v for k, v in replacements.items() if v}
    
    def _ask(self, prompt: str, default: str = "", required: bool = False) -> str:
        """Ask user for input with default value"""
        if default:
            prompt_text = f"  {prompt} [{default}]: "
        else:
            prompt_text = f"  {prompt}: "
        
        while True:
            value = input(prompt_text).strip()
            
            if not value and default:
                return default
            elif not value and required:
                print(f"    ⚠️  {prompt} is required. Please provide a value.")
                continue
            elif not value:
                return ""
            else:
                return value
    
    def find_files_with_placeholders(self) -> List[Path]:
        """Find all files that contain placeholders"""
        files_with_placeholders = []
        
        # Extensions to check
        text_extensions = {
            '.md', '.py', '.txt', '.yml', '.yaml', '.json', '.sh', '.ps1',
            '.html', '.css', '.js', '.ts', '.cs', '.go', '.al'
        }
        
        # Directories to skip
        skip_dirs = {'.git', '__pycache__', 'node_modules', 'venv', '.vscode'}
        
        for root, dirs, files in os.walk(self.project_dir):
            # Skip certain directories
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            
            for file in files:
                file_path = Path(root) / file
                
                # Check if file extension should be processed
                if file_path.suffix not in text_extensions:
                    continue
                
                # Check if file contains any placeholders
                try:
                    content = file_path.read_text(encoding='utf-8', errors='ignore')
                    if '{{' in content and '}}' in content:
                        files_with_placeholders.append(file_path)
                except Exception:
                    # Skip binary or unreadable files
                    continue
        
        return files_with_placeholders
    
    def replace_in_file(self, file_path: Path) -> int:
        """Replace placeholders in a single file"""
        try:
            content = file_path.read_text(encoding='utf-8')
            replacements_in_file = 0
            
            for placeholder, value in self.replacements.items():
                if placeholder in content:
                    count = content.count(placeholder)
                    content = content.replace(placeholder, value)
                    replacements_in_file += count
            
            if replacements_in_file > 0:
                if not self.dry_run:
                    file_path.write_text(content, encoding='utf-8')
                return replacements_in_file
            
            return 0
            
        except Exception as e:
            print(f"  ⚠️  Error processing {file_path}: {e}")
            return 0
    
    def initialize(self):
        """Main initialization process"""
        print(f"\n{'='*60}")
        print("Project Initialization")
        print(f"{'='*60}\n")
        
        print(f"Project directory: {self.project_dir}")
        
        if self.dry_run:
            print("🔍 DRY RUN MODE - No files will be modified\n")
        
        # Find files with placeholders
        print("\n📄 Scanning for files with placeholders...")
        files_to_process = self.find_files_with_placeholders()
        print(f"   Found {len(files_to_process)} files with placeholders")
        
        if not files_to_process:
            print("\n✅ No placeholders found. Project already initialized?")
            return
        
        # Show some example files
        if len(files_to_process) <= 10:
            print("\n   Files to process:")
            for f in files_to_process:
                print(f"     • {f.relative_to(self.project_dir)}")
        else:
            print(f"\n   Sample files:")
            for f in files_to_process[:5]:
                print(f"     • {f.relative_to(self.project_dir)}")
            print(f"     ... and {len(files_to_process) - 5} more")
        
        # Process replacements
        print(f"\n🔧 Replacing placeholders...")
        for file_path in files_to_process:
            replacements = self.replace_in_file(file_path)
            if replacements > 0:
                self.files_modified += 1
                self.replacements_made += replacements
                rel_path = file_path.relative_to(self.project_dir)
                print(f"   ✓ {rel_path} ({replacements} replacements)")
        
        # Summary
        print(f"\n{'─'*60}")
        print("Summary:")
        print(f"{'─'*60}")
        print(f"  Files modified: {self.files_modified}")
        print(f"  Total replacements: {self.replacements_made}")
        
        if self.dry_run:
            print(f"\n🔍 DRY RUN - No actual changes made")
        else:
            print(f"\n✅ Project initialized successfully!")
            print(f"\nNext steps:")
            print(f"  1. Review the changes")
            print(f"  2. Update SESSION_LOG.md with your first session")
            print(f"  3. Start developing your project!")


def create_example_config(output_path: Path):
    """Create an example configuration file"""
    example_config = {
        'replacements': {
            '{{PROJECT_NAME}}': 'MyAwesomeProject',
            '{{PROJECT_DESCRIPTION}}': 'A brief description of what this project does',
            '{{AUTHOR}}': 'Your Name',
            '{{AUTHOR_EMAIL}}': 'your.email@example.com',
            '{{GITHUB_USERNAME}}': 'yourusername',
            '{{PROGRAMMING_LANGUAGE}}': 'Python 3.10+',
            '{{TECH_STACK}}': 'PyQt6, SQLAlchemy, pytest',
            '{{GUI_FRAMEWORK}}': 'PyQt6',
            '{{DATABASE_FRAMEWORK}}': 'SQLAlchemy',
            '{{TEST_FRAMEWORK}}': 'pytest',
            '{{ARCHITECTURE_PATTERN}}': 'Layered Architecture',
            '{{VERSION}}': '0.1.0',
            '{{LICENSE}}': 'MIT',
            '{{YEAR}}': '2026'
        }
    }
    
    with open(output_path, 'w') as f:
        yaml.dump(example_config, f, default_flow_style=False, sort_keys=False)
    
    print(f"✅ Example config created: {output_path}")
    print(f"   Edit this file and run: python scripts/initialize_project.py --config {output_path}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Initialize project by replacing placeholders"
    )
    parser.add_argument(
        '--config',
        type=Path,
        help='YAML config file with replacement values'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be changed without making changes'
    )
    parser.add_argument(
        '--create-config',
        type=Path,
        help='Create example config file'
    )
    parser.add_argument(
        '--project-dir',
        type=Path,
        help='Project directory (default: current directory)'
    )
    
    args = parser.parse_args()
    
    # Create example config if requested
    if args.create_config:
        create_example_config(args.create_config)
        return
    
    # Determine project directory
    if args.project_dir:
        project_dir = args.project_dir
    else:
        project_dir = Path.cwd()
    
    if not project_dir.exists():
        print(f"❌ Project directory not found: {project_dir}")
        sys.exit(1)
    
    # Create initializer
    initializer = ProjectInitializer(project_dir, dry_run=args.dry_run)
    
    # Get replacement values
    if args.config:
        print(f"Loading configuration from: {args.config}")
        initializer.replacements = initializer.load_config(args.config)
    else:
        initializer.replacements = initializer.interactive_mode()
    
    # Confirm before proceeding (unless dry-run)
    if not args.dry_run and not args.config:
        print(f"\n{'─'*60}")
        print("Ready to initialize project with these values:")
        print(f"{'─'*60}")
        for placeholder, value in initializer.replacements.items():
            print(f"  {placeholder:30s} → {value}")
        print(f"{'─'*60}")
        
        response = input("\nProceed with initialization? [Y/n]: ").strip().lower()
        if response and response not in ['y', 'yes']:
            print("❌ Initialization cancelled")
            sys.exit(0)
    
    # Run initialization
    initializer.initialize()


if __name__ == "__main__":
    main()
