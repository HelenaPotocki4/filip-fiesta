#!/usr/bin/env python3
"""
Distribution Validation Script

Tests that generated distributions are clean and properly configured.
Validates:
- No template development artifacts
- Placeholders preserved
- Clean INDEX.md and SESSION_LOG.md
- Required structure present
- No TEMPLATE_*.md files

Usage:
    python scripts/validate_distribution.py                    # Validate all distributions
    python scripts/validate_distribution.py --language python  # Validate specific language
    python scripts/validate_distribution.py --build-first      # Build then validate

Author: Template Development Team
Version: 1.0.0
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path
from typing import List


class DistributionValidator:
    """Validates generated language distributions"""
    
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.dist_dir = root_dir / "distribution"
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.passed_checks: List[str] = []
        
    def validate_distribution(self, language: str) -> bool:
        """Validate a single language distribution"""
        print(f"\n{'='*60}")
        print(f"Validating {language.upper()} Distribution")
        print(f"{'='*60}\n")
        
        dist_name = f"{language}-template"
        dist_path = self.dist_dir / dist_name
        
        if not dist_path.exists():
            self.errors.append(f"Distribution directory not found: {dist_path}")
            print(f"❌ Distribution not found: {dist_path}")
            return False
        
        # Reset counters for this distribution
        self.errors = []
        self.warnings = []
        self.passed_checks = []
        
        # Run all validation checks
        self._check_no_template_artifacts(dist_path)
        self._check_placeholders_preserved(dist_path)
        self._check_clean_session_log(dist_path)
        self._check_clean_pending_updates(dist_path)
        self._check_required_structure(dist_path)
        self._check_no_template_md_files(dist_path)
        self._check_no_feature_specs(dist_path)
        
        # Report results
        print(f"\n{'─'*60}")
        print("Validation Results:")
        print(f"{'─'*60}")
        
        if self.passed_checks:
            print(f"\n✅ Passed ({len(self.passed_checks)}):")
            for check in self.passed_checks:
                print(f"   ✓ {check}")
        
        if self.warnings:
            print(f"\n⚠️  Warnings ({len(self.warnings)}):")
            for warning in self.warnings:
                print(f"   • {warning}")
        
        if self.errors:
            print(f"\n❌ Errors ({len(self.errors)}):")
            for error in self.errors:
                print(f"   ✗ {error}")
            print(f"\n❌ Validation FAILED for {language}")
            return False
        else:
            print(f"\n✅ All checks passed for {language}!")
            return True
    
    def _check_no_template_artifacts(self, dist_path: Path):
        """Check that template development artifacts are excluded"""
        artifacts = [
            "TEMPLATE_CHANGELOG.md",
            "TEMPLATE_FEATURES.md",
            "TEMPLATE_README.md",
            "TEMPLATE_UPDATE_SUMMARY.md",
            ".distribution-build",
        ]
        
        found_artifacts = []
        for artifact in artifacts:
            if (dist_path / artifact).exists():
                found_artifacts.append(artifact)
        
        if found_artifacts:
            self.errors.append(f"Template artifacts found: {', '.join(found_artifacts)}")
        else:
            self.passed_checks.append("No template development artifacts present")
    
    def _check_placeholders_preserved(self, dist_path: Path):
        """Check that placeholders are preserved (not replaced)"""
        placeholders = [
            "{{PROJECT_NAME}}",
            "{{PROJECT_DESCRIPTION}}",
            "{{AUTHOR}}",
        ]
        
        # Check in key files
        test_files = [
            "README.md",
            "setup.py",
            ".github/copilot-instructions.md"
        ]
        
        found_placeholders = {}
        for test_file in test_files:
            file_path = dist_path / test_file
            if file_path.exists():
                try:
                    content = file_path.read_text()
                    file_placeholders = []
                    for placeholder in placeholders:
                        if placeholder in content:
                            file_placeholders.append(placeholder)
                    if file_placeholders:
                        found_placeholders[test_file] = file_placeholders
                except Exception as e:
                    self.warnings.append(f"Could not read {test_file}: {e}")
        
        if found_placeholders:
            self.passed_checks.append(f"Placeholders preserved in {len(found_placeholders)} files")
        else:
            self.warnings.append("No placeholders found in test files (might be replaced?)")
    
    def _check_clean_session_log(self, dist_path: Path):
        """Check that SESSION_LOG.md is clean template"""
        session_log = dist_path / "SESSION_LOG.md"
        
        if not session_log.exists():
            self.warnings.append("SESSION_LOG.md not found")
            return
        
        try:
            content = session_log.read_text()
            
            # Should have placeholder structure
            if "{{PROJECT_NAME}}" not in content:
                self.errors.append("SESSION_LOG.md missing {{PROJECT_NAME}} placeholder")
            
            # Should NOT have actual session entries (template-specific)
            template_indicators = [
                "Session: January",
                "Session: 2026-01",
                "FEATURE_PLACEHOLDER_AUTOMATION",
            ]
            
            has_template_sessions = any(indicator in content for indicator in template_indicators)
            if has_template_sessions:
                self.errors.append("SESSION_LOG.md contains template development sessions")
            else:
                self.passed_checks.append("SESSION_LOG.md is clean template")
                
        except Exception as e:
            self.errors.append(f"Error reading SESSION_LOG.md: {e}")
    
    def _check_clean_pending_updates(self, dist_path: Path):
        """Check that docs/specs/pending/ is clean"""
        pending_dir = dist_path / "docs" / "specs" / "pending"

        if not pending_dir.exists():
            self.errors.append("docs/specs/pending/ directory not found")
            return
        
        # Check INDEX.md is clean
        index_file = pending_dir / "INDEX.md"
        if index_file.exists():
            try:
                content = index_file.read_text()
                
                # Should have table structure
                if "| Spec File |" not in content:
                    self.errors.append("INDEX.md missing table structure")
                
                # Should NOT have actual specs listed
                if "FEATURE_" in content and ".md" in content:
                    self.errors.append("INDEX.md contains filled specification entries")
                else:
                    self.passed_checks.append("INDEX.md is clean (no filled specs)")
                    
            except Exception as e:
                self.errors.append(f"Error reading INDEX.md: {e}")
        else:
            self.warnings.append("INDEX.md not found in pending-updates")
        
        # Check for FEATURE_*.md files (should not exist)
        feature_specs = list(pending_dir.glob("FEATURE_*.md"))
        if feature_specs:
            self.errors.append(f"Found {len(feature_specs)} FEATURE_*.md files (should be excluded)")
        else:
            self.passed_checks.append("No FEATURE_*.md specs present")
    
    def _check_required_structure(self, dist_path: Path):
        """Check that required directories and files exist"""
        required_items = [
            "README.md",
            "docs",
            "docs/specs/pending",
            ".github",
            ".github/copilot-instructions.md",
            "scripts",
        ]
        
        missing = []
        for item in required_items:
            if not (dist_path / item).exists():
                missing.append(item)
        
        if missing:
            self.errors.append(f"Missing required structure: {', '.join(missing)}")
        else:
            self.passed_checks.append("All required structure present")
    
    def _check_no_template_md_files(self, dist_path: Path):
        """Check that TEMPLATE_*.md files are excluded"""
        template_files = list(dist_path.glob("TEMPLATE_*.md"))
        
        if template_files:
            file_names = [f.name for f in template_files]
            self.errors.append(f"TEMPLATE_*.md files found: {', '.join(file_names)}")
        else:
            self.passed_checks.append("No TEMPLATE_*.md files present")
    
    def _check_no_feature_specs(self, dist_path: Path):
        """Check that feature specification files are excluded"""
        pending_dir = dist_path / "docs" / "specs" / "pending"

        if not pending_dir.exists():
            return
        
        # Look for any .md files that should be excluded
        excluded_patterns = ["FEATURE_", "UPDATE_", "BUG_"]
        
        found_specs = []
        for pattern in excluded_patterns:
            specs = list(pending_dir.glob(f"{pattern}*.md"))
            found_specs.extend(specs)
        
        if found_specs:
            spec_names = [f.name for f in found_specs]
            self.errors.append(f"Specification files found: {', '.join(spec_names)}")
        else:
            self.passed_checks.append("No template specification files present")
    
    def validate_all(self, languages: List[str]) -> bool:
        """Validate all specified language distributions"""
        print(f"\n{'='*60}")
        print(f"Validating All Distributions")
        print(f"{'='*60}")
        print(f"\nLanguages to validate: {', '.join(languages)}")
        
        results = {}
        for language in languages:
            results[language] = self.validate_distribution(language)
        
        # Summary
        print(f"\n{'='*60}")
        print("Overall Summary")
        print(f"{'='*60}\n")
        
        passed = sum(1 for r in results.values() if r)
        failed = len(results) - passed
        
        for language, result in results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"  {status}: {language}")
        
        print(f"\nTotal: {passed} passed, {failed} failed out of {len(results)}")
        
        return all(results.values())


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Validate generated language distributions"
    )
    parser.add_argument(
        '--language',
        help='Validate specific language distribution (python, al, csharp, typescript, go)'
    )
    parser.add_argument(
        '--build-first',
        action='store_true',
        help='Build distributions before validating'
    )
    
    args = parser.parse_args()
    
    # Determine root directory
    script_dir = Path(__file__).parent
    root_dir = script_dir.parent
    
    # Build first if requested
    if args.build_first:
        print("Building distributions first...\n")
        build_script = script_dir / "build_distribution.py"
        
        try:
            if args.language:
                subprocess.run(
                    [sys.executable, str(build_script), "--language", args.language],
                    check=True
                )
            else:
                subprocess.run(
                    [sys.executable, str(build_script)],
                    check=True
                )
        except subprocess.CalledProcessError as e:
            print(f"\n❌ Build failed with exit code {e.returncode}")
            sys.exit(1)
        
        print("\nBuild complete. Starting validation...\n")
    
    # Create validator
    validator = DistributionValidator(root_dir)
    
    # Determine which languages to validate
    if args.language:
        languages = [args.language]
    else:
        # Check which distributions exist
        dist_dir = root_dir / "distribution"
        if dist_dir.exists():
            languages = [
                d.name.replace("-template", "")
                for d in dist_dir.iterdir()
                if d.is_dir() and d.name.endswith("-template")
            ]
        else:
            print("❌ Distribution directory not found. Run build_distribution.py first.")
            sys.exit(1)
    
    if not languages:
        print("❌ No distributions found to validate.")
        sys.exit(1)
    
    # Run validation
    if len(languages) == 1:
        success = validator.validate_distribution(languages[0])
    else:
        success = validator.validate_all(languages)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
