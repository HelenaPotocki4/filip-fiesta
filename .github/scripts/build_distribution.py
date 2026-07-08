#!/usr/bin/env python3
"""
Distribution Builder for Multi-Language Template Generator

This script generates clean, language-specific distributions from the template repository.
Each distribution is customized for a specific programming language and excludes template
development artifacts.

Usage:
    python scripts/build_distribution.py                    # Build all languages
    python scripts/build_distribution.py --language python  # Build specific language
    python scripts/build_distribution.py --dry-run          # Show what would be done
    python scripts/build_distribution.py --validate         # Validate configs only

Author: Template Development Team
Version: 1.0.0
"""

import os
import sys
import shutil
import argparse
import fnmatch
from pathlib import Path

try:
    import yaml
except ImportError:
    print("✗ PyYAML is required. Install with: pip install PyYAML")
    sys.exit(1)
from typing import List, Dict
from dataclasses import dataclass


@dataclass
class DistributionConfig:
    """Configuration for a language distribution"""
    language: str
    display_name: str
    description: str
    include_files: List[str]
    exclude_files: List[str]
    customizations: Dict
    readme_replacements: Dict
    dependencies_file: str
    setup_command: str
    run_command: str
    multi_app_support: bool = False


class DistributionBuilder:
    """Builds language-specific distributions from template repository"""
    
    def __init__(self, root_dir: Path, dry_run: bool = False):
        self.root_dir = root_dir
        self.build_dir = root_dir / ".github" / ".distribution-build"
        self.dist_dir = root_dir / "distribution"
        self.dry_run = dry_run
        
        # Load configurations
        self.build_config = self._load_yaml(self.build_dir / "build-config.yml")
        self.exclusions = self._load_exclusions()
        self.language_configs: Dict[str, DistributionConfig] = {}
        
    def _load_yaml(self, path: Path) -> Dict:
        """Load YAML configuration file"""
        try:
            with open(path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"❌ Error loading {path}: {e}")
            sys.exit(1)
    
    def _load_exclusions(self) -> List[str]:
        """Load global exclusion patterns"""
        exclusion_file = self.build_dir / "exclusions.txt"
        try:
            with open(exclusion_file, 'r') as f:
                return [
                    line.strip() 
                    for line in f 
                    if line.strip() and not line.strip().startswith('#')
                ]
        except Exception as e:
            print(f"❌ Error loading exclusions: {e}")
            return []
    
    def load_language_config(self, language: str) -> DistributionConfig:
        """Load configuration for a specific language"""
        config_file = self.build_dir / f"{language}-config.yml"
        
        if not config_file.exists():
            print(f"❌ Configuration file not found: {config_file}")
            sys.exit(1)
        
        config_data = self._load_yaml(config_file)
        
        return DistributionConfig(
            language=config_data.get('language', language),
            display_name=config_data.get('display_name', language.title()),
            description=config_data.get('description', ''),
            include_files=config_data.get('include_files', []),
            exclude_files=config_data.get('exclude_files', []),
            customizations=config_data.get('customizations', {}),
            readme_replacements=config_data.get('readme_replacements', {}),
            dependencies_file=config_data.get('dependencies_file', ''),
            setup_command=config_data.get('setup_command', ''),
            run_command=config_data.get('run_command', ''),
            multi_app_support=config_data.get('multi_app_support', False)
        )
    
    def should_exclude(self, file_path: Path, config: DistributionConfig) -> bool:
        """Check if a file should be excluded from distribution"""
        rel_path = file_path.relative_to(self.root_dir)
        path_str = str(rel_path)
        
        # Check global exclusions
        for pattern in self.exclusions:
            if pattern.startswith('!'):
                # Negation - explicitly include
                continue
            if fnmatch.fnmatch(path_str, pattern):
                return True
        
        # Check language-specific exclusions
        for pattern in config.exclude_files:
            if fnmatch.fnmatch(path_str, pattern) or fnmatch.fnmatch(file_path.name, pattern):
                return True
        
        return False
    
    def clean_session_log(self, dist_path: Path):
        """Create clean SESSION_LOG.md template"""
        session_log = dist_path / "SESSION_LOG.md"
        
        clean_content = """# {{PROJECT_NAME}} Development Session Log

**AI assistants must check this file at the start of each session and update it at the end.**

---

## Current Project State

### Overview
- **Project**: {{PROJECT_NAME}}
- **Status**: Initial Setup
- **Language**: {{PROGRAMMING_LANGUAGE}}
- **Framework**: {{TECH_STACK}}
- **Architecture**: {{ARCHITECTURE_PATTERN}}

### What Works
- ✅ Project structure created
- ✅ Dependencies defined
- ✅ Documentation structure ready

### Pending Work
- [ ] Define database models/entities
- [ ] Implement business logic services
- [ ] Create UI components
- [ ] Write unit tests
- [ ] Create first feature specification

### Known Issues
- None yet - fresh start!

---

## Development Sessions

### Session: [Date] - Project Initialization

**Date**: [Today's Date]

**What Was Done**:
- Created project from template
- Customized placeholders
- Set up development environment

**Next Steps**:
1. Define database models for your domain
2. Implement first feature
3. Write tests

---

**Remember**: Update this file at the end of EVERY development session!
"""
        
        if not self.dry_run:
            with open(session_log, 'w') as f:
                f.write(clean_content)
        
        print(f"  ✓ Cleaned SESSION_LOG.md")
    
    def clean_pending_updates(self, dist_path: Path):
        """Clean docs/specs/pending/ directory"""
        pending_dir = dist_path / "docs" / "specs" / "pending"
        
        if not pending_dir.exists():
            print(f"  ⚠ docs/specs/pending/ not found in distribution — skipped (validator will flag this as missing)")
            return
        
        # Remove all .md files except INDEX.md, README.md, and _SPEC_TEMPLATE.md
        for md_file in pending_dir.glob("*.md"):
            if md_file.name not in ["INDEX.md", "README.md", "_SPEC_TEMPLATE.md"]:
                if not self.dry_run:
                    md_file.unlink()
                print(f"  ✓ Removed {md_file.relative_to(dist_path)}")
        
        # Create clean INDEX.md
        index_file = pending_dir / "INDEX.md"
        clean_index = """# Pending Updates Index

Last Updated: YYYY-MM-DD (HH:MM UTC)


## 🔴 High Priority

| Spec File | Feature | Status | Estimated | Assigned |
|-----------|---------|--------|-----------|----------|
| (No items - add high priority specs here) | - | - | - | - |

## 🟡 Medium Priority

| Spec File | Feature | Status | Estimated | Assigned |
|-----------|---------|--------|-----------|----------|
| (No items - add medium priority specs here) | - | - | - | - |

## 🟢 Low Priority / Future

| Spec File | Feature | Status | Estimated | Assigned |
|-----------|---------|--------|-----------|----------|
| (No items - add low priority specs here) | - | - | - | - |

---

## Recently Completed (Archived)

| Spec File | Feature | Completed | Archive Location |
|-----------|---------|-----------|------------------|
| (No completed items yet) | - | - | - |

---

## Legend

**Status Values:**
- `Planned` - Specification complete, ready to implement
- `In Progress` - Currently being worked on
- `Testing` - Implementation complete, testing in progress
- `Blocked` - Waiting on dependency or decision
- `On Hold` - Paused, will resume later
- `Review` - Needs review before implementation

**Priority:**
- 🔴 **High** - Critical for current release
- 🟡 **Medium** - Important but not blocking
- 🟢 **Low** - Nice to have, future enhancement
"""
        
        if not self.dry_run:
            with open(index_file, 'w') as f:
                f.write(clean_index)
        
        print(f"  ✓ Cleaned docs/specs/pending/INDEX.md")
    
    def build_distribution(self, language: str):
        """Build distribution for a specific language"""
        print(f"\n{'='*60}")
        print(f"Building {language.upper()} Distribution")
        print(f"{'='*60}\n")
        
        # Load language configuration
        config = self.load_language_config(language)
        print(f"Language: {config.display_name}")
        print(f"Description: {config.description}")
        
        # Create distribution directory
        dist_name = f"{language}-template"
        dist_path = self.dist_dir / dist_name
        
        if dist_path.exists() and not self.dry_run:
            print(f"\n🗑️  Removing existing distribution: {dist_name}")
            shutil.rmtree(dist_path)
        
        if not self.dry_run:
            dist_path.mkdir(parents=True, exist_ok=True)
        
        print(f"\n📦 Copying files to {dist_name}/...")
        
        # Copy repository structure
        copied_files = 0
        excluded_files = 0
        
        for root, dirs, files in os.walk(self.root_dir):
            root_path = Path(root)
            
            # Skip distribution and build directories
            if '.distribution-build' in root_path.parts or 'distribution' in root_path.parts:
                continue
            
            # Skip .git directory
            if '.git' in root_path.parts:
                continue
            
            for file in files:
                file_path = root_path / file
                
                if self.should_exclude(file_path, config):
                    excluded_files += 1
                    continue
                
                # Calculate relative path and destination
                rel_path = file_path.relative_to(self.root_dir)
                dest_path = dist_path / rel_path
                
                if not self.dry_run:
                    dest_path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(file_path, dest_path)
                
                copied_files += 1
        
        print(f"  ✓ Copied {copied_files} files")
        print(f"  ✓ Excluded {excluded_files} files")
        
        # Post-processing
        print(f"\n🔧 Post-processing...")
        self.clean_session_log(dist_path)
        self.clean_pending_updates(dist_path)
        
        print(f"\n✅ {config.display_name} distribution built successfully!")
        print(f"📁 Location: {dist_path.relative_to(self.root_dir)}")
    
    def build_all(self):
        """Build distributions for all configured languages"""
        languages = self.build_config.get('languages', [])
        
        print(f"\n{'='*60}")
        print(f"Building All Language Distributions")
        print(f"{'='*60}")
        print(f"\nLanguages: {', '.join(languages)}")
        
        for language in languages:
            self.build_distribution(language)
        
        print(f"\n{'='*60}")
        print(f"✅ All distributions built successfully!")
        print(f"{'='*60}\n")
    
    def validate_configs(self):
        """Validate all configuration files"""
        print(f"\n{'='*60}")
        print(f"Validating Configuration Files")
        print(f"{'='*60}\n")
        
        errors = []
        
        # Check build config
        print("✓ build-config.yml loaded")
        
        # Check each language config
        languages = self.build_config.get('languages', [])
        for language in languages:
            config_file = self.build_dir / f"{language}-config.yml"
            if config_file.exists():
                try:
                    self.load_language_config(language)
                    print(f"✓ {language}-config.yml loaded")
                except Exception as e:
                    errors.append(f"{language}-config.yml: {e}")
                    print(f"❌ {language}-config.yml: {e}")
            else:
                errors.append(f"{language}-config.yml: File not found")
                print(f"❌ {language}-config.yml: File not found")
        
        # Check exclusions
        print(f"✓ exclusions.txt loaded ({len(self.exclusions)} patterns)")
        
        if errors:
            print(f"\n❌ Validation failed with {len(errors)} error(s)")
            return False
        else:
            print(f"\n✅ All configurations valid!")
            return True


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Build language-specific distributions from template repository"
    )
    parser.add_argument(
        '--language',
        help='Build distribution for specific language (python, al, csharp, typescript, go)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be done without making changes'
    )
    parser.add_argument(
        '--validate',
        action='store_true',
        help='Validate configuration files only'
    )
    
    args = parser.parse_args()
    
    # Determine root directory
    script_dir = Path(__file__).parent
    root_dir = script_dir.parent
    
    # Create builder
    builder = DistributionBuilder(root_dir, dry_run=args.dry_run)
    
    if args.dry_run:
        print("🔍 DRY RUN MODE - No changes will be made\n")
    
    # Validate configurations
    if args.validate:
        if builder.validate_configs():
            sys.exit(0)
        else:
            sys.exit(1)
    
    # Build distributions
    if args.language:
        builder.build_distribution(args.language)
    else:
        builder.build_all()


if __name__ == "__main__":
    main()
