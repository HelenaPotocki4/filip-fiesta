#!/usr/bin/env python3
"""
Convert Markdown User Manual to DOCX Format

This script converts Markdown user manuals to professional DOCX documents
using a template for formatting and styling.

Usage:
    python scripts/convert-manual-to-docx.py \\
        --input docs/test-scenarios/USER_MANUAL_FEATURE.md \\
        --output manuals/USER_MANUAL_FEATURE.docx \\
        --template docs/manual-templates/docx-templates/default-template.docx \\
        --language en

Requirements:
    - pandoc (system package)
    - python-docx (pip package)
    - Optional: deep-translator (for translation support)
"""

import argparse
import os
import sys
import subprocess
from pathlib import Path
from typing import Optional


def check_dependencies() -> None:
    """Check if required dependencies are installed."""
    # Check for pandoc
    try:
        subprocess.run(['pandoc', '--version'], 
                      capture_output=True, check=True)
        print("✓ pandoc found")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("✗ pandoc not found. Please install pandoc:")
        print("  Ubuntu/Debian: sudo apt-get install pandoc")
        print("  macOS: brew install pandoc")
        print("  Windows: https://pandoc.org/installing.html")
        sys.exit(1)
    
    # Check for python-docx
    try:
        import docx
        print("✓ python-docx found")
    except ImportError:
        print("✗ python-docx not found. Installing...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'python-docx'])

def convert_md_to_docx(
    input_file: str,
    output_file: str,
    template_file: Optional[str] = None,
    language: str = 'en',
) -> bool:
    """
    Convert Markdown file to DOCX using pandoc.

    Args:
        input_file: Path to input .md file
        output_file: Path to output .docx file
        template_file: Path to DOCX template (optional)
        language: Target language code (default: 'en')
    """
    if not os.path.exists(input_file):
        print(f"✗ Input file not found: {input_file}")
        sys.exit(1)
    
    # Create output directory if it doesn't exist
    output_dir = os.path.dirname(output_file)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"✓ Created output directory: {output_dir}")
    
    # Build pandoc command
    cmd = [
        'pandoc',
        input_file,
        '-o', output_file,
        '--from', 'markdown',
        '--to', 'docx',
        '--standalone',
        '--toc',  # Generate table of contents
        '--toc-depth=3',  # TOC depth (H1, H2, H3)
    ]
    
    # Add template if provided
    if template_file:
        if os.path.exists(template_file):
            cmd.extend(['--reference-doc', template_file])
            print(f"✓ Using template: {template_file}")
        else:
            print(f"⚠ Template not found: {template_file}")
            print("  Continuing without template...")
    
    # Add metadata
    cmd.extend([
        '--metadata', f'lang={language}',
    ])
    
    print(f"\n🔄 Converting {input_file} to {output_file}...")
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(f"✓ Conversion successful!")
        print(f"✓ Output saved to: {output_file}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Conversion failed:")
        print(f"  {e.stderr}")
        return False

def translate_manual(input_file: str, output_file: str, target_language: str) -> Optional[str]:
    """
    Translate Markdown manual to target language.

    Args:
        input_file: Path to input .md file
        output_file: Path to output translated .md file
        target_language: Target language code (e.g., 'de', 'fr', 'es')
    """
    try:
        from deep_translator import GoogleTranslator
    except ImportError:
        print("✗ Translation requires 'deep-translator' package")
        print("  Install with: pip install deep-translator")
        sys.exit(1)
    
    print(f"\n🌍 Translating to {target_language}...")
    
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split into chunks (Google Translate has character limits)
    translator = GoogleTranslator(source='auto', target=target_language)
    
    # Translate in chunks
    # Note: This is a simple implementation. Production would need to:
    # - Preserve markdown syntax
    # - Handle code blocks separately
    # - Preserve special characters
    # - Batch requests efficiently
    
    print("⚠ Note: Translation is basic. Manual review recommended.")
    
    try:
        translated = translator.translate(content)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(translated)
        
        print(f"✓ Translation saved to: {output_file}")
        return output_file
    except Exception as e:
        print(f"✗ Translation failed: {e}")
        return None

def main() -> None:
    parser = argparse.ArgumentParser(
        description='Convert Markdown user manual to DOCX format',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic conversion
  python scripts/convert-manual-to-docx.py \\
      --input docs/test-scenarios/USER_MANUAL_LOGIN.md \\
      --output manuals/USER_MANUAL_LOGIN.docx
  
  # With template
  python scripts/convert-manual-to-docx.py \\
      --input docs/test-scenarios/USER_MANUAL_LOGIN.md \\
      --output manuals/USER_MANUAL_LOGIN.docx \\
      --template docs/manual-templates/docx-templates/default-template.docx
  
  # With translation (requires deep-translator)
  python scripts/convert-manual-to-docx.py \\
      --input docs/test-scenarios/USER_MANUAL_LOGIN.md \\
      --output manuals/USER_MANUAL_LOGIN_DE.docx \\
      --language de \\
      --translate
        """
    )
    
    parser.add_argument('--input', '-i', required=True,
                       help='Input Markdown file path')
    parser.add_argument('--output', '-o', required=True,
                       help='Output DOCX file path')
    parser.add_argument('--template', '-t',
                       help='DOCX template file path (optional)')
    parser.add_argument('--language', '-l', default='en',
                       help='Target language code (default: en)')
    parser.add_argument('--translate', action='store_true',
                       help='Translate to target language before conversion')
    parser.add_argument('--check-only', action='store_true',
                       help='Only check dependencies, do not convert')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("  Markdown to DOCX Converter")
    print("=" * 60)
    
    # Check dependencies
    check_dependencies()
    
    if args.check_only:
        print("\n✓ All dependencies installed")
        sys.exit(0)
    
    # If translation requested, translate first
    input_file = args.input
    if args.translate and args.language != 'en':
        translated_file = args.input.replace('.md', f'_{args.language}.md')
        result = translate_manual(args.input, translated_file, args.language)
        if result:
            input_file = result
        else:
            print("⚠ Translation failed, using original file")
    
    # Convert to DOCX
    success = convert_md_to_docx(
        input_file=input_file,
        output_file=args.output,
        template_file=args.template,
        language=args.language
    )
    
    if success:
        print("\n" + "=" * 60)
        print("  ✓ Conversion Complete!")
        print("=" * 60)
        
        # Show file size
        size = os.path.getsize(args.output)
        print(f"\nOutput file: {args.output}")
        print(f"File size: {size:,} bytes ({size/1024:.1f} KB)")
        
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == '__main__':
    main()
