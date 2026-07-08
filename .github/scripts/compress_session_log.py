#!/usr/bin/env python3
"""
Session Log Compression Script

This script compresses SESSION_LOG.md by:
1. Keeping the "Current Project State" section
2. Keeping the N most recent sessions
3. Archiving older sessions to docs/session-archive/
4. Maintaining a searchable archive index

Usage:
    python scripts/compress_session_log.py [options]

Options:
    --keep-sessions N    Number of recent sessions to keep (default: 5)
    --dry-run           Show what would be done without making changes
    --force             Skip confirmation prompts
    --output-dir PATH   Archive output directory (default: docs/session-archive/)
    --help              Show this help message

Examples:
    # Interactive mode (default)
    python scripts/compress_session_log.py
    
    # Keep last 10 sessions
    python scripts/compress_session_log.py --keep-sessions 10
    
    # Preview without changes
    python scripts/compress_session_log.py --dry-run
    
    # Automated mode
    python scripts/compress_session_log.py --force --keep-sessions 5

Author: New Project Template
Date: January 23, 2026
Version: 1.0.0
"""

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Tuple, Optional


class Session:
    """Represents a development session from the log."""
    
    def __init__(self, title: str, content: str, line_number: int):
        self.title = title
        self.content = content
        self.line_number = line_number
        self.date = self._extract_date()
    
    def _extract_date(self) -> Optional[datetime]:
        """Extract date from session title."""
        # Try to match: "## Session: January 23, 2026 - Title"
        # or "## Session: 2026-01-23 - Title"
        
        # ISO format: YYYY-MM-DD
        iso_match = re.search(r'(\d{4})-(\d{2})-(\d{2})', self.title)
        if iso_match:
            year, month, day = iso_match.groups()
            try:
                return datetime(int(year), int(month), int(day))
            except ValueError:
                pass
        
        # Month name format: January 23, 2026
        month_names = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4,
            'may': 5, 'june': 6, 'july': 7, 'august': 8,
            'september': 9, 'october': 10, 'november': 11, 'december': 12
        }
        
        for month_name, month_num in month_names.items():
            pattern = rf'{month_name}\s+(\d{{1,2}}),?\s+(\d{{4}})'
            match = re.search(pattern, self.title.lower())
            if match:
                day, year = match.groups()
                try:
                    return datetime(int(year), month_num, int(day))
                except ValueError:
                    pass
        
        return None
    
    def get_year_month(self) -> Optional[str]:
        """Get year-month string for grouping (e.g., '2026_01')."""
        if self.date:
            return self.date.strftime('%Y_%m')
        return None
    
    def __str__(self) -> str:
        return f"Session: {self.title[:50]}... (line {self.line_number})"


class SessionLogCompressor:
    """Main class for compressing session logs."""
    
    def __init__(self, keep_sessions: int = 5, output_dir: str = "docs/session-archive",
                 dry_run: bool = False, force: bool = False):
        self.keep_sessions = keep_sessions
        self.output_dir = Path(output_dir)
        self.dry_run = dry_run
        self.force = force
        self.session_log_path = Path("SESSION_LOG.md")
        self.backup_path = Path("SESSION_LOG.md.backup")
        
    def run(self) -> bool:
        """Main execution method."""
        print("=" * 70)
        print("SESSION LOG COMPRESSION TOOL")
        print("=" * 70)
        print()
        
        # Check if SESSION_LOG.md exists
        if not self.session_log_path.exists():
            print(f"❌ Error: {self.session_log_path} not found")
            return False
        
        # Parse the session log
        print(f"📖 Reading {self.session_log_path}...")
        content = self._read_file(self.session_log_path)
        
        # Extract sections
        header, current_state, sessions, template = self._parse_log(content)
        
        if not sessions:
            print("ℹ️  No sessions found in SESSION_LOG.md")
            return True
        
        print(f"   Found {len(sessions)} sessions")
        print()
        
        # Determine which sessions to keep and archive
        sessions_to_keep, sessions_to_archive = self._categorize_sessions(sessions)
        
        # Display summary
        self._display_summary(sessions_to_keep, sessions_to_archive)
        
        # Check if compression is needed
        if not sessions_to_archive:
            print("✅ No compression needed - all sessions are recent enough")
            print(f"   (Keeping last {self.keep_sessions} sessions)")
            return True
        
        # Confirm action
        if not self.force and not self.dry_run:
            response = input("\n🔄 Proceed with compression? (y/n): ")
            if response.lower() != 'y':
                print("❌ Compression cancelled")
                return False
        
        if self.dry_run:
            print("\n🔍 DRY RUN - No changes will be made")
            return True
        
        # Create backup
        print(f"\n💾 Creating backup: {self.backup_path}")
        self._create_backup()
        
        try:
            # Create archives
            print(f"\n📦 Creating/updating archive files...")
            archive_files = self._create_archives(sessions_to_archive)
            
            # Update archive index
            print(f"\n📝 Updating archive index...")
            self._update_archive_index(archive_files, sessions_to_archive)
            
            # Rewrite SESSION_LOG.md
            print(f"\n✏️  Rewriting {self.session_log_path}...")
            self._rewrite_session_log(header, current_state, sessions_to_keep, template)
            
            # Display final summary
            self._display_final_summary(sessions_to_keep, sessions_to_archive, archive_files)
            
            # Offer to remove backup
            if not self.force:
                response = input(f"\n🗑️  Remove backup file? (y/n): ")
                if response.lower() == 'y':
                    self.backup_path.unlink()
                    print(f"   Backup removed: {self.backup_path}")
                else:
                    print(f"   Backup kept: {self.backup_path}")
            
            print("\n✅ Compression complete!")
            return True
            
        except Exception as e:
            print(f"\n❌ Error during compression: {e}")
            print(f"   Restoring from backup: {self.backup_path}")
            self._restore_backup()
            return False
    
    def _read_file(self, path: Path) -> str:
        """Read file content."""
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def _write_file(self, path: Path, content: str):
        """Write file content."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def _create_backup(self):
        """Create backup of SESSION_LOG.md."""
        content = self._read_file(self.session_log_path)
        self._write_file(self.backup_path, content)
    
    def _restore_backup(self):
        """Restore SESSION_LOG.md from backup."""
        if self.backup_path.exists():
            content = self._read_file(self.backup_path)
            self._write_file(self.session_log_path, content)
    
    def _parse_log(self, content: str) -> Tuple[str, str, List[Session], str]:
        """Parse SESSION_LOG.md into sections."""
        lines = content.split('\n')
        
        header = []
        current_state = []
        sessions = []
        template = []
        
        # Find section boundaries
        state_start = None
        sessions_start = None
        template_start = None
        
        for i, line in enumerate(lines):
            if line.startswith('## Current Project State'):
                state_start = i
            elif line.startswith('## Session:'):
                if sessions_start is None:
                    sessions_start = i
            elif line.startswith('### Session:') and ('Template' in line or '[Date]' in line):
                template_start = i
                break
        
        # Extract header (everything before Current Project State)
        if state_start is not None:
            header = lines[:state_start]
        
        # Extract Current Project State section
        if state_start is not None and sessions_start is not None:
            current_state = lines[state_start:sessions_start]
        elif state_start is not None:
            # No sessions yet, rest is current state
            current_state = lines[state_start:]
        
        # Extract sessions
        if sessions_start is not None:
            current_session_start = None
            current_session_title = None
            
            end_index = template_start if template_start else len(lines)
            
            for i in range(sessions_start, end_index):
                line = lines[i]
                if line.startswith('## Session:'):
                    # Save previous session
                    if current_session_start is not None:
                        session_content = '\n'.join(lines[current_session_start:i])
                        sessions.append(Session(current_session_title, session_content, current_session_start))
                    # Start new session
                    current_session_start = i
                    current_session_title = line
            
            # Save last session
            if current_session_start is not None:
                session_content = '\n'.join(lines[current_session_start:end_index])
                sessions.append(Session(current_session_title, session_content, current_session_start))
        
        # Extract template
        if template_start is not None:
            template = lines[template_start:]
        
        return ('\n'.join(header), '\n'.join(current_state), sessions, '\n'.join(template))
    
    def _categorize_sessions(self, sessions: List[Session]) -> Tuple[List[Session], List[Session]]:
        """Categorize sessions into keep and archive."""
        # Sort by date (newest first), with sessions without dates at the end
        sorted_sessions = sorted(
            sessions,
            key=lambda s: s.date if s.date else datetime.min,
            reverse=True
        )
        
        keep = sorted_sessions[:self.keep_sessions]
        archive = sorted_sessions[self.keep_sessions:]
        
        # Sort keep list back to chronological order for display
        keep.sort(key=lambda s: s.date if s.date else datetime.max)
        archive.sort(key=lambda s: s.date if s.date else datetime.max)
        
        return keep, archive
    
    def _display_summary(self, keep: List[Session], archive: List[Session]):
        """Display summary of what will be done."""
        print("📊 COMPRESSION SUMMARY")
        print("-" * 70)
        print(f"   Keep recent sessions: {len(keep)}")
        print(f"   Archive old sessions: {len(archive)}")
        print()
        
        if keep:
            print("✅ Sessions to KEEP:")
            for session in keep:
                date_str = session.date.strftime('%Y-%m-%d') if session.date else 'No date'
                prefix = "## Session: "
                if session.title.startswith(prefix):
                    display_title = session.title[len(prefix):].strip()
                else:
                    display_title = session.title.strip()
                print(f"   - {date_str}: {display_title}")
        print()
        
        if archive:
            print("📦 Sessions to ARCHIVE:")
            for session in archive:
                date_str = session.date.strftime('%Y-%m-%d') if session.date else 'No date'
                prefix = "## Session: "
                if session.title.startswith(prefix):
                    display_title = session.title[len(prefix):].strip()
                else:
                    display_title = session.title.strip()
                print(f"   - {date_str}: {display_title}")
        print()
    
    def _create_archives(self, sessions: List[Session]) -> Dict[str, List[Session]]:
        """Create archive files grouped by month."""
        # Group sessions by year-month
        groups = {}
        for session in sessions:
            year_month = session.get_year_month()
            if year_month:
                if year_month not in groups:
                    groups[year_month] = []
                groups[year_month].append(session)
            else:
                # Sessions without dates go to a special file
                if 'undated' not in groups:
                    groups['undated'] = []
                groups['undated'].append(session)
        
        # Create archive files
        for year_month, group_sessions in groups.items():
            if year_month == 'undated':
                archive_path = self.output_dir / 'SESSION_UNDATED.md'
            else:
                year = year_month[:4]
                archive_path = self.output_dir / year / f'SESSION_{year_month}.md'
            
            # Check if archive exists
            if archive_path.exists():
                print(f"   Updating existing archive: {archive_path}")
                existing_content = self._read_file(archive_path)
                # Append new sessions, avoiding duplicate separators
                base_content = existing_content.rstrip()
                new_content = base_content
                if base_content and not base_content.endswith('---'):
                    new_content += '\n\n---\n\n'
                elif base_content:
                    new_content += '\n\n'
                for session in group_sessions:
                    new_content += session.content + '\n\n---\n\n'
                self._write_file(archive_path, new_content.rstrip() + '\n')
            else:
                print(f"   Creating new archive: {archive_path}")
                # Create new archive with header
                content = self._generate_archive_header(year_month, group_sessions)
                content += '\n\n'
                for i, session in enumerate(group_sessions):
                    content += session.content
                    if i < len(group_sessions) - 1:
                        content += '\n\n---\n\n'
                self._write_file(archive_path, content + '\n')
        
        return groups
    
    def _generate_archive_header(self, year_month: str, sessions: List[Session]) -> str:
        """Generate header for archive file."""
        if year_month == 'undated':
            title = "Archived Sessions - Undated"
            archive_date = datetime.now().strftime('%B %d, %Y')
        else:
            year, month = year_month.split('_')
            month_name = datetime(int(year), int(month), 1).strftime('%B')
            title = f"Archived Sessions - {month_name} {year}"
            archive_date = datetime.now().strftime('%B %d, %Y')
        
        # Extract topics from session titles
        topics = []
        for session in sessions:
            # Extract topic from "## Session: Date - Topic"
            match = re.search(r'-\s*(.+)$', session.title)
            if match:
                topics.append(match.group(1).strip())
        
        topics_str = ", ".join(topics[:5])  # First 5 topics
        if len(topics) > 5:
            topics_str += "..."
        
        header = f"""# {title}

**Archive Date**: {archive_date}

**Sessions in this Archive**: {len(sessions)}

**Topics**: {topics_str}

**Main Log**: [SESSION_LOG.md](../../../SESSION_LOG.md)

**Archive Index**: [INDEX.md](../INDEX.md)

---
"""
        return header
    
    def _update_archive_index(self, archive_files: Dict[str, List[Session]], all_archived: List[Session]):
        """Update or create archive index."""
        index_path = self.output_dir / 'INDEX.md'
        
        # Build index content
        content = """# Session Archive Index

**Purpose**: Searchable index of all archived development sessions.

**Main Log**: See [SESSION_LOG.md](../../SESSION_LOG.md) for current state and recent sessions.

---

## Search by Date

| Year-Month | Archive File | Sessions Count | Topics |
|------------|--------------|----------------|--------|
"""
        
        # Sort archive files by year-month
        sorted_archives = sorted(archive_files.items(), reverse=True)
        
        for year_month, sessions in sorted_archives:
            if year_month == 'undated':
                file_link = '[SESSION_UNDATED.md](SESSION_UNDATED.md)'
                year_month_display = 'Undated'
            else:
                year, month = year_month.split('_')
                file_link = f'[SESSION_{year_month}.md]({year}/SESSION_{year_month}.md)'
                year_month_display = f'{year}-{month}'
            
            # Get topics
            topics = []
            for session in sessions[:3]:  # First 3 topics
                match = re.search(r'-\s*(.+)$', session.title)
                if match:
                    topic = match.group(1).strip()
                    # Shorten if too long
                    if len(topic) > 30:
                        topic = topic[:27] + '...'
                    topics.append(topic)
            topics_str = ', '.join(topics)
            
            content += f'| {year_month_display} | {file_link} | {len(sessions)} | {topics_str} |\n'
        
        content += '\n---\n\n'
        content += f"""## Archive Statistics

- **Total Archived Sessions**: {len(all_archived)}
- **Archive Files**: {len(archive_files)}
- **Last Updated**: {datetime.now().strftime('%B %d, %Y')}

---

**Note**: Archives are read-only. For recent sessions, see [SESSION_LOG.md](../../SESSION_LOG.md).
"""
        
        self._write_file(index_path, content)
        print(f"   Archive index updated: {index_path}")
    
    def _rewrite_session_log(self, header: str, current_state: str, keep_sessions: List[Session], template: str):
        """Rewrite SESSION_LOG.md with compressed content."""
        # Build new content
        content = header.rstrip() + '\n\n'
        
        # Add archive link if not present (check for specific markdown link to avoid duplicates)
        if not re.search(r'\[Archive Index\]\(docs/session-archive/INDEX\.md\)', header):
            content += '**📚 Session Archive**: Older sessions are archived in `docs/session-archive/`. See [Archive Index](docs/session-archive/INDEX.md) for searchable history.\n\n'
            content += '---\n\n'
        
        content += current_state.rstrip() + '\n\n'
        content += '---\n\n'
        content += f'## Recent Sessions (Last {len(keep_sessions)})\n\n'
        
        for i, session in enumerate(keep_sessions):
            content += session.content.rstrip() + '\n\n'
            if i < len(keep_sessions) - 1:
                content += '---\n\n'
        
        if template:
            content += '---\n\n'
            content += template.rstrip() + '\n'
        
        self._write_file(self.session_log_path, content)
    
    def _display_final_summary(self, keep: List[Session], archive: List[Session], archive_files: Dict):
        """Display final summary after compression."""
        print("\n" + "=" * 70)
        print("COMPRESSION RESULTS")
        print("=" * 70)
        print(f"✅ Sessions kept in SESSION_LOG.md: {len(keep)}")
        print(f"📦 Sessions archived: {len(archive)}")
        print(f"📁 Archive files created/updated: {len(archive_files)}")
        
        # Calculate file sizes
        current_size = self.session_log_path.stat().st_size
        with open(self.session_log_path, 'r', encoding='utf-8') as f:
            current_lines = len(f.readlines())
        
        print(f"📄 New SESSION_LOG.md size: {current_lines} lines ({current_size:,} bytes)")
        print("=" * 70)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Compress SESSION_LOG.md by archiving old sessions',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode (default)
  python scripts/compress_session_log.py
  
  # Keep last 10 sessions
  python scripts/compress_session_log.py --keep-sessions 10
  
  # Preview without changes
  python scripts/compress_session_log.py --dry-run
  
  # Automated mode
  python scripts/compress_session_log.py --force --keep-sessions 5
        """
    )
    
    parser.add_argument(
        '--keep-sessions',
        type=int,
        default=5,
        help='Number of recent sessions to keep (default: 5)'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be done without making changes'
    )
    
    parser.add_argument(
        '--force',
        action='store_true',
        help='Skip confirmation prompts'
    )
    
    parser.add_argument(
        '--output-dir',
        type=str,
        default='docs/session-archive',
        help='Archive output directory (default: docs/session-archive/)'
    )
    
    args = parser.parse_args()
    
    # Create compressor and run
    compressor = SessionLogCompressor(
        keep_sessions=args.keep_sessions,
        output_dir=args.output_dir,
        dry_run=args.dry_run,
        force=args.force
    )
    
    success = compressor.run()
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
