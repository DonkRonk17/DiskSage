#!/usr/bin/env python3
"""
Comprehensive test suite for DiskSage v1.0.

Tests cover:
- Utility functions (format_size, parse_size, format_age)
- Core scanning functionality
- Edge cases and error handling
- Old file detection
- Duplicate detection
- Output formatting
- CLI argument parsing

Run: python test_disksage.py
"""

import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from disksage import (
    DiskSage,
    FileInfo,
    DirInfo,
    format_size,
    parse_size,
    format_age,
    format_text_report,
    format_markdown_report,
    format_old_files_text,
    format_dupes_text,
    KB, MB, GB, TB,
)


class TestFormatSize(unittest.TestCase):
    """Test the format_size utility function."""

    def test_bytes(self):
        """Test byte-level formatting."""
        self.assertEqual(format_size(0), "0 B")
        self.assertEqual(format_size(1), "1 B")
        self.assertEqual(format_size(512), "512 B")
        self.assertEqual(format_size(1023), "1023 B")

    def test_kilobytes(self):
        """Test kilobyte formatting."""
        self.assertEqual(format_size(1024), "1.00 KB")
        self.assertEqual(format_size(1536), "1.50 KB")
        self.assertEqual(format_size(10240), "10.00 KB")

    def test_megabytes(self):
        """Test megabyte formatting."""
        self.assertEqual(format_size(MB), "1.00 MB")
        self.assertEqual(format_size(int(1.5 * MB)), "1.50 MB")
        self.assertEqual(format_size(100 * MB), "100.00 MB")

    def test_gigabytes(self):
        """Test gigabyte formatting."""
        self.assertEqual(format_size(GB), "1.00 GB")
        self.assertEqual(format_size(int(2.5 * GB)), "2.50 GB")

    def test_terabytes(self):
        """Test terabyte formatting."""
        self.assertEqual(format_size(TB), "1.00 TB")

    def test_negative(self):
        """Test negative sizes return 0 B."""
        self.assertEqual(format_size(-1), "0 B")
        self.assertEqual(format_size(-1024), "0 B")


class TestParseSize(unittest.TestCase):
    """Test the parse_size utility function."""

    def test_parse_bytes(self):
        """Test parsing byte values."""
        self.assertEqual(parse_size("100"), 100)
        self.assertEqual(parse_size("0"), 0)
        self.assertEqual(parse_size("100B"), 100)

    def test_parse_kilobytes(self):
        """Test parsing kilobyte values."""
        self.assertEqual(parse_size("1KB"), KB)
        self.assertEqual(parse_size("10K"), 10 * KB)
        self.assertEqual(parse_size("1.5KB"), int(1.5 * KB))

    def test_parse_megabytes(self):
        """Test parsing megabyte values."""
        self.assertEqual(parse_size("1MB"), MB)
        self.assertEqual(parse_size("10M"), 10 * MB)
        self.assertEqual(parse_size("100MB"), 100 * MB)

    def test_parse_gigabytes(self):
        """Test parsing gigabyte values."""
        self.assertEqual(parse_size("1GB"), GB)
        self.assertEqual(parse_size("2G"), 2 * GB)

    def test_parse_terabytes(self):
        """Test parsing terabyte values."""
        self.assertEqual(parse_size("1TB"), TB)

    def test_case_insensitive(self):
        """Test case insensitivity."""
        self.assertEqual(parse_size("10mb"), 10 * MB)
        self.assertEqual(parse_size("1gb"), GB)
        self.assertEqual(parse_size("100kb"), 100 * KB)

    def test_whitespace(self):
        """Test whitespace handling."""
        self.assertEqual(parse_size("  10MB  "), 10 * MB)

    def test_empty_raises(self):
        """Test empty string raises ValueError."""
        with self.assertRaises(ValueError):
            parse_size("")

    def test_invalid_raises(self):
        """Test invalid input raises ValueError."""
        with self.assertRaises(ValueError):
            parse_size("not_a_size")

    def test_no_number_raises(self):
        """Test unit-only input raises ValueError."""
        with self.assertRaises(ValueError):
            parse_size("MB")


class TestFormatAge(unittest.TestCase):
    """Test the format_age utility function."""

    def test_seconds(self):
        """Test sub-minute formatting."""
        self.assertEqual(format_age(30), "30s")
        self.assertEqual(format_age(0), "0s")

    def test_minutes(self):
        """Test minute formatting."""
        self.assertEqual(format_age(120), "2m")
        self.assertEqual(format_age(300), "5m")

    def test_hours(self):
        """Test hour formatting."""
        self.assertEqual(format_age(7200), "2h")

    def test_days(self):
        """Test day formatting."""
        self.assertEqual(format_age(86400), "1 day")
        self.assertEqual(format_age(86400 * 5), "5 days")

    def test_months(self):
        """Test month formatting."""
        self.assertEqual(format_age(86400 * 45), "1 month")
        self.assertEqual(format_age(86400 * 90), "3 months")

    def test_years(self):
        """Test year formatting."""
        self.assertEqual(format_age(86400 * 400), "1 year")
        self.assertEqual(format_age(86400 * 730), "2 years")

    def test_negative(self):
        """Test negative age returns unknown."""
        self.assertEqual(format_age(-1), "unknown")


class TestFileInfo(unittest.TestCase):
    """Test the FileInfo data class."""

    def test_creation(self):
        """Test FileInfo creation."""
        fi = FileInfo(
            path="/test/file.txt",
            size=1024,
            modified=time.time(),
            extension=".txt",
            is_hidden=False,
        )
        self.assertEqual(fi.path, "/test/file.txt")
        self.assertEqual(fi.size, 1024)
        self.assertEqual(fi.extension, ".txt")
        self.assertFalse(fi.is_hidden)

    def test_age_seconds(self):
        """Test age calculation."""
        fi = FileInfo(
            path="/test.txt", size=0,
            modified=time.time() - 3600,
            extension=".txt", is_hidden=False,
        )
        age = fi.age_seconds()
        self.assertAlmostEqual(age, 3600, delta=5)

    def test_to_dict(self):
        """Test dictionary serialization."""
        fi = FileInfo(
            path="/test.txt", size=1024,
            modified=time.time(),
            extension=".txt", is_hidden=False,
        )
        d = fi.to_dict()
        self.assertIn("path", d)
        self.assertIn("size", d)
        self.assertIn("size_human", d)
        self.assertIn("modified", d)
        self.assertIn("age", d)
        self.assertEqual(d["size_human"], "1.00 KB")


class TestDirInfo(unittest.TestCase):
    """Test the DirInfo data class."""

    def test_creation(self):
        """Test DirInfo creation."""
        di = DirInfo(path="/test/dir", total_size=MB, file_count=10, depth=2)
        self.assertEqual(di.path, "/test/dir")
        self.assertEqual(di.total_size, MB)
        self.assertEqual(di.file_count, 10)
        self.assertEqual(di.depth, 2)

    def test_to_dict(self):
        """Test dictionary serialization."""
        di = DirInfo(path="/test", total_size=GB, file_count=100, depth=0)
        d = di.to_dict()
        self.assertEqual(d["total_size_human"], "1.00 GB")
        self.assertEqual(d["file_count"], 100)


class TestDiskSageInit(unittest.TestCase):
    """Test DiskSage initialization."""

    def test_defaults(self):
        """Test default initialization."""
        sage = DiskSage()
        self.assertEqual(sage.min_size, 0)
        self.assertEqual(sage.max_depth, -1)
        self.assertFalse(sage.include_hidden)

    def test_custom_params(self):
        """Test custom parameter initialization."""
        sage = DiskSage(min_size=1024, max_depth=3, include_hidden=True)
        self.assertEqual(sage.min_size, 1024)
        self.assertEqual(sage.max_depth, 3)
        self.assertTrue(sage.include_hidden)

    def test_negative_min_size_raises(self):
        """Test negative min_size raises ValueError."""
        with self.assertRaises(ValueError):
            DiskSage(min_size=-1)


class TestDiskSageScan(unittest.TestCase):
    """Test DiskSage scanning functionality."""

    def setUp(self):
        """Create temporary test directory structure."""
        self.test_dir = tempfile.mkdtemp(prefix="disksage_test_")

        # Create test files
        self._create_file("small.txt", 100)
        self._create_file("medium.dat", 10000)
        self._create_file("large.bin", 100000)
        self._create_file("code.py", 5000)
        self._create_file("config.json", 200)

        # Create subdirectory with files
        sub_dir = os.path.join(self.test_dir, "subdir")
        os.makedirs(sub_dir)
        self._create_file("subdir/nested.txt", 3000)
        self._create_file("subdir/data.csv", 8000)

        # Create deeper directory
        deep_dir = os.path.join(self.test_dir, "subdir", "deep")
        os.makedirs(deep_dir)
        self._create_file("subdir/deep/hidden_gem.log", 50000)

    def tearDown(self):
        """Clean up temporary directory."""
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def _create_file(self, rel_path: str, size: int):
        """Create a test file with specified size."""
        full_path = os.path.join(self.test_dir, rel_path)
        with open(full_path, 'wb') as f:
            f.write(b'x' * size)

    def test_basic_scan(self):
        """Test basic directory scan."""
        sage = DiskSage()
        result = sage.scan(self.test_dir)

        self.assertIn("summary", result)
        self.assertIn("top_files", result)
        self.assertIn("top_dirs", result)
        self.assertIn("type_breakdown", result)
        self.assertIn("age_analysis", result)
        self.assertIn("errors", result)

    def test_total_size(self):
        """Test total size calculation."""
        sage = DiskSage()
        result = sage.scan(self.test_dir)
        expected = 100 + 10000 + 100000 + 5000 + 200 + 3000 + 8000 + 50000
        self.assertEqual(result["summary"]["total_size"], expected)

    def test_file_count(self):
        """Test file count."""
        sage = DiskSage()
        result = sage.scan(self.test_dir)
        self.assertEqual(result["summary"]["total_files"], 8)

    def test_top_files_sorted(self):
        """Test top files are sorted by size descending."""
        sage = DiskSage()
        result = sage.scan(self.test_dir)
        files = result["top_files"]
        for i in range(len(files) - 1):
            self.assertGreaterEqual(files[i]["size"], files[i + 1]["size"])

    def test_largest_file(self):
        """Test largest file is identified correctly."""
        sage = DiskSage()
        result = sage.scan(self.test_dir)
        largest = result["top_files"][0]
        self.assertEqual(largest["size"], 100000)
        self.assertTrue(largest["path"].endswith("large.bin"))

    def test_type_breakdown(self):
        """Test file type breakdown."""
        sage = DiskSage()
        result = sage.scan(self.test_dir)
        types = {t["extension"]: t for t in result["type_breakdown"]}
        self.assertIn(".txt", types)
        self.assertIn(".bin", types)
        self.assertIn(".py", types)
        self.assertEqual(types[".txt"]["file_count"], 2)  # small.txt + nested.txt

    def test_min_size_filter(self):
        """Test minimum size filter."""
        sage = DiskSage(min_size=5000)
        result = sage.scan(self.test_dir)
        for f in result["top_files"]:
            self.assertGreaterEqual(f["size"], 5000)

    def test_depth_limit(self):
        """Test depth limiting."""
        sage = DiskSage(max_depth=1)
        result = sage.scan(self.test_dir)
        # Should not find files in subdir/deep/
        deep_files = [
            f for f in result["top_files"]
            if "deep" in f["path"]
        ]
        self.assertEqual(len(deep_files), 0)

    def test_nonexistent_path_raises(self):
        """Test scanning nonexistent path raises FileNotFoundError."""
        sage = DiskSage()
        with self.assertRaises(FileNotFoundError):
            sage.scan("/nonexistent/path/xyzzy")

    def test_file_as_path_raises(self):
        """Test scanning a file raises NotADirectoryError."""
        sage = DiskSage()
        file_path = os.path.join(self.test_dir, "small.txt")
        with self.assertRaises(NotADirectoryError):
            sage.scan(file_path)

    def test_empty_directory(self):
        """Test scanning an empty directory."""
        empty_dir = tempfile.mkdtemp(prefix="disksage_empty_")
        try:
            sage = DiskSage()
            result = sage.scan(empty_dir)
            self.assertEqual(result["summary"]["total_files"], 0)
            self.assertEqual(result["summary"]["total_size"], 0)
        finally:
            shutil.rmtree(empty_dir, ignore_errors=True)

    def test_age_analysis_present(self):
        """Test age analysis is populated."""
        sage = DiskSage()
        result = sage.scan(self.test_dir)
        age = result["age_analysis"]
        self.assertEqual(len(age), 6)
        # All files are new, so < 1 day should have all
        total_in_buckets = sum(a["file_count"] for a in age)
        self.assertEqual(total_in_buckets, 8)

    def test_scan_resets_state(self):
        """Test multiple scans produce independent results."""
        sage = DiskSage()
        result1 = sage.scan(self.test_dir)
        result2 = sage.scan(self.test_dir)
        self.assertEqual(
            result1["summary"]["total_files"],
            result2["summary"]["total_files"]
        )

    def test_json_output(self):
        """Test results are JSON serializable."""
        sage = DiskSage()
        result = sage.scan(self.test_dir)
        json_str = json.dumps(result)
        parsed = json.loads(json_str)
        self.assertEqual(
            parsed["summary"]["total_files"],
            result["summary"]["total_files"]
        )


class TestDiskSageOldFiles(unittest.TestCase):
    """Test old file detection."""

    def setUp(self):
        """Create test directory with old and new files."""
        self.test_dir = tempfile.mkdtemp(prefix="disksage_old_")

        # Create a new file
        new_file = os.path.join(self.test_dir, "new.txt")
        with open(new_file, 'wb') as f:
            f.write(b'x' * 1000)

        # Create an old file (backdated)
        old_file = os.path.join(self.test_dir, "old.txt")
        with open(old_file, 'wb') as f:
            f.write(b'x' * 5000)
        # Set modification time to 200 days ago
        old_time = time.time() - (200 * 86400)
        os.utime(old_file, (old_time, old_time))

    def tearDown(self):
        """Clean up."""
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_find_old_files(self):
        """Test finding old files."""
        sage = DiskSage()
        result = sage.find_old_files(self.test_dir, age_days=90)
        self.assertEqual(result["old_file_count"], 1)
        self.assertEqual(result["files"][0]["size"], 5000)

    def test_find_old_files_no_match(self):
        """Test no old files found when threshold is high."""
        sage = DiskSage()
        result = sage.find_old_files(self.test_dir, age_days=365)
        self.assertEqual(result["old_file_count"], 0)

    def test_invalid_age_raises(self):
        """Test invalid age_days raises ValueError."""
        sage = DiskSage()
        with self.assertRaises(ValueError):
            sage.find_old_files(self.test_dir, age_days=0)
        with self.assertRaises(ValueError):
            sage.find_old_files(self.test_dir, age_days=-10)


class TestDiskSageDuplicates(unittest.TestCase):
    """Test duplicate detection."""

    def setUp(self):
        """Create test directory with duplicates."""
        self.test_dir = tempfile.mkdtemp(prefix="disksage_dupes_")

        # Create duplicate files (same content)
        for name in ["file1.dat", "file2.dat", "file3.dat"]:
            path = os.path.join(self.test_dir, name)
            with open(path, 'wb') as f:
                f.write(b'duplicate content here' * 100)

        # Create a unique file
        unique = os.path.join(self.test_dir, "unique.txt")
        with open(unique, 'wb') as f:
            f.write(b'i am unique')

    def tearDown(self):
        """Clean up."""
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_find_duplicates_by_size(self):
        """Test finding duplicates by size."""
        sage = DiskSage()
        result = sage.find_duplicates(self.test_dir)
        self.assertGreaterEqual(result["duplicate_groups"], 1)
        # Should find the 3 identical files
        found = False
        for group in result["groups"]:
            if group["count"] == 3:
                found = True
                break
        self.assertTrue(found, "Should find group of 3 duplicates")

    def test_find_duplicates_verified(self):
        """Test hash-verified duplicate detection."""
        sage = DiskSage()
        result = sage.find_duplicates(self.test_dir, verify_hash=True)
        self.assertTrue(result["verified_by_hash"])
        # Hash verification should still find the group
        found = False
        for group in result["groups"]:
            if group["count"] == 3 and group["verified"]:
                found = True
                break
        self.assertTrue(found, "Should find hash-verified group of 3")

    def test_wasted_space_calculation(self):
        """Test wasted space is calculated correctly."""
        sage = DiskSage()
        result = sage.find_duplicates(self.test_dir)
        for group in result["groups"]:
            expected_wasted = group["size"] * (group["count"] - 1)
            self.assertEqual(group["wasted_space"], expected_wasted)


class TestOutputFormatters(unittest.TestCase):
    """Test output formatting functions."""

    def setUp(self):
        """Create test scan data."""
        self.test_dir = tempfile.mkdtemp(prefix="disksage_fmt_")
        self._create_file("test.py", 5000)
        self._create_file("data.json", 2000)

        sage = DiskSage()
        self.scan_data = sage.scan(self.test_dir)

    def tearDown(self):
        """Clean up."""
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def _create_file(self, name: str, size: int):
        """Create a test file."""
        path = os.path.join(self.test_dir, name)
        with open(path, 'wb') as f:
            f.write(b'x' * size)

    def test_text_format(self):
        """Test text output format."""
        output = format_text_report(self.scan_data)
        self.assertIn("DISKSAGE", output)
        self.assertIn("SUMMARY", output)
        self.assertIn("TOP", output)
        self.assertIn("FILE TYPE BREAKDOWN", output)
        self.assertIn("FILE AGE ANALYSIS", output)

    def test_markdown_format(self):
        """Test markdown output format."""
        output = format_markdown_report(self.scan_data)
        self.assertIn("# DiskSage Report", output)
        self.assertIn("## Summary", output)
        self.assertIn("| Metric | Value |", output)
        self.assertIn("## Top", output)

    def test_text_has_no_unicode_emojis(self):
        """Test text output has no Unicode emojis."""
        output = format_text_report(self.scan_data)
        # Check for common emoji ranges
        for char in output:
            code = ord(char)
            self.assertFalse(
                0x1F300 <= code <= 0x1F9FF,
                f"Found emoji character: {char} (U+{code:04X})"
            )


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""

    def test_very_long_filename(self):
        """Test handling of long filenames."""
        test_dir = tempfile.mkdtemp(prefix="disksage_long_")
        try:
            # Create file with long name (within OS limits)
            long_name = "a" * 200 + ".txt"
            path = os.path.join(test_dir, long_name)
            try:
                with open(path, 'wb') as f:
                    f.write(b'test')
            except OSError:
                # Skip if OS doesn't support this length
                return

            sage = DiskSage()
            result = sage.scan(test_dir)
            self.assertEqual(result["summary"]["total_files"], 1)
        finally:
            shutil.rmtree(test_dir, ignore_errors=True)

    def test_file_without_extension(self):
        """Test files without extensions."""
        test_dir = tempfile.mkdtemp(prefix="disksage_noext_")
        try:
            path = os.path.join(test_dir, "Makefile")
            with open(path, 'wb') as f:
                f.write(b'all: build\n')

            sage = DiskSage()
            result = sage.scan(test_dir)
            types = {t["extension"] for t in result["type_breakdown"]}
            self.assertIn("(no ext)", types)
        finally:
            shutil.rmtree(test_dir, ignore_errors=True)

    def test_zero_byte_files(self):
        """Test handling of zero-byte files."""
        test_dir = tempfile.mkdtemp(prefix="disksage_zero_")
        try:
            path = os.path.join(test_dir, "empty.txt")
            with open(path, 'wb') as f:
                pass  # Zero bytes

            sage = DiskSage()
            result = sage.scan(test_dir)
            self.assertEqual(result["summary"]["total_files"], 1)
            self.assertEqual(result["summary"]["total_size"], 0)
        finally:
            shutil.rmtree(test_dir, ignore_errors=True)

    def test_special_characters_in_filename(self):
        """Test files with special characters in names."""
        test_dir = tempfile.mkdtemp(prefix="disksage_special_")
        try:
            # Create file with spaces and special chars
            name = "my file (copy) [2].txt"
            path = os.path.join(test_dir, name)
            with open(path, 'wb') as f:
                f.write(b'content')

            sage = DiskSage()
            result = sage.scan(test_dir)
            self.assertEqual(result["summary"]["total_files"], 1)
        finally:
            shutil.rmtree(test_dir, ignore_errors=True)

    def test_deeply_nested_directory(self):
        """Test deeply nested directory structures."""
        test_dir = tempfile.mkdtemp(prefix="disksage_deep_")
        try:
            # Create 10-level deep structure
            current = test_dir
            for i in range(10):
                current = os.path.join(current, f"level{i}")
                os.makedirs(current, exist_ok=True)

            # Add a file at the deepest level
            deep_file = os.path.join(current, "deep.txt")
            with open(deep_file, 'wb') as f:
                f.write(b'deep content')

            sage = DiskSage()
            result = sage.scan(test_dir)
            self.assertEqual(result["summary"]["total_files"], 1)
        finally:
            shutil.rmtree(test_dir, ignore_errors=True)


class TestCLIHelp(unittest.TestCase):
    """Test CLI help and argument parsing."""

    def test_version_output(self):
        """Test --version flag produces output."""
        from disksage import VERSION
        self.assertEqual(VERSION, "1.0.0")

    def test_main_returns_zero_on_no_command(self):
        """Test main returns 0 when no command given."""
        original_argv = sys.argv
        try:
            sys.argv = ['disksage']
            from disksage import main
            result = main()
            self.assertEqual(result, 0)
        finally:
            sys.argv = original_argv


def run_tests():
    """Run all tests with formatted output."""
    print("=" * 70)
    print(f"TESTING: DiskSage v1.0")
    print("=" * 70)

    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add all test classes
    test_classes = [
        TestFormatSize,
        TestParseSize,
        TestFormatAge,
        TestFileInfo,
        TestDirInfo,
        TestDiskSageInit,
        TestDiskSageScan,
        TestDiskSageOldFiles,
        TestDiskSageDuplicates,
        TestOutputFormatters,
        TestEdgeCases,
        TestCLIHelp,
    ]

    for test_class in test_classes:
        suite.addTests(loader.loadTestsFromTestCase(test_class))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Summary
    passed = result.testsRun - len(result.failures) - len(result.errors)
    print("\n" + "=" * 70)
    print(f"RESULTS: {result.testsRun} tests run")
    print(f"  [OK] Passed: {passed}")
    if result.failures:
        print(f"  [X]  Failed: {len(result.failures)}")
    if result.errors:
        print(f"  [X]  Errors: {len(result.errors)}")
    print("=" * 70)

    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(run_tests())
