#!/usr/bin/env python3
"""
DiskSage - Disk Space Analyzer & Usage Reporter

Instantly analyze disk space usage with smart breakdowns by directory,
file type, size, and age. Find what's eating your storage in seconds,
not minutes. Zero dependencies - pure Python standard library.

DiskSage scans directories recursively and produces actionable reports:
top largest files, directory size rankings, file type breakdowns,
age analysis for stale files, and duplicate detection. Output in
terminal, JSON, or Markdown format.

Author: ATLAS (Team Brain)
For: Logan Smith / Metaphy LLC
Version: 1.0.0
Date: February 14, 2026
License: MIT
"""

import argparse
import collections
import datetime
import hashlib
import json
import os
import stat
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

VERSION = "1.0.0"
TOOL_NAME = "DiskSage"

# Size unit constants
KB = 1024
MB = KB * 1024
GB = MB * 1024
TB = GB * 1024

# Default thresholds
DEFAULT_TOP_N = 20
DEFAULT_MIN_SIZE = 0
DEFAULT_MAX_DEPTH = -1  # unlimited
DEFAULT_FORMAT = "text"


def format_size(size_bytes: int) -> str:
    """
    Format byte count as human-readable string.

    Args:
        size_bytes: Size in bytes.

    Returns:
        Human-readable size string (e.g., '4.2 MB').

    Example:
        >>> format_size(1048576)
        '1.00 MB'
    """
    if size_bytes < 0:
        return "0 B"
    if size_bytes < KB:
        return f"{size_bytes} B"
    elif size_bytes < MB:
        return f"{size_bytes / KB:.2f} KB"
    elif size_bytes < GB:
        return f"{size_bytes / MB:.2f} MB"
    elif size_bytes < TB:
        return f"{size_bytes / GB:.2f} GB"
    else:
        return f"{size_bytes / TB:.2f} TB"


def parse_size(size_str: str) -> int:
    """
    Parse human-readable size string to bytes.

    Args:
        size_str: Size string like '10MB', '1.5GB', '500KB'.

    Returns:
        Size in bytes.

    Raises:
        ValueError: If the size string cannot be parsed.

    Example:
        >>> parse_size('10MB')
        10485760
    """
    if not size_str:
        raise ValueError("Size string cannot be empty")

    size_str = size_str.strip().upper()

    units = {
        'B': 1,
        'KB': KB,
        'MB': MB,
        'GB': GB,
        'TB': TB,
        'K': KB,
        'M': MB,
        'G': GB,
        'T': TB,
    }

    for suffix, multiplier in sorted(units.items(), key=lambda x: -len(x[0])):
        if size_str.endswith(suffix):
            number_part = size_str[:-len(suffix)].strip()
            if not number_part:
                raise ValueError(f"No number found in size string: {size_str}")
            try:
                return int(float(number_part) * multiplier)
            except ValueError:
                raise ValueError(f"Invalid number in size string: {number_part}")

    # Try parsing as plain number (bytes)
    try:
        return int(float(size_str))
    except ValueError:
        raise ValueError(f"Cannot parse size string: {size_str}")


def format_age(seconds: float) -> str:
    """
    Format age in seconds as human-readable string.

    Args:
        seconds: Age in seconds.

    Returns:
        Human-readable age (e.g., '3 months').
    """
    if seconds < 0:
        return "unknown"
    if seconds < 60:
        return f"{int(seconds)}s"
    elif seconds < 3600:
        return f"{int(seconds / 60)}m"
    elif seconds < 86400:
        return f"{int(seconds / 3600)}h"
    elif seconds < 86400 * 30:
        days = int(seconds / 86400)
        return f"{days} day{'s' if days != 1 else ''}"
    elif seconds < 86400 * 365:
        months = int(seconds / (86400 * 30))
        return f"{months} month{'s' if months != 1 else ''}"
    else:
        years = int(seconds / (86400 * 365))
        return f"{years} year{'s' if years != 1 else ''}"


class FileInfo:
    """
    Represents metadata about a single file.

    Attributes:
        path: Full path to the file.
        size: Size in bytes.
        modified: Last modification timestamp.
        extension: File extension (lowercase, with dot).
        is_hidden: Whether the file is hidden.
    """

    __slots__ = ('path', 'size', 'modified', 'extension', 'is_hidden')

    def __init__(self, path: str, size: int, modified: float,
                 extension: str, is_hidden: bool):
        self.path = path
        self.size = size
        self.modified = modified
        self.extension = extension
        self.is_hidden = is_hidden

    def age_seconds(self) -> float:
        """Return age of file in seconds from current time."""
        return time.time() - self.modified

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "path": self.path,
            "size": self.size,
            "size_human": format_size(self.size),
            "modified": datetime.datetime.fromtimestamp(
                self.modified
            ).isoformat(),
            "age": format_age(self.age_seconds()),
            "extension": self.extension,
            "is_hidden": self.is_hidden,
        }


class DirInfo:
    """
    Represents metadata about a directory.

    Attributes:
        path: Full path to the directory.
        total_size: Total size of all files within (recursive).
        file_count: Number of files within (recursive).
        depth: Depth relative to scan root.
    """

    __slots__ = ('path', 'total_size', 'file_count', 'depth')

    def __init__(self, path: str, total_size: int = 0,
                 file_count: int = 0, depth: int = 0):
        self.path = path
        self.total_size = total_size
        self.file_count = file_count
        self.depth = depth

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "path": self.path,
            "total_size": self.total_size,
            "total_size_human": format_size(self.total_size),
            "file_count": self.file_count,
            "depth": self.depth,
        }


class DiskSage:
    """
    Main class for disk space analysis.

    Scans directories and produces detailed reports on space usage
    including top files, directory sizes, type breakdowns, and age
    analysis.

    Example:
        >>> sage = DiskSage()
        >>> result = sage.scan('/path/to/dir')
        >>> print(result['summary']['total_size_human'])
        '2.34 GB'
    """

    def __init__(self, min_size: int = DEFAULT_MIN_SIZE,
                 max_depth: int = DEFAULT_MAX_DEPTH,
                 include_hidden: bool = False):
        """
        Initialize DiskSage analyzer.

        Args:
            min_size: Minimum file size in bytes to include.
            max_depth: Maximum directory depth (-1 for unlimited).
            include_hidden: Whether to include hidden files/dirs.
        """
        if min_size < 0:
            raise ValueError("min_size must be non-negative")
        self.min_size = min_size
        self.max_depth = max_depth
        self.include_hidden = include_hidden
        self._files: List[FileInfo] = []
        self._dirs: Dict[str, DirInfo] = {}
        self._errors: List[str] = []
        self._scan_root: str = ""

    def scan(self, path: str) -> Dict[str, Any]:
        """
        Scan a directory and return comprehensive disk usage analysis.

        Args:
            path: Path to the directory to scan.

        Returns:
            Dictionary containing scan results with keys:
            - summary: Overall statistics
            - top_files: Largest files
            - top_dirs: Largest directories
            - type_breakdown: Size by file extension
            - errors: Any access errors encountered

        Raises:
            FileNotFoundError: If path does not exist.
            NotADirectoryError: If path is not a directory.
        """
        target = Path(path).resolve()

        if not target.exists():
            raise FileNotFoundError(f"Path not found: {path}")
        if not target.is_dir():
            raise NotADirectoryError(f"Not a directory: {path}")

        # Reset state
        self._files = []
        self._dirs = {}
        self._errors = []
        self._scan_root = str(target)

        # Perform scan
        self._walk_directory(target, depth=0)

        # Build results
        return self._build_results()

    def _is_hidden(self, path: Path) -> bool:
        """Check if a file or directory is hidden."""
        name = path.name
        if name.startswith('.'):
            return True
        # Windows hidden attribute check
        if sys.platform == 'win32':
            try:
                attrs = os.stat(str(path)).st_file_attributes
                return bool(attrs & stat.FILE_ATTRIBUTE_HIDDEN)
            except (OSError, AttributeError):
                pass
        return False

    def _walk_directory(self, directory: Path, depth: int) -> int:
        """
        Recursively walk a directory and collect file/dir info.

        Args:
            directory: Directory to walk.
            depth: Current depth relative to scan root.

        Returns:
            Total size of the directory in bytes.
        """
        if self.max_depth >= 0 and depth > self.max_depth:
            return 0

        dir_total = 0
        dir_file_count = 0

        try:
            entries = list(directory.iterdir())
        except PermissionError:
            self._errors.append(f"Permission denied: {directory}")
            return 0
        except OSError as e:
            self._errors.append(f"OS error scanning {directory}: {e}")
            return 0

        for entry in entries:
            try:
                if not self.include_hidden and self._is_hidden(entry):
                    continue

                if entry.is_symlink():
                    continue  # Skip symlinks to avoid loops

                if entry.is_file():
                    try:
                        st = entry.stat()
                        size = st.st_size
                        modified = st.st_mtime
                    except (OSError, PermissionError) as e:
                        self._errors.append(
                            f"Cannot stat {entry}: {e}"
                        )
                        continue

                    ext = entry.suffix.lower() if entry.suffix else "(no ext)"

                    if size >= self.min_size:
                        fi = FileInfo(
                            path=str(entry),
                            size=size,
                            modified=modified,
                            extension=ext,
                            is_hidden=self._is_hidden(entry),
                        )
                        self._files.append(fi)
                        dir_total += size
                        dir_file_count += 1

                elif entry.is_dir():
                    subdir_size = self._walk_directory(entry, depth + 1)
                    dir_total += subdir_size

            except PermissionError:
                self._errors.append(f"Permission denied: {entry}")
            except OSError as e:
                self._errors.append(f"Error accessing {entry}: {e}")

        # Register this directory
        dir_info = DirInfo(
            path=str(directory),
            total_size=dir_total,
            file_count=dir_file_count,
            depth=depth,
        )
        self._dirs[str(directory)] = dir_info

        return dir_total

    def _build_results(self) -> Dict[str, Any]:
        """Build the complete results dictionary from scan data."""
        total_size = sum(f.size for f in self._files)
        total_files = len(self._files)

        # Type breakdown
        type_sizes: Dict[str, int] = collections.defaultdict(int)
        type_counts: Dict[str, int] = collections.defaultdict(int)
        for f in self._files:
            type_sizes[f.extension] += f.size
            type_counts[f.extension] += 1

        type_breakdown = []
        for ext in sorted(type_sizes, key=type_sizes.get, reverse=True):
            pct = (type_sizes[ext] / total_size * 100) if total_size > 0 else 0
            type_breakdown.append({
                "extension": ext,
                "total_size": type_sizes[ext],
                "total_size_human": format_size(type_sizes[ext]),
                "file_count": type_counts[ext],
                "percentage": round(pct, 1),
            })

        # Top files by size
        top_files = sorted(self._files, key=lambda f: f.size, reverse=True)

        # Top directories by size
        top_dirs = sorted(
            self._dirs.values(),
            key=lambda d: d.total_size,
            reverse=True
        )

        # Age analysis
        now = time.time()
        age_buckets = {
            "< 1 day": 0,
            "1-7 days": 0,
            "1-4 weeks": 0,
            "1-6 months": 0,
            "6-12 months": 0,
            "> 1 year": 0,
        }
        age_bucket_sizes = {k: 0 for k in age_buckets}

        for f in self._files:
            age = now - f.modified
            if age < 86400:
                bucket = "< 1 day"
            elif age < 86400 * 7:
                bucket = "1-7 days"
            elif age < 86400 * 28:
                bucket = "1-4 weeks"
            elif age < 86400 * 180:
                bucket = "1-6 months"
            elif age < 86400 * 365:
                bucket = "6-12 months"
            else:
                bucket = "> 1 year"
            age_buckets[bucket] += 1
            age_bucket_sizes[bucket] += f.size

        age_analysis = []
        for bucket_name in age_buckets:
            count = age_buckets[bucket_name]
            size = age_bucket_sizes[bucket_name]
            pct = (size / total_size * 100) if total_size > 0 else 0
            age_analysis.append({
                "age_range": bucket_name,
                "file_count": count,
                "total_size": size,
                "total_size_human": format_size(size),
                "percentage": round(pct, 1),
            })

        # Summary
        avg_size = total_size // total_files if total_files > 0 else 0
        dir_count = len(self._dirs)

        summary = {
            "scan_root": self._scan_root,
            "total_size": total_size,
            "total_size_human": format_size(total_size),
            "total_files": total_files,
            "total_directories": dir_count,
            "average_file_size": avg_size,
            "average_file_size_human": format_size(avg_size),
            "error_count": len(self._errors),
            "scan_timestamp": datetime.datetime.now().isoformat(),
        }

        return {
            "summary": summary,
            "top_files": [f.to_dict() for f in top_files],
            "top_dirs": [d.to_dict() for d in top_dirs],
            "type_breakdown": type_breakdown,
            "age_analysis": age_analysis,
            "errors": self._errors,
        }

    def find_old_files(self, path: str, age_days: int = 90,
                       top_n: int = DEFAULT_TOP_N) -> Dict[str, Any]:
        """
        Find files older than a specified number of days.

        Args:
            path: Directory to scan.
            age_days: Minimum age in days.
            top_n: Maximum number of results.

        Returns:
            Dictionary with old files sorted by size.

        Raises:
            ValueError: If age_days is not positive.
        """
        if age_days <= 0:
            raise ValueError("age_days must be positive")

        result = self.scan(path)
        threshold = time.time() - (age_days * 86400)

        old_files = [
            f for f in self._files
            if f.modified < threshold
        ]
        old_files.sort(key=lambda f: f.size, reverse=True)
        old_files = old_files[:top_n]

        total_old_size = sum(f.size for f in old_files)

        return {
            "scan_root": self._scan_root,
            "age_threshold_days": age_days,
            "old_file_count": len(old_files),
            "total_old_size": total_old_size,
            "total_old_size_human": format_size(total_old_size),
            "files": [f.to_dict() for f in old_files],
        }

    def find_duplicates(self, path: str,
                        top_n: int = DEFAULT_TOP_N,
                        verify_hash: bool = False) -> Dict[str, Any]:
        """
        Find potential duplicate files by size (optionally verify by hash).

        Args:
            path: Directory to scan.
            top_n: Maximum number of duplicate groups.
            verify_hash: If True, verify duplicates with SHA-256 hash.

        Returns:
            Dictionary with duplicate file groups.
        """
        self.scan(path)

        # Group by size first (fast filter)
        size_groups: Dict[int, List[FileInfo]] = collections.defaultdict(list)
        for f in self._files:
            if f.size > 0:  # Skip empty files
                size_groups[f.size].append(f)

        # Keep only groups with 2+ files (potential duplicates)
        potential_dupes = {
            s: files for s, files in size_groups.items()
            if len(files) >= 2
        }

        duplicate_groups = []

        for file_size, files in sorted(
            potential_dupes.items(), key=lambda x: -x[0]
        ):
            if verify_hash:
                # Further group by hash
                hash_groups: Dict[str, List[FileInfo]] = (
                    collections.defaultdict(list)
                )
                for f in files:
                    file_hash = self._hash_file(f.path)
                    if file_hash:
                        hash_groups[file_hash].append(f)

                for h, hfiles in hash_groups.items():
                    if len(hfiles) >= 2:
                        wasted = file_size * (len(hfiles) - 1)
                        duplicate_groups.append({
                            "size": file_size,
                            "size_human": format_size(file_size),
                            "count": len(hfiles),
                            "wasted_space": wasted,
                            "wasted_space_human": format_size(wasted),
                            "hash": h,
                            "verified": True,
                            "files": [f.to_dict() for f in hfiles],
                        })
            else:
                wasted = file_size * (len(files) - 1)
                duplicate_groups.append({
                    "size": file_size,
                    "size_human": format_size(file_size),
                    "count": len(files),
                    "wasted_space": wasted,
                    "wasted_space_human": format_size(wasted),
                    "hash": None,
                    "verified": False,
                    "files": [f.to_dict() for f in files],
                })

            if len(duplicate_groups) >= top_n:
                break

        total_wasted = sum(g["wasted_space"] for g in duplicate_groups)

        return {
            "scan_root": self._scan_root,
            "verified_by_hash": verify_hash,
            "duplicate_groups": len(duplicate_groups),
            "total_wasted_space": total_wasted,
            "total_wasted_space_human": format_size(total_wasted),
            "groups": duplicate_groups,
        }

    def _hash_file(self, filepath: str,
                   chunk_size: int = 8192) -> Optional[str]:
        """
        Compute SHA-256 hash of a file.

        Args:
            filepath: Path to the file.
            chunk_size: Read chunk size in bytes.

        Returns:
            Hex digest string, or None on error.
        """
        sha256 = hashlib.sha256()
        try:
            with open(filepath, 'rb') as f:
                while True:
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                    sha256.update(chunk)
            return sha256.hexdigest()
        except (OSError, PermissionError):
            return None


# ============================================================
# OUTPUT FORMATTERS
# ============================================================

def format_text_report(data: Dict[str, Any],
                       top_n: int = DEFAULT_TOP_N) -> str:
    """
    Format scan results as terminal-friendly text.

    Args:
        data: Scan results from DiskSage.scan().
        top_n: Number of items to show in each section.

    Returns:
        Formatted text string.
    """
    lines = []
    summary = data["summary"]

    # Header
    lines.append("=" * 70)
    lines.append(f"  DISKSAGE - Disk Space Analysis Report")
    lines.append(f"  Scanned: {summary['scan_root']}")
    lines.append(f"  Time: {summary['scan_timestamp']}")
    lines.append("=" * 70)

    # Summary
    lines.append("")
    lines.append("  SUMMARY")
    lines.append("  " + "-" * 40)
    lines.append(f"  Total Size:      {summary['total_size_human']}")
    lines.append(f"  Total Files:     {summary['total_files']:,}")
    lines.append(f"  Directories:     {summary['total_directories']:,}")
    lines.append(f"  Average Size:    {summary['average_file_size_human']}")
    if summary["error_count"] > 0:
        lines.append(
            f"  Access Errors:   {summary['error_count']}"
        )

    # Top files
    top_files = data["top_files"][:top_n]
    if top_files:
        lines.append("")
        lines.append(f"  TOP {min(top_n, len(top_files))} LARGEST FILES")
        lines.append("  " + "-" * 66)
        for i, f in enumerate(top_files, 1):
            size_str = f["size_human"].rjust(10)
            rel = _make_relative(f["path"], summary["scan_root"])
            lines.append(f"  {i:3}. {size_str}  {rel}")

    # Top directories
    top_dirs = data["top_dirs"][:top_n]
    if top_dirs:
        lines.append("")
        lines.append(f"  TOP {min(top_n, len(top_dirs))} LARGEST DIRECTORIES")
        lines.append("  " + "-" * 66)
        for i, d in enumerate(top_dirs, 1):
            size_str = d["total_size_human"].rjust(10)
            rel = _make_relative(d["path"], summary["scan_root"])
            if not rel:
                rel = "."
            count_str = f"({d['file_count']} files)"
            lines.append(f"  {i:3}. {size_str}  {rel}  {count_str}")

    # Type breakdown
    type_data = data["type_breakdown"][:top_n]
    if type_data:
        lines.append("")
        lines.append(f"  FILE TYPE BREAKDOWN")
        lines.append("  " + "-" * 66)
        lines.append(
            f"  {'Extension':<15} {'Size':>10} {'Count':>8} {'%':>6}"
        )
        lines.append("  " + "-" * 41)
        for t in type_data:
            ext = t["extension"][:15]
            lines.append(
                f"  {ext:<15} {t['total_size_human']:>10}"
                f" {t['file_count']:>8} {t['percentage']:>5.1f}%"
            )

    # Age analysis
    age_data = data.get("age_analysis", [])
    if age_data:
        lines.append("")
        lines.append("  FILE AGE ANALYSIS")
        lines.append("  " + "-" * 66)
        lines.append(
            f"  {'Age Range':<15} {'Size':>10} {'Count':>8} {'%':>6}"
        )
        lines.append("  " + "-" * 41)
        for a in age_data:
            lines.append(
                f"  {a['age_range']:<15} {a['total_size_human']:>10}"
                f" {a['file_count']:>8} {a['percentage']:>5.1f}%"
            )

    # Errors
    errors = data.get("errors", [])
    if errors:
        lines.append("")
        lines.append(f"  ACCESS ERRORS ({len(errors)})")
        lines.append("  " + "-" * 66)
        for err in errors[:10]:
            lines.append(f"  [!] {err}")
        if len(errors) > 10:
            lines.append(f"  ... and {len(errors) - 10} more errors")

    lines.append("")
    lines.append("=" * 70)
    return "\n".join(lines)


def format_old_files_text(data: Dict[str, Any]) -> str:
    """Format old files report as terminal text."""
    lines = []
    lines.append("=" * 70)
    lines.append("  DISKSAGE - Old Files Report")
    lines.append(
        f"  Scanned: {data['scan_root']}"
    )
    lines.append(
        f"  Age Threshold: {data['age_threshold_days']} days"
    )
    lines.append("=" * 70)
    lines.append("")
    lines.append(
        f"  Found {data['old_file_count']} old files "
        f"({data['total_old_size_human']} total)"
    )
    lines.append("")

    for i, f in enumerate(data["files"], 1):
        size_str = f["size_human"].rjust(10)
        age_str = f["age"]
        rel = _make_relative(f["path"], data["scan_root"])
        lines.append(f"  {i:3}. {size_str}  ({age_str} old)  {rel}")

    lines.append("")
    lines.append("=" * 70)
    return "\n".join(lines)


def format_dupes_text(data: Dict[str, Any]) -> str:
    """Format duplicate files report as terminal text."""
    lines = []
    lines.append("=" * 70)
    lines.append("  DISKSAGE - Duplicate Files Report")
    lines.append(f"  Scanned: {data['scan_root']}")
    verified = "SHA-256 verified" if data["verified_by_hash"] else "by size"
    lines.append(f"  Method: {verified}")
    lines.append("=" * 70)
    lines.append("")
    lines.append(
        f"  Found {data['duplicate_groups']} duplicate groups "
        f"(~{data['total_wasted_space_human']} wasted)"
    )

    for i, group in enumerate(data["groups"], 1):
        lines.append("")
        lines.append(
            f"  Group {i}: {group['count']} files x "
            f"{group['size_human']} "
            f"(wasted: {group['wasted_space_human']})"
        )
        if group.get("hash"):
            lines.append(f"    Hash: {group['hash'][:16]}...")
        for f in group["files"]:
            rel = _make_relative(f["path"], data["scan_root"])
            lines.append(f"    - {rel}")

    lines.append("")
    lines.append("=" * 70)
    return "\n".join(lines)


def format_markdown_report(data: Dict[str, Any],
                           top_n: int = DEFAULT_TOP_N) -> str:
    """Format scan results as Markdown."""
    lines = []
    summary = data["summary"]

    lines.append(f"# DiskSage Report")
    lines.append("")
    lines.append(f"**Scanned:** `{summary['scan_root']}`  ")
    lines.append(f"**Time:** {summary['scan_timestamp']}  ")
    lines.append("")

    # Summary table
    lines.append("## Summary")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|--------|-------|")
    lines.append(f"| Total Size | {summary['total_size_human']} |")
    lines.append(f"| Total Files | {summary['total_files']:,} |")
    lines.append(f"| Directories | {summary['total_directories']:,} |")
    lines.append(f"| Average Size | {summary['average_file_size_human']} |")
    lines.append("")

    # Top files
    top_files = data["top_files"][:top_n]
    if top_files:
        lines.append(f"## Top {len(top_files)} Largest Files")
        lines.append("")
        lines.append("| # | Size | Path |")
        lines.append("|---|------|------|")
        for i, f in enumerate(top_files, 1):
            rel = _make_relative(f["path"], summary["scan_root"])
            lines.append(f"| {i} | {f['size_human']} | `{rel}` |")
        lines.append("")

    # Type breakdown
    type_data = data["type_breakdown"][:top_n]
    if type_data:
        lines.append("## File Type Breakdown")
        lines.append("")
        lines.append("| Extension | Size | Count | % |")
        lines.append("|-----------|------|-------|---|")
        for t in type_data:
            lines.append(
                f"| {t['extension']} | {t['total_size_human']} "
                f"| {t['file_count']} | {t['percentage']}% |"
            )
        lines.append("")

    # Age analysis
    age_data = data.get("age_analysis", [])
    if age_data:
        lines.append("## File Age Analysis")
        lines.append("")
        lines.append("| Age Range | Size | Count | % |")
        lines.append("|-----------|------|-------|---|")
        for a in age_data:
            lines.append(
                f"| {a['age_range']} | {a['total_size_human']} "
                f"| {a['file_count']} | {a['percentage']}% |"
            )
        lines.append("")

    return "\n".join(lines)


def _make_relative(filepath: str, root: str) -> str:
    """Make a filepath relative to the scan root."""
    try:
        return str(Path(filepath).relative_to(root))
    except ValueError:
        return filepath


# ============================================================
# CLI INTERFACE
# ============================================================

def main():
    """CLI entry point for DiskSage."""
    # Windows console encoding fix
    if sys.platform == 'win32':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except AttributeError:
            pass

    parser = argparse.ArgumentParser(
        prog='disksage',
        description='DiskSage - Disk Space Analyzer & Usage Reporter',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  disksage scan .                    # Analyze current directory
  disksage scan /home --top 10       # Top 10 items
  disksage scan C:\\Users --min-size 100MB
  disksage types .                   # File type breakdown
  disksage old . --days 180          # Files older than 6 months
  disksage dupes . --verify          # Find duplicates with hash
  disksage scan . --format json      # JSON output
  disksage scan . --format markdown  # Markdown output

For more: https://github.com/DonkRonk17/DiskSage
        """
    )

    parser.add_argument(
        '--version', action='version',
        version=f'%(prog)s {VERSION}'
    )

    subparsers = parser.add_subparsers(dest='command', help='Command')

    # Common arguments
    def add_common_args(subparser):
        subparser.add_argument(
            'path', nargs='?', default='.',
            help='Directory to scan (default: current directory)'
        )
        subparser.add_argument(
            '--top', '-n', type=int, default=DEFAULT_TOP_N,
            help=f'Number of results (default: {DEFAULT_TOP_N})'
        )
        subparser.add_argument(
            '--format', '-f', choices=['text', 'json', 'markdown'],
            default=DEFAULT_FORMAT, dest='output_format',
            help=f'Output format (default: {DEFAULT_FORMAT})'
        )
        subparser.add_argument(
            '--min-size', type=str, default='0',
            help='Minimum file size filter (e.g., 1MB, 500KB)'
        )
        subparser.add_argument(
            '--depth', '-d', type=int, default=DEFAULT_MAX_DEPTH,
            help='Maximum scan depth (-1 for unlimited)'
        )
        subparser.add_argument(
            '--hidden', action='store_true',
            help='Include hidden files and directories'
        )

    # scan command
    scan_parser = subparsers.add_parser(
        'scan', help='Full directory scan with summary'
    )
    add_common_args(scan_parser)

    # top command
    top_parser = subparsers.add_parser(
        'top', help='Show top largest files'
    )
    add_common_args(top_parser)

    # types command
    types_parser = subparsers.add_parser(
        'types', help='Breakdown by file type'
    )
    add_common_args(types_parser)

    # old command
    old_parser = subparsers.add_parser(
        'old', help='Find old files consuming space'
    )
    add_common_args(old_parser)
    old_parser.add_argument(
        '--days', type=int, default=90,
        help='Age threshold in days (default: 90)'
    )

    # dupes command
    dupes_parser = subparsers.add_parser(
        'dupes', help='Find potential duplicate files'
    )
    add_common_args(dupes_parser)
    dupes_parser.add_argument(
        '--verify', action='store_true',
        help='Verify duplicates with SHA-256 hash (slower)'
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    # Parse min-size
    try:
        min_size = parse_size(args.min_size)
    except ValueError as e:
        print(f"[X] Invalid size: {e}", file=sys.stderr)
        return 1

    # Create analyzer
    sage = DiskSage(
        min_size=min_size,
        max_depth=args.depth,
        include_hidden=args.hidden,
    )

    try:
        if args.command == 'scan':
            data = sage.scan(args.path)
            _output(data, args.output_format, args.top,
                    format_text_report, format_markdown_report)

        elif args.command == 'top':
            data = sage.scan(args.path)
            # Only show top files
            if args.output_format == 'json':
                slim = {
                    "scan_root": data["summary"]["scan_root"],
                    "top_files": data["top_files"][:args.top],
                }
                print(json.dumps(slim, indent=2))
            else:
                lines = []
                lines.append("=" * 70)
                lines.append(
                    f"  DISKSAGE - Top {args.top} Largest Files"
                )
                lines.append(
                    f"  Scanned: {data['summary']['scan_root']}"
                )
                lines.append("=" * 70)
                lines.append("")
                for i, f in enumerate(
                    data["top_files"][:args.top], 1
                ):
                    size_str = f["size_human"].rjust(10)
                    rel = _make_relative(
                        f["path"],
                        data["summary"]["scan_root"]
                    )
                    lines.append(f"  {i:3}. {size_str}  {rel}")
                lines.append("")
                lines.append("=" * 70)
                print("\n".join(lines))

        elif args.command == 'types':
            data = sage.scan(args.path)
            if args.output_format == 'json':
                slim = {
                    "scan_root": data["summary"]["scan_root"],
                    "total_size": data["summary"]["total_size"],
                    "total_size_human": data["summary"]["total_size_human"],
                    "type_breakdown": data["type_breakdown"][:args.top],
                }
                print(json.dumps(slim, indent=2))
            else:
                lines = []
                lines.append("=" * 70)
                lines.append("  DISKSAGE - File Type Breakdown")
                lines.append(
                    f"  Scanned: {data['summary']['scan_root']}"
                )
                lines.append(
                    f"  Total: {data['summary']['total_size_human']}"
                )
                lines.append("=" * 70)
                lines.append("")
                lines.append(
                    f"  {'Extension':<15} {'Size':>10}"
                    f" {'Count':>8} {'%':>6}"
                )
                lines.append("  " + "-" * 41)
                for t in data["type_breakdown"][:args.top]:
                    ext = t["extension"][:15]
                    lines.append(
                        f"  {ext:<15} {t['total_size_human']:>10}"
                        f" {t['file_count']:>8}"
                        f" {t['percentage']:>5.1f}%"
                    )
                lines.append("")
                lines.append("=" * 70)
                print("\n".join(lines))

        elif args.command == 'old':
            data = sage.find_old_files(
                args.path, age_days=args.days, top_n=args.top
            )
            if args.output_format == 'json':
                print(json.dumps(data, indent=2))
            else:
                print(format_old_files_text(data))

        elif args.command == 'dupes':
            verify = getattr(args, 'verify', False)
            data = sage.find_duplicates(
                args.path, top_n=args.top, verify_hash=verify
            )
            if args.output_format == 'json':
                print(json.dumps(data, indent=2))
            else:
                print(format_dupes_text(data))

    except FileNotFoundError as e:
        print(f"[X] Error: {e}", file=sys.stderr)
        return 1
    except NotADirectoryError as e:
        print(f"[X] Error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\n[!] Scan cancelled.", file=sys.stderr)
        return 130
    except Exception as e:
        print(f"[X] Unexpected error: {e}", file=sys.stderr)
        return 1

    return 0


def _output(data: Dict[str, Any], fmt: str, top_n: int,
            text_fn, markdown_fn) -> None:
    """Route output to the correct formatter."""
    if fmt == 'json':
        # Limit top items in JSON too
        slim = dict(data)
        slim["top_files"] = data["top_files"][:top_n]
        slim["top_dirs"] = data["top_dirs"][:top_n]
        slim["type_breakdown"] = data["type_breakdown"][:top_n]
        print(json.dumps(slim, indent=2))
    elif fmt == 'markdown':
        print(markdown_fn(data, top_n))
    else:
        print(text_fn(data, top_n))


if __name__ == "__main__":
    sys.exit(main())
