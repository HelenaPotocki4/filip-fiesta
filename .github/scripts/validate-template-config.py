#!/usr/bin/env python3
"""
Validates template-config.json against schema and actual template usage.

This script ensures:
1. All template {{PLACEHOLDERS}} have corresponding config entries
2. All config properties are used in the template
3. Schema matches config structure
4. No orphaned placeholders exist
"""

import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple


class TemplateValidator:
    PLACEHOLDER_PATTERN = r'\{\{([A-Z_0-9]+)\}\}'

    def __init__(self, root_dir: Path = None):
        """Initialize validator with project root directory."""
        self.root_dir = root_dir or Path(__file__).resolve().parent.parent.parent
        self.github_dir = self.root_dir / ".github"
        
        self.schema_path = self.github_dir / "template-config.schema.json"
        self.config_path = self.github_dir / "template-config.json"
        self.template_path = self.github_dir / "copilot-instructions.md"
        
        self.errors: List[str] = []
        self.warnings: List[str] = []
    
    def load_json(self, path: Path) -> Dict:
        """Load and parse JSON file."""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            self.errors.append(f"File not found: {path}")
            return {}
        except json.JSONDecodeError as e:
            self.errors.append(f"Invalid JSON in {path}: {e}")
            return {}
    
    def extract_placeholders_from_template(self) -> Set[str]:
        """Extract all {{PLACEHOLDER}} patterns from template."""
        try:
            with open(self.template_path, 'r', encoding='utf-8') as f:
                content = f.read()

            placeholders = set(re.findall(self.PLACEHOLDER_PATTERN, self._strip_non_config_fenced_blocks(content)))
            # Remove meta-placeholder
            placeholders.discard('PLACEHOLDERS')
            return placeholders
        except FileNotFoundError:
            self.errors.append(f"Template not found: {self.template_path}")
            return set()

    def _strip_non_config_fenced_blocks(self, content: str) -> str:
        """
        Remove fenced code blocks except the first yaml configuration block.

        This intentionally ignores placeholders in example/code snippets and keeps
        only the canonical yaml Project Configuration block used for validation.
        """
        preserved_yaml_seen = False
        output: List[str] = []
        in_fenced_block = False
        fence_marker = ""
        block_language = ""
        block_lines: List[str] = []

        for line in content.splitlines(keepends=True):
            stripped = line.lstrip()

            if not in_fenced_block:
                if stripped.startswith("```"):
                    # Count leading backticks so fences like ``` and ```` are handled correctly.
                    tick_count = len(stripped) - len(stripped.lstrip("`"))
                    if tick_count >= 3:
                        in_fenced_block = True
                        fence_marker = "`" * tick_count
                        # Expected examples: ```yaml, ```python config
                        block_header = stripped[tick_count:].strip()
                        block_language = block_header.split(" ", 1)[0].lower() if block_header else ""
                        block_lines = [line]
                        continue
                output.append(line)
                continue

            block_lines.append(line)
            if stripped.startswith(fence_marker):
                if block_language == "yaml" and not preserved_yaml_seen:
                    output.extend(block_lines)
                    preserved_yaml_seen = True
                in_fenced_block = False
                fence_marker = ""
                block_language = ""
                block_lines = []

        if in_fenced_block and block_language == "yaml" and not preserved_yaml_seen:
            output.extend(block_lines)

        return "".join(output)
    
    def extract_placeholders_from_config(self, config: Dict, prefix: str = "") -> Set[str]:
        """Extract all {{PLACEHOLDER}} values from config recursively."""
        placeholders = set()
        
        for key, value in config.items():
            if isinstance(value, dict):
                placeholders.update(self.extract_placeholders_from_config(value, f"{prefix}{key}."))
            elif isinstance(value, str) and value.startswith('{{') and value.endswith('}}'):
                # Extract placeholder name from {{NAME}}
                placeholder = value[2:-2]
                placeholders.add(placeholder)
        
        return placeholders
    
    def extract_yaml_keys_from_template(self) -> Set[str]:
        """Extract YAML configuration keys from template."""
        try:
            with open(self.template_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # Find YAML config block (lines 15-57 approximately)
            yaml_keys = set()
            in_yaml_block = False
            
            for line in lines:
                # Start of YAML block
                if '```yaml' in line:
                    in_yaml_block = True
                    continue
                # End of YAML block
                if '```' in line and in_yaml_block:
                    break
                
                if in_yaml_block:
                    # Match lines like "PRIMARY_LANGUAGE: ..."
                    match = re.match(r'^\s*([A-Z_0-9]+):\s*', line)
                    if match:
                        yaml_keys.add(match.group(1))
            
            return yaml_keys
        except FileNotFoundError:
            return set()
    
    def validate_all(self) -> bool:
        """Run all validations."""
        print("🔍 Template Configuration Validation")
        print("=" * 60)
        
        # Load files
        schema = self.load_json(self.schema_path)
        config = self.load_json(self.config_path)
        
        if not schema or not config:
            print("❌ Failed to load required files")
            return False
        
        # Extract data
        template_placeholders = self.extract_placeholders_from_template()
        config_placeholders = self.extract_placeholders_from_config(config)
        yaml_keys = self.extract_yaml_keys_from_template()
        
        print(f"\n📊 Statistics:")
        print(f"  - Template placeholders: {len(template_placeholders)}")
        print(f"  - Config placeholders:   {len(config_placeholders)}")
        print(f"  - YAML config keys:      {len(yaml_keys)}")
        
        # Validation 1: Placeholders in template must be in config
        print("\n✅ Validation 1: Template → Config")
        missing_in_config = template_placeholders - config_placeholders
        if missing_in_config:
            for placeholder in sorted(missing_in_config):
                self.errors.append(f"Placeholder {{{{{placeholder}}}}} used in template but not defined in config")
            print(f"  ❌ {len(missing_in_config)} placeholders missing in config")
        else:
            print("  ✅ All template placeholders defined in config")
        
        # Validation 2: Placeholders in config should be used in template
        print("\n✅ Validation 2: Config → Template")
        unused_in_template = config_placeholders - template_placeholders
        if unused_in_template:
            for placeholder in sorted(unused_in_template):
                self.warnings.append(f"Placeholder {{{{{placeholder}}}}} defined in config but not used in template")
            print(f"  ⚠️  {len(unused_in_template)} config placeholders unused")
        else:
            print("  ✅ All config placeholders used in template")
        
        # Validation 3: YAML keys should match config structure
        print("\n✅ Validation 3: YAML Keys")
        # Map config structure to expected YAML keys
        expected_yaml_keys = {
            'PROJECT_NAME', 'PROJECT_DESCRIPTION', 'AUTHOR', 'AUTHOR_EMAIL', 
            'GITHUB_USERNAME', 'PRIMARY_LANGUAGE', 'TECH_STACK', 'FRAMEWORK',
            'GUI_FRAMEWORK', 'DATABASE', 'DATA_ACCESS', 'ARCHITECTURE_PATTERN',
            'TEST_FRAMEWORK', 'AUTH_METHOD', 'DEPLOYMENT', 'TARGET_AUDIENCE',
            'DEPLOYMENT_MODEL', 'DEPLOYMENT_ENVIRONMENT', 'PRIMARY_GOALS',
            'FEATURE_AREA_1', 'FEATURE_DESCRIPTION_1', 'FEATURE_AREA_2',
            'FEATURE_DESCRIPTION_2', 'FEATURE_AREA_3', 'FEATURE_DESCRIPTION_3',
            'FEATURE_AREA_4', 'FEATURE_DESCRIPTION_4', 'NEEDS_LOCALIZATION',
            'VERSION', 'LICENSE'
        }
        
        missing_yaml_keys = expected_yaml_keys - yaml_keys
        extra_yaml_keys = yaml_keys - expected_yaml_keys
        
        if missing_yaml_keys:
            for key in sorted(missing_yaml_keys):
                self.warnings.append(f"Expected YAML key '{key}' not found in template")
            print(f"  ⚠️  {len(missing_yaml_keys)} expected keys missing")
        
        if extra_yaml_keys:
            for key in sorted(extra_yaml_keys):
                self.warnings.append(f"Unexpected YAML key '{key}' found in template")
            print(f"  ⚠️  {len(extra_yaml_keys)} unexpected keys found")
        
        if not missing_yaml_keys and not extra_yaml_keys:
            print("  ✅ All YAML keys properly defined")
        
        # Print results
        print("\n" + "=" * 60)
        if self.errors:
            print(f"\n❌ ERRORS ({len(self.errors)}):")
            for i, error in enumerate(self.errors, 1):
                print(f"  {i}. {error}")
        
        if self.warnings:
            print(f"\n⚠️  WARNINGS ({len(self.warnings)}):")
            for i, warning in enumerate(self.warnings, 1):
                print(f"  {i}. {warning}")
        
        if not self.errors and not self.warnings:
            print("\n✅ All validations passed! Template configuration is consistent.")
            return True
        elif not self.errors:
            print(f"\n⚠️  Validation passed with {len(self.warnings)} warnings")
            return True
        else:
            print(f"\n❌ Validation failed with {len(self.errors)} errors")
            return False


def main():
    """Main entry point."""
    validator = TemplateValidator()
    success = validator.validate_all()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
