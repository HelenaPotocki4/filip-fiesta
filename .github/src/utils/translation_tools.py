"""
Translation management tools for the application.

This module provides tools for:
1. Extracting translatable strings from source code
2. Validating that all strings use tr() function
3. Generating XLIFF files for professional translation
4. Auto-updating translation files with new keys
"""

import ast
import json
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional
from datetime import datetime
from xml.etree.ElementTree import Element, SubElement, ElementTree, tostring
from xml.dom import minidom

from src.utils.logging_config import get_logger

logger = get_logger(__name__)


def flatten_dict(d: Dict, prefix: str = '') -> List[Tuple[str, str]]:
    """
    Flatten nested dictionary into dot-notation keys.
    
    Args:
        d: Dictionary to flatten
        prefix: Current key prefix for recursion
        
    Returns:
        List of (key, value) tuples with dot-notation keys
        
    Example:
        >>> flatten_dict({'a': {'b': 'value'}})
        [('a.b', 'value')]
    """
    items = []
    for key, value in d.items():
        new_key = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            items.extend(flatten_dict(value, new_key))
        else:
            items.append((new_key, value))
    return items


class TranslationKeyExtractor(ast.NodeVisitor):
    """
    AST visitor that extracts all tr() function calls from Python code.
    
    This visitor walks through the Abstract Syntax Tree of Python files
    and collects all translation keys used in tr() calls.
    """
    
    def __init__(self):
        self.keys: Set[str] = set()
        self.errors: List[Tuple[int, str]] = []
        
    def visit_Call(self, node: ast.Call):
        """Visit function call nodes."""
        # Check if this is a tr() call
        if isinstance(node.func, ast.Name) and node.func.id == 'tr':
            if node.args and isinstance(node.args[0], ast.Constant):
                key = node.args[0].value
                if isinstance(key, str):
                    self.keys.add(key)
        
        self.generic_visit(node)


class HardcodedStringDetector(ast.NodeVisitor):
    """
    AST visitor that detects hardcoded strings in GUI code.
    
    This detector finds string literals that should be using tr() but aren't.
    It checks for strings in:
    - QLabel constructor calls
    - QPushButton constructor calls
    - QMessageBox calls
    - setWindowTitle calls
    - setText calls
    - setPlaceholderText calls
    """
    
    # Strings to ignore (technical strings, not user-facing)
    IGNORED_PATTERNS = [
        r'^$',  # Empty strings
        r'^\s+$',  # Whitespace only
        r'^[0-9]+$',  # Numbers only
        r'^(?:[a-zA-Z0-9_-]+/)*[a-zA-Z0-9_.-]+\.(?:json|xml|txt|csv|tsv|ini|cfg|conf|log|pdf|png|jpe?g|gif|bmp|ico|py|js|css|html|md|rst|yml|yaml|toml)$',  # File names/paths with common extensions
        r'^https?://',  # URLs
        r'^color:',  # CSS
        r'^background-color:',  # CSS
        r'^font-',  # CSS
        r'^QPushButton',  # Qt stylesheets
        r'^QLabel',  # Qt stylesheets
        r'^\{.*\}$',  # Format strings placeholders only
    ]
    
    # GUI methods that should use translations
    TRANSLATABLE_METHODS = [
        'QLabel', 'QPushButton', 'QMessageBox', 'QAction',
        'setWindowTitle', 'setText', 'setPlaceholderText',
        'setTitle', 'setLabel', 'information', 'warning', 
        'critical', 'question', 'about'
    ]
    
    def __init__(self, filename: str):
        self.filename = filename
        self.violations: List[Tuple[int, str, str]] = []
        
    def _should_ignore(self, string: str) -> bool:
        """Check if string should be ignored."""
        for pattern in self.IGNORED_PATTERNS:
            if re.match(pattern, string):
                return True
        return False
    
    def _is_translatable_call(self, node: ast.Call) -> bool:
        """Check if this call should use translations."""
        # Check function name
        if isinstance(node.func, ast.Name):
            return node.func.id in self.TRANSLATABLE_METHODS
        
        # Check method calls (e.g., self.setWindowTitle)
        if isinstance(node.func, ast.Attribute):
            return node.func.attr in self.TRANSLATABLE_METHODS
        
        return False
    
    def _is_tr_call(self, node: ast.AST) -> bool:
        """Check if a node is a call to tr() function."""
        if isinstance(node, ast.Call):
            # Check if it's a direct call to 'tr'
            if isinstance(node.func, ast.Name) and node.func.id == 'tr':
                return True
        return False
    
    def visit_Call(self, node: ast.Call):
        """Visit function call nodes."""
        if self._is_translatable_call(node):
            # Check arguments for string literals
            for arg in node.args:
                # Skip if argument is already a tr() call
                if self._is_tr_call(arg):
                    continue
                
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    string = arg.value
                    
                    # Skip ignored strings
                    if self._should_ignore(string):
                        continue
                    
                    # This is a hardcoded string that should use tr()
                    self.violations.append((
                        node.lineno,
                        string,
                        f"Hardcoded string found: '{string}'"
                    ))
        
        self.generic_visit(node)


class TranslationManager:
    """
    Manages translation files and XLIFF generation.
    
    Features:
    - Extract translation keys from source code
    - Validate no hardcoded strings exist
    - Generate XLIFF files for professional translation
    - Auto-update JSON translation files with new keys
    """
    
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)
        self.src_dir = self.project_root / "src"
        self.translations_dir = self.project_root / "src" / "translations"
        self.gui_dir = self.src_dir / "gui"
        
    def extract_translation_keys(self) -> Set[str]:
        """
        Extract all translation keys used in source code.
        
        Returns:
            Set of translation keys (e.g., 'login.username', 'common.ok')
        """
        keys = set()
        
        # Find all Python files in src/gui
        if not self.gui_dir.exists():
            logger.warning(f"GUI directory not found: {self.gui_dir}")
            return keys
        
        python_files = list(self.gui_dir.rglob("*.py"))
        logger.info(f"Scanning {len(python_files)} Python files for translation keys...")
        
        for py_file in python_files:
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    source = f.read()
                
                tree = ast.parse(source, filename=str(py_file))
                extractor = TranslationKeyExtractor()
                extractor.visit(tree)
                keys.update(extractor.keys)
                
            except SyntaxError as e:
                logger.error(f"Syntax error in {py_file}: {e}")
            except Exception as e:
                logger.error(f"Error processing {py_file}: {e}")
        
        logger.info(f"Extracted {len(keys)} unique translation keys")
        return keys
    
    def detect_hardcoded_strings(self) -> List[Tuple[str, int, str, str]]:
        """
        Detect hardcoded strings that should use tr().
        
        Returns:
            List of tuples: (filename, line_number, string, message)
        """
        violations = []
        
        if not self.gui_dir.exists():
            logger.warning(f"GUI directory not found: {self.gui_dir}")
            return violations
        
        python_files = list(self.gui_dir.rglob("*.py"))
        logger.info(f"Scanning {len(python_files)} Python files for hardcoded strings...")
        
        for py_file in python_files:
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    source = f.read()
                
                tree = ast.parse(source, filename=str(py_file))
                detector = HardcodedStringDetector(str(py_file))
                detector.visit(tree)
                
                for line_no, string, message in detector.violations:
                    violations.append((
                        str(py_file.relative_to(self.project_root)),
                        line_no,
                        string,
                        message
                    ))
                
            except SyntaxError as e:
                logger.error(f"Syntax error in {py_file}: {e}")
            except Exception as e:
                logger.error(f"Error processing {py_file}: {e}")
        
        logger.info(f"Found {len(violations)} hardcoded string violations")
        return violations
    
    def load_json_translations(self, language: str) -> Dict:
        """
        Load JSON translation file.
        
        Args:
            language: Language code (e.g., 'en', 'hr')
        
        Returns:
            Dictionary of translations
        """
        json_file = self.translations_dir / f"{language}.json"
        
        if not json_file.exists():
            logger.warning(f"Translation file not found: {json_file}")
            return {}
        
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading {json_file}: {e}")
            return {}
    
    def save_json_translations(self, language: str, translations: Dict):
        """
        Save JSON translation file.
        
        Args:
            language: Language code
            translations: Dictionary of translations
        """
        json_file = self.translations_dir / f"{language}.json"
        
        try:
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(translations, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved translations to {json_file}")
        except Exception as e:
            logger.error(f"Error saving {json_file}: {e}")
    
    def update_translations_with_new_keys(self, used_keys: Set[str]):
        """
        Update JSON translation files with new keys.
        
        For each used key not in translations, adds it with a placeholder value.
        
        Args:
            used_keys: Set of translation keys found in source code
        """
        for lang_file in self.translations_dir.glob("*.json"):
            lang = lang_file.stem
            translations = self.load_json_translations(lang)
            
            added_keys = []
            
            for key in sorted(used_keys):
                # Parse key (e.g., 'login.username' -> 'login', 'username')
                parts = key.split('.')
                
                if len(parts) < 2:
                    logger.warning(f"Invalid key format: {key}")
                    continue
                
                # Navigate to nested dict
                current = translations
                for part in parts[:-1]:
                    if part not in current:
                        current[part] = {}
                    current = current[part]
                
                # Add key if missing
                final_key = parts[-1]
                if final_key not in current:
                    # Create placeholder value
                    placeholder = f"[TODO: {key}]"
                    current[final_key] = placeholder
                    added_keys.append(key)
            
            if added_keys:
                logger.info(f"Added {len(added_keys)} new keys to {lang}.json")
                self.save_json_translations(lang, translations)
    
    def generate_xliff(self, source_lang: str = 'en', target_lang: Optional[str] = None):
        """
        Generate XLIFF 1.2 file from JSON translations.
        
        Args:
            source_lang: Source language code
            target_lang: Target language code (if None, creates template)
        """
        source_translations = self.load_json_translations(source_lang)
        target_translations = self.load_json_translations(target_lang) if target_lang else {}
        
        if not source_translations:
            logger.error(f"No source translations found for {source_lang}")
            return
        
        # Create XLIFF structure
        xliff = Element('xliff', {
            'version': '1.2',
            'xmlns': 'urn:oasis:names:tc:xliff:document:1.2'
        })
        
        file_elem = SubElement(xliff, 'file', {
            'original': f'src/translations/{source_lang}.json',
            'source-language': source_lang,
            'target-language': target_lang if target_lang else source_lang,
            'datatype': 'json'
        })
        
        header = SubElement(file_elem, 'header')
        tool = SubElement(header, 'tool', {
            'tool-id': 'app-translation-tool',
            'tool-name': '{{PROJECT_NAME}} Translation Manager',
            'tool-version': '1.0'
        })
        
        body = SubElement(file_elem, 'body')
        
        # Flatten translations and create trans-units
        flat_source = flatten_dict(source_translations)
        flat_target = flatten_dict(target_translations) if target_translations else []
        target_dict = dict(flat_target)
        
        for key, source_text in sorted(flat_source):
            # Skip metadata
            if key.startswith('meta.'):
                continue
            
            trans_unit = SubElement(body, 'trans-unit', {'id': key})
            
            source_elem = SubElement(trans_unit, 'source')
            source_elem.text = str(source_text)
            
            target_elem = SubElement(trans_unit, 'target')
            target_text = target_dict.get(key, '')
            target_elem.text = str(target_text) if target_text else ''
            
            if not target_text:
                target_elem.set('state', 'needs-translation')
            else:
                target_elem.set('state', 'translated')
        
        # Pretty print XML
        rough_string = tostring(xliff, encoding='unicode')
        reparsed = minidom.parseString(rough_string)
        pretty_xml = reparsed.toprettyxml(indent='  ')
        
        # Fix XML declaration (remove space before ?>)
        pretty_xml = pretty_xml.replace('<?xml version="1.0" ?>', '<?xml version="1.0"?>')
        
        # Remove extra blank lines
        pretty_xml = '\n'.join([line for line in pretty_xml.split('\n') if line.strip()])
        
        # Save XLIFF file
        if target_lang:
            xliff_file = self.translations_dir / f"{source_lang}_{target_lang}.xliff"
        else:
            xliff_file = self.translations_dir / f"{source_lang}.xliff"
        
        try:
            with open(xliff_file, 'w', encoding='utf-8') as f:
                f.write(pretty_xml)
            logger.info(f"Generated XLIFF file: {xliff_file}")
        except Exception as e:
            logger.error(f"Error writing XLIFF file: {e}")
    
    def validate_translations(self) -> bool:
        """
        Validate that all strings in GUI code use tr().
        
        Returns:
            True if all validations pass, False otherwise
        """
        violations = self.detect_hardcoded_strings()
        
        if violations:
            logger.error(f"Found {len(violations)} hardcoded string violations:")
            for filename, line_no, string, message in violations:
                logger.error(f"  {filename}:{line_no} - {message}")
            return False
        
        logger.info("✓ All GUI strings use tr() function")
        return True
    
    def build_translations(self):
        """
        Complete build process for translations:
        1. Extract keys from source code
        2. Validate no hardcoded strings
        3. Update JSON files with new keys
        4. Generate XLIFF files
        """
        logger.info("=" * 60)
        logger.info("Building translations...")
        logger.info("=" * 60)
        
        # Step 1: Extract keys
        logger.info("\n[1/4] Extracting translation keys from source code...")
        used_keys = self.extract_translation_keys()
        
        # Step 2: Validate (optional - can be strict or warning)
        logger.info("\n[2/4] Validating for hardcoded strings...")
        is_valid = self.validate_translations()
        
        if not is_valid:
            logger.warning("⚠ Validation failed - hardcoded strings found!")
            logger.warning("Please replace hardcoded strings with tr() calls")
            # Note: We continue anyway to update translations
        
        # Step 3: Update JSON files
        logger.info("\n[3/4] Updating JSON translation files with new keys...")
        self.update_translations_with_new_keys(used_keys)
        
        # Step 4: Generate XLIFF files
        logger.info("\n[4/4] Generating XLIFF files...")
        self.generate_xliff('en')  # English template
        self.generate_xliff('en', 'hr')  # English -> Croatian
        
        logger.info("\n" + "=" * 60)
        logger.info("✓ Translation build complete!")
        logger.info("=" * 60)


def main():
    """Run translation build process."""
    import sys
    
    # Determine project root
    script_path = Path(__file__).resolve()
    project_root = script_path.parent.parent.parent
    
    manager = TranslationManager(project_root)
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == 'extract':
            keys = manager.extract_translation_keys()
            print(f"Extracted {len(keys)} keys:")
            for key in sorted(keys):
                print(f"  - {key}")
        
        elif command == 'validate':
            is_valid = manager.validate_translations()
            sys.exit(0 if is_valid else 1)
        
        elif command == 'update':
            keys = manager.extract_translation_keys()
            manager.update_translations_with_new_keys(keys)
        
        elif command == 'xliff':
            manager.generate_xliff('en')
            manager.generate_xliff('en', 'hr')
        
        elif command == 'build':
            manager.build_translations()
        
        else:
            print(f"Unknown command: {command}")
            print("Usage: python translation_tools.py [extract|validate|update|xliff|build]")
            sys.exit(1)
    else:
        # Default: full build
        manager.build_translations()


if __name__ == '__main__':
    main()
