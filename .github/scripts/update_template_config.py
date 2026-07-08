#!/usr/bin/env python3
"""
Template Configuration Manager

Updates the template configuration JSON file (.github/template-config.json)
instead of directly modifying workflow files and documentation.

This solves the GitHub Actions security restriction where workflows created
by GITHUB_TOKEN won't automatically execute.

Usage:
    python scripts/update_template_config.py --project-name "MyProject" --author "John Doe"
    python scripts/update_template_config.py --get project.name
    python scripts/update_template_config.py --check-initialized
"""

import argparse
import json
import sys
from pathlib import Path
from datetime import datetime, timezone
from typing import Any, Dict


class TemplateConfigManager:
    """Manages the template configuration JSON file."""
    
    CONFIG_PATH = Path('.github/template-config.json')
    
    def __init__(self):
        """Initialize the config manager."""
        if not self.CONFIG_PATH.exists():
            print(f"❌ Config file not found: {self.CONFIG_PATH}", file=sys.stderr)
            sys.exit(1)
        
        with open(self.CONFIG_PATH, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
    
    def get_value(self, key_path: str) -> Any:
        """
        Get a value from the config using dot notation.
        
        Args:
            key_path: Dot-separated path (e.g., 'project.name')
        
        Returns:
            The value at the specified path
        """
        keys = key_path.split('.')
        value = self.config
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return None
        
        return value
    
    def set_value(self, key_path: str, value: Any) -> None:
        """
        Set a value in the config using dot notation.
        
        Args:
            key_path: Dot-separated path (e.g., 'project.name')
            value: Value to set
        """
        keys = key_path.split('.')
        current = self.config
        
        # Navigate to the parent of the target key
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        # Set the final value
        current[keys[-1]] = value
    
    def update_multiple(self, updates: Dict[str, Any]) -> None:
        """
        Update multiple values at once.
        
        Args:
            updates: Dictionary of key_path: value pairs
        """
        for key_path, value in updates.items():
            self.set_value(key_path, value)
    
    def mark_initialized(self) -> None:
        """Mark the template as initialized with current timestamp."""
        self.set_value('template.initialized', True)
        self.set_value('template.initialization_date', datetime.now(timezone.utc).isoformat())
    
    def is_initialized(self) -> bool:
        """Check if template has been initialized."""
        return bool(self.get_value('template.initialized'))
    
    def save(self) -> None:
        """Save the config file."""
        with open(self.CONFIG_PATH, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
            f.write('\n')  # Add trailing newline
    
    def display(self) -> None:
        """Display the current configuration."""
        print(json.dumps(self.config, indent=2))


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Manage template configuration',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Initialize template with project details
  %(prog)s --project-name "MyProject" --author "John Doe" --author-email "john@example.com"
  
  # Get a specific value
  %(prog)s --get project.name
  
  # Check if initialized
  %(prog)s --check-initialized
  
  # Display entire config
  %(prog)s --display
        '''
    )
    
    # Query operations
    parser.add_argument('--get', metavar='KEY', help='Get value using dot notation (e.g., project.name)')
    parser.add_argument('--check-initialized', action='store_true', help='Check if template is initialized')
    parser.add_argument('--display', action='store_true', help='Display entire configuration')
    
    # Update operations
    parser.add_argument('--project-name', metavar='NAME', help='Set project name')
    parser.add_argument('--project-description', metavar='DESC', help='Set project description')
    parser.add_argument('--project-version', metavar='VER', help='Set project version')
    parser.add_argument('--author', metavar='NAME', help='Set author name')
    parser.add_argument('--author-email', metavar='EMAIL', help='Set author email')
    parser.add_argument('--github-username', metavar='USER', help='Set GitHub username')
    parser.add_argument('--language', metavar='LANG', help='Set programming language')
    parser.add_argument('--tech-stack', metavar='STACK', help='Set technology stack')
    parser.add_argument('--database', metavar='DB', help='Set database system')
    parser.add_argument('--architecture', metavar='ARCH', help='Set architecture pattern')
    parser.add_argument('--gui-framework', metavar='GUI', help='Set GUI framework')
    parser.add_argument('--test-framework', metavar='TEST', help='Set test framework')
    parser.add_argument('--license', metavar='LIC', help='Set license type')
    
    # Mark as initialized
    parser.add_argument('--mark-initialized', action='store_true', help='Mark template as initialized')
    
    args = parser.parse_args()
    
    # Initialize manager
    manager = TemplateConfigManager()
    
    # Handle query operations (read-only)
    if args.get:
        value = manager.get_value(args.get)
        if value is None:
            print(f"❌ Key not found: {args.get}", file=sys.stderr)
            return 1
        print(value)
        return 0
    
    if args.check_initialized:
        if manager.is_initialized():
            print("✅ Template is initialized")
            return 0
        else:
            print("⚠️  Template not initialized")
            return 1
    
    if args.display:
        manager.display()
        return 0
    
    # Handle update operations
    updates = {}
    
    if args.project_name:
        updates['project.name'] = args.project_name
    if args.project_description:
        updates['project.description'] = args.project_description
    if args.project_version:
        updates['project.version'] = args.project_version
    if args.author:
        updates['author.name'] = args.author
    if args.author_email:
        updates['author.email'] = args.author_email
    if args.github_username:
        updates['author.github_username'] = args.github_username
    if args.language:
        updates['technical.language'] = args.language
    if args.tech_stack:
        updates['technical.tech_stack'] = args.tech_stack
    if args.database:
        updates['technical.database'] = args.database
    if args.architecture:
        updates['technical.architecture'] = args.architecture
    if args.gui_framework:
        updates['technical.gui_framework'] = args.gui_framework
    if args.test_framework:
        updates['technical.test_framework'] = args.test_framework
    if args.license:
        updates['metadata.license'] = args.license
    
    # Add current date/year
    if updates:
        updates['metadata.year'] = str(datetime.now().year)
        updates['metadata.date'] = datetime.now().strftime('%B %d, %Y')
    
    # Apply updates
    if updates:
        manager.update_multiple(updates)
        print(f"✅ Updated {len(updates)} configuration value(s)")
    
    # Mark as initialized if requested
    if args.mark_initialized:
        manager.mark_initialized()
        print("✅ Template marked as initialized")
    
    # Save changes
    if updates or args.mark_initialized:
        manager.save()
        print(f"✅ Configuration saved to {manager.CONFIG_PATH}")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
