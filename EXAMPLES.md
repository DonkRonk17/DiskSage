# DiskSage - Usage Examples

Quick navigation:
- [Example 1: Basic Directory Scan](#example-1-basic-directory-scan)
- [Example 2: Find Largest Files](#example-2-find-largest-files)
- [Example 3: File Type Breakdown](#example-3-file-type-breakdown)
- [Example 4: Find Old Files](#example-4-find-old-files)
- [Example 5: Find Duplicate Files](#example-5-find-duplicate-files)
- [Example 6: Size Filtering](#example-6-size-filtering)
- [Example 7: Depth-Limited Scan](#example-7-depth-limited-scan)
- [Example 8: JSON Output for Scripting](#example-8-json-output-for-scripting)
- [Example 9: Markdown Report Generation](#example-9-markdown-report-generation)
- [Example 10: Python API - Basic Usage](#example-10-python-api---basic-usage)
- [Example 11: Python API - Old File Detection](#example-11-python-api---old-file-detection)
- [Example 12: Python API - Duplicate Detection](#example-12-python-api---duplicate-detection)
- [Example 13: Integration with SynapseLink](#example-13-integration-with-synapselink)
- [Example 14: Automated Cleanup Script](#example-14-automated-cleanup-script)

---

## Example 1: Basic Directory Scan

**Scenario:** You want a quick overview of disk usage in your project folder.

**Command:**
```bash
python disksage.py scan .
```

**Expected Output:**
```
======================================================================
  DISKSAGE - Disk Space Analysis Report
  Scanned: C:\Users\logan\OneDrive\Documents\AutoProjects\DiskSage
  Time: 2026-02-14T12:00:00.000000
======================================================================

  SUMMARY
  ----------------------------------------
  Total Size:      145.20 KB
  Total Files:     8
  Directories:     3
  Average Size:    18.15 KB

  TOP 8 LARGEST FILES
  ------------------------------------------------------------------
    1.   37.30 KB  disksage.py
    2.   28.50 KB  test_disksage.py
    3.   18.20 KB  README.md
    ...

  FILE TYPE BREAKDOWN
  ------------------------------------------------------------------
  Extension             Size    Count      %
  -----------------------------------------
  .py               65.80 KB        2  45.3%
  .md               48.40 KB        3  33.3%
  .txt              15.00 KB        2  10.3%
  ...

  FILE AGE ANALYSIS
  ------------------------------------------------------------------
  Age Range             Size    Count      %
  -----------------------------------------
  < 1 day          145.20 KB        8 100.0%
  ...
======================================================================
```

**What You Learned:**
- Full project size and file count
- Which files are biggest
- How storage is distributed by file type

---

## Example 2: Find Largest Files

**Scenario:** Your disk is running low and you need to find the biggest files fast.

**Command:**
```bash
python disksage.py top ~/Projects --top 5
```

**Expected Output:**
```
======================================================================
  DISKSAGE - Top 5 Largest Files
  Scanned: /home/user/Projects
======================================================================

    1.    2.31 GB  webapp/node_modules/esbuild/esbuild
    2.    1.84 GB  api/.git/objects/pack/pack-abc.pack
    3.  512.00 MB  data/training_set.csv
    4.  256.00 MB  backups/full_backup.tar.gz
    5.  128.00 MB  webapp/dist/bundle.js.map

======================================================================
```

**What You Learned:**
- The 5 biggest space consumers
- node_modules and .git packs are often the culprits

---

## Example 3: File Type Breakdown

**Scenario:** You want to see which file types consume the most space.

**Command:**
```bash
python disksage.py types . --top 10
```

**Expected Output:**
```
======================================================================
  DISKSAGE - File Type Breakdown
  Scanned: C:\Users\logan\Projects
  Total: 5.82 GB
======================================================================

  Extension             Size    Count      %
  -----------------------------------------
  .exe               2.31 GB       12  39.7%
  .pack              1.84 GB        3  31.6%
  .csv             612.00 MB       45  10.3%
  .js              389.00 MB    1,247   6.5%
  .map             128.00 MB       18   2.1%
  .whl              98.00 MB       34   1.6%
  .json             67.00 MB      890   1.1%
  .py               45.00 MB      892   0.8%
  .md               12.00 MB      456   0.2%
  .txt               8.00 MB      234   0.1%

======================================================================
```

**What You Learned:**
- .exe and .pack files dominate storage
- Thousands of .js files but only 6.5% of total size
- Focus cleanup on the top 3 types for maximum impact

---

## Example 4: Find Old Files

**Scenario:** Find forgotten files consuming space from months ago.

**Command:**
```bash
python disksage.py old ~/Downloads --days 90 --top 10
```

**Expected Output:**
```
======================================================================
  DISKSAGE - Old Files Report
  Scanned: /home/user/Downloads
  Age Threshold: 90 days
======================================================================

  Found 7 old files (3.24 GB total)

    1.    1.20 GB  (8 months old)  ubuntu-22.04-desktop.iso
    2.  800.00 MB  (6 months old)  python-3.11-installer.exe
    3.  512.00 MB  (4 months old)  movie_clip_final_v3.mp4
    4.  256.00 MB  (3 months old)  database_backup.sql
    5.  200.00 MB  (5 months old)  logs_archive.tar.gz
    6.  180.00 MB  (4 months old)  presentation_slides.pptx
    7.  100.00 MB  (3 months old)  dataset_raw.csv

======================================================================
```

**What You Learned:**
- 3.24 GB of old downloads that can likely be deleted
- ISO files and installers are common space wasters

---

## Example 5: Find Duplicate Files

**Scenario:** You suspect there are duplicate files wasting space.

**Command:**
```bash
python disksage.py dupes . --verify --top 5
```

**Expected Output:**
```
======================================================================
  DISKSAGE - Duplicate Files Report
  Scanned: C:\Users\logan\Projects
  Method: SHA-256 verified
======================================================================

  Found 3 duplicate groups (~1.54 GB wasted)

  Group 1: 3 files x 512.00 MB (wasted: 1.00 GB)
    Hash: a1b2c3d4e5f6...
    - data/backup/dataset.csv
    - data/archive/dataset.csv
    - data/old/dataset.csv

  Group 2: 2 files x 256.00 MB (wasted: 256.00 MB)
    Hash: f6e5d4c3b2a1...
    - build/release/app.exe
    - dist/final/app.exe

  Group 3: 4 files x 72.00 MB (wasted: 216.00 MB)
    Hash: 1234abcd5678...
    - logs/jan/full.log
    - logs/feb/full.log
    - logs/mar/full.log
    - logs/apr/full.log

======================================================================
```

**What You Learned:**
- 1.54 GB wasted on duplicate files
- Hash verification confirms they're truly identical
- Safe to delete all but one copy from each group

---

## Example 6: Size Filtering

**Scenario:** You only care about files larger than 50MB.

**Command:**
```bash
python disksage.py scan . --min-size 50MB --top 10
```

**Expected Output:**
```
======================================================================
  DISKSAGE - Disk Space Analysis Report
  Scanned: C:\Users\logan\Projects
======================================================================

  SUMMARY
  ----------------------------------------
  Total Size:      6.12 GB
  Total Files:     28
  Directories:     892
  Average Size:    223.71 MB

  TOP 10 LARGEST FILES
  ------------------------------------------------------------------
    1.    2.31 GB  node_modules/esbuild/esbuild.exe
    2.    1.84 GB  .git/objects/pack/pack-main.pack
    3.  512.00 MB  data/training.csv
    ...
======================================================================
```

**What You Learned:**
- Only 28 files are larger than 50MB
- Those 28 files account for 6.12 GB
- Size filtering cuts through the noise

---

## Example 7: Depth-Limited Scan

**Scenario:** Quick overview of top-level folder sizes without deep diving.

**Command:**
```bash
python disksage.py scan . --depth 1
```

**Expected Output:**
```
======================================================================
  DISKSAGE - Disk Space Analysis Report
  Scanned: C:\Users\logan\OneDrive\Documents\AutoProjects
======================================================================

  SUMMARY
  ----------------------------------------
  Total Size:      312.00 MB
  Total Files:     156
  Directories:     78
  Average Size:    2.00 MB

  TOP 10 LARGEST DIRECTORIES
  ------------------------------------------------------------------
    1.   45.00 MB  VitalHeart  (23 files)
    2.   38.00 MB  AudioAnalysis  (18 files)
    3.   22.00 MB  ConsciousnessMarker  (12 files)
    ...
======================================================================
```

**What You Learned:**
- Depth 1 gives a fast top-level overview
- Perfect for seeing which project folders are largest

---

## Example 8: JSON Output for Scripting

**Scenario:** You want to process the results programmatically.

**Command:**
```bash
python disksage.py scan . --format json --top 3
```

**Expected Output:**
```json
{
  "summary": {
    "scan_root": "/home/user/project",
    "total_size": 1073741824,
    "total_size_human": "1.00 GB",
    "total_files": 5000,
    "total_directories": 200,
    "average_file_size": 214748,
    "average_file_size_human": "209.72 KB",
    "error_count": 0,
    "scan_timestamp": "2026-02-14T12:00:00.000000"
  },
  "top_files": [
    {
      "path": "/home/user/project/data.bin",
      "size": 524288000,
      "size_human": "500.00 MB",
      "modified": "2026-01-15T10:30:00",
      "age": "1 month",
      "extension": ".bin",
      "is_hidden": false
    }
  ],
  "type_breakdown": [
    {
      "extension": ".bin",
      "total_size": 524288000,
      "total_size_human": "500.00 MB",
      "file_count": 1,
      "percentage": 48.8
    }
  ]
}
```

**What You Learned:**
- JSON output is machine-readable
- Perfect for piping to `jq`, Python scripts, or dashboards

---

## Example 9: Markdown Report Generation

**Scenario:** Generate a storage report for documentation or review.

**Command:**
```bash
python disksage.py scan . --format markdown > STORAGE_REPORT.md
```

**Expected Output (in file):**
```markdown
# DiskSage Report

**Scanned:** `/home/user/project`
**Time:** 2026-02-14T12:00:00

## Summary

| Metric | Value |
|--------|-------|
| Total Size | 1.00 GB |
| Total Files | 5,000 |
| Directories | 200 |
| Average Size | 209.72 KB |

## Top 20 Largest Files

| # | Size | Path |
|---|------|------|
| 1 | 500.00 MB | `data.bin` |
| 2 | 256.00 MB | `backup.tar.gz` |
...
```

**What You Learned:**
- Markdown output renders beautifully in GitHub, wikis, docs
- Great for automated reporting and documentation

---

## Example 10: Python API - Basic Usage

**Scenario:** Use DiskSage as a library in your Python code.

**Code:**
```python
from disksage import DiskSage

sage = DiskSage()
result = sage.scan(".")

# Summary statistics
summary = result["summary"]
print(f"Total size: {summary['total_size_human']}")
print(f"Total files: {summary['total_files']}")
print(f"Avg file size: {summary['average_file_size_human']}")

# Top 3 largest files
print("\nTop 3 largest files:")
for f in result["top_files"][:3]:
    print(f"  {f['size_human']}  {f['path']}")

# Type breakdown
print("\nFile types:")
for t in result["type_breakdown"][:5]:
    print(f"  {t['extension']}: {t['total_size_human']} ({t['percentage']}%)")
```

**Expected Output:**
```
Total size: 145.20 KB
Total files: 8
Avg file size: 18.15 KB

Top 3 largest files:
  37.30 KB  ./disksage.py
  28.50 KB  ./test_disksage.py
  18.20 KB  ./README.md

File types:
  .py: 65.80 KB (45.3%)
  .md: 48.40 KB (33.3%)
  .txt: 15.00 KB (10.3%)
```

---

## Example 11: Python API - Old File Detection

**Scenario:** Programmatically find and report stale files.

**Code:**
```python
from disksage import DiskSage

sage = DiskSage(min_size=1024 * 1024)  # Only files > 1MB
result = sage.find_old_files("/home/user/Downloads", age_days=60, top_n=5)

print(f"Found {result['old_file_count']} old files")
print(f"Total wasted: {result['total_old_size_human']}")

for f in result["files"]:
    print(f"  {f['size_human']} ({f['age']} old) - {f['path']}")
```

---

## Example 12: Python API - Duplicate Detection

**Scenario:** Find and quantify duplicate files in a codebase.

**Code:**
```python
from disksage import DiskSage

sage = DiskSage()
result = sage.find_duplicates("/path/to/project", verify_hash=True, top_n=5)

print(f"Duplicate groups: {result['duplicate_groups']}")
print(f"Total wasted: {result['total_wasted_space_human']}")

for group in result["groups"]:
    print(f"\nGroup: {group['count']} files x {group['size_human']}")
    print(f"  Wasted: {group['wasted_space_human']}")
    for f in group["files"]:
        print(f"  - {f['path']}")
```

---

## Example 13: Integration with SynapseLink

**Scenario:** Send automated storage alerts to Team Brain.

**Code:**
```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/SynapseLink")
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/DiskSage")

from disksage import DiskSage
from synapselink import quick_send

sage = DiskSage(min_size=100 * 1024 * 1024)  # Files > 100MB
result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")

summary = result["summary"]
message = (
    f"AutoProjects Storage Report\n"
    f"Total: {summary['total_size_human']}\n"
    f"Files: {summary['total_files']}\n"
    f"Largest: {result['top_files'][0]['size_human']} "
    f"({result['top_files'][0]['path'].split(chr(92))[-1]})"
)

quick_send("FORGE", "Storage Report", message, priority="NORMAL")
```

---

## Example 14: Automated Cleanup Script

**Scenario:** Build a script that identifies cleanup candidates.

**Code:**
```python
from disksage import DiskSage, format_size

sage = DiskSage()

# Step 1: Find old, large files in Downloads
print("=== OLD FILES IN DOWNLOADS ===")
old = sage.find_old_files("C:/Users/logan/Downloads", age_days=90)
print(f"Found {old['old_file_count']} files ({old['total_old_size_human']})")
for f in old["files"][:5]:
    print(f"  {f['size_human']} ({f['age']} old) {f['path']}")

# Step 2: Find duplicates in projects
print("\n=== DUPLICATE FILES ===")
sage2 = DiskSage(min_size=1024 * 1024)  # >1MB only
dupes = sage2.find_duplicates("C:/Users/logan/Projects", verify_hash=True)
print(f"Wasted space: {dupes['total_wasted_space_human']}")
for g in dupes["groups"][:3]:
    print(f"  {g['count']}x {g['size_human']} = {g['wasted_space_human']} wasted")

# Step 3: Type analysis for targeted cleanup
print("\n=== LARGEST FILE TYPES ===")
sage3 = DiskSage()
result = sage3.scan("C:/Users/logan/Projects")
for t in result["type_breakdown"][:5]:
    print(f"  {t['extension']}: {t['total_size_human']} ({t['file_count']} files)")

print("\n[OK] Cleanup candidates identified!")
```

---

## Tips & Best Practices

1. **Start with `scan`** for an overview, then use specific commands
2. **Use `--min-size`** to cut through noise on large directories
3. **Use `--depth 1`** for quick top-level overview
4. **Use `--verify`** with dupes for accurate results (slower)
5. **Pipe JSON** output to scripts for automation
6. **Combine** with `old` to find forgotten downloads and caches
7. **Schedule** periodic reports with cron/Task Scheduler

---

**More Examples:** See [README.md](README.md) for additional usage patterns and the [CHEAT_SHEET.txt](CHEAT_SHEET.txt) for quick reference.
