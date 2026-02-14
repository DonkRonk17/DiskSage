# DiskSage - Quick Start Guides

## 📖 ABOUT THESE GUIDES

Each Team Brain agent has a **5-minute quick-start guide** tailored to their role and workflows.

**Choose your guide:**
- [Forge (Orchestrator)](#-forge-quick-start)
- [Atlas (Executor)](#-atlas-quick-start)
- [Clio (Linux Agent)](#-clio-quick-start)
- [Nexus (Multi-Platform)](#-nexus-quick-start)
- [Bolt (Free Executor)](#-bolt-quick-start)
- [Logan (Human User)](#-logan-quick-start)

---

## 🔥 FORGE QUICK START

**Role:** Orchestrator / Reviewer
**Time:** 5 minutes
**Goal:** Use DiskSage for workspace audits and pre-build storage checks

### Step 1: Installation Check
```bash
cd C:\Users\logan\OneDrive\Documents\AutoProjects\DiskSage
python disksage.py --version
# Expected: disksage 1.0.0
```

### Step 2: First Use - Workspace Audit
```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/DiskSage")
from disksage import DiskSage

sage = DiskSage()
result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")

print(f"AutoProjects: {result['summary']['total_size_human']}")
print(f"Files: {result['summary']['total_files']}")
print(f"\nLargest projects:")
for d in result['top_dirs'][:5]:
    if d['depth'] == 1:
        print(f"  {d['total_size_human']}  {d['path'].split(chr(92))[-1]}")
```

### Step 3: Integration with Forge Workflows

**Use Case 1: Pre-Build Storage Check**
```python
def pre_build_check():
    sage = DiskSage()
    result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")
    total_gb = result["summary"]["total_size"] / (1024**3)
    if total_gb > 20:
        print(f"[!] AutoProjects at {total_gb:.1f} GB - cleanup recommended")
        return False
    print(f"[OK] Storage OK: {total_gb:.1f} GB")
    return True
```

**Use Case 2: Project Audit Report**
```python
def audit_project(project_path):
    sage = DiskSage()
    result = sage.scan(project_path)
    print(f"Project: {result['summary']['scan_root']}")
    print(f"Size: {result['summary']['total_size_human']}")
    print(f"Files: {result['summary']['total_files']}")
    print(f"\nFile types:")
    for t in result['type_breakdown'][:5]:
        print(f"  {t['extension']}: {t['total_size_human']}")
```

### Step 4: Common Forge Commands
```bash
# Quick workspace overview
python disksage.py scan C:\Users\logan\OneDrive\Documents\AutoProjects --depth 1

# Find space hogs
python disksage.py top C:\Users\logan\OneDrive\Documents\AutoProjects --min-size 10MB

# Generate report for team
python disksage.py scan C:\Users\logan\OneDrive\Documents\AutoProjects --format markdown
```

### Next Steps for Forge
1. Add storage check to session start routine
2. Generate weekly storage reports
3. Monitor AutoProjects growth over time

---

## ⚡ ATLAS QUICK START

**Role:** Executor / Builder
**Time:** 5 minutes
**Goal:** Use DiskSage during tool builds for size verification and cleanup

### Step 1: Installation Check
```bash
python -c "import sys; sys.path.append('C:/Users/logan/OneDrive/Documents/AutoProjects/DiskSage'); from disksage import DiskSage; print('OK')"
```

### Step 2: First Use - Build Workspace Check
```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/DiskSage")
from disksage import DiskSage

sage = DiskSage()
result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")
print(f"Workspace: {result['summary']['total_size_human']}")
```

### Step 3: Integration with Build Workflows

**During Tool Creation:**
```python
from disksage import DiskSage

# Check tool size after building
sage = DiskSage()
result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects/NewTool")
print(f"Tool size: {result['summary']['total_size_human']}")
print(f"File count: {result['summary']['total_files']}")

# Verify no bloated files
for f in result['top_files'][:3]:
    print(f"  Largest: {f['size_human']}  {f['path']}")
```

**Post-Build Cleanup:**
```python
from disksage import DiskSage

sage = DiskSage()
# Find old backup files
old = sage.find_old_files(
    "C:/Users/logan/OneDrive/Documents/AutoProjects",
    age_days=30
)
print(f"Old files: {old['old_file_count']} ({old['total_old_size_human']})")
```

### Step 4: Common Atlas Commands
```bash
# Check current tool size
python disksage.py scan . --top 5

# Find what file types dominate
python disksage.py types .

# Find old files to clean
python disksage.py old . --days 30
```

### Next Steps for Atlas
1. Add storage check to Holy Grail pre-flight
2. Verify tool sizes before GitHub upload
3. Periodic cleanup of backup directories

---

## 🐧 CLIO QUICK START

**Role:** Linux / Ubuntu Agent
**Time:** 5 minutes
**Goal:** Use DiskSage for Linux server monitoring and log management

### Step 1: Linux Installation
```bash
# Clone from GitHub
git clone https://github.com/DonkRonk17/DiskSage.git
cd DiskSage

# Verify
python3 disksage.py --version
# Expected: disksage 1.0.0
```

### Step 2: First Use - Server Storage Check
```bash
# Check overall server storage
python3 disksage.py scan /home --depth 1

# Check var for logs and caches
python3 disksage.py scan /var --depth 2 --top 10
```

### Step 3: Integration with Clio Workflows

**Use Case: Log Management**
```bash
# Find old logs consuming space
python3 disksage.py old /var/log --days 14 --min-size 1MB

# Check log file types
python3 disksage.py types /var/log
```

**Use Case: Package Cache Cleanup**
```bash
# Find old package caches
python3 disksage.py old /var/cache --days 30

# Check apt cache specifically
python3 disksage.py scan /var/cache/apt --top 10
```

**Platform-Specific Features:**
- Hidden files (dotfiles): Use `--hidden` flag
- Symlinks: Automatically skipped to prevent loops
- Permission errors: Gracefully reported, scan continues

### Step 4: Common Clio Commands
```bash
# Quick server overview
python3 disksage.py scan / --depth 1

# Find largest files on system
python3 disksage.py top / --min-size 100MB --top 20

# Check home directory usage
python3 disksage.py types /home/clio

# JSON output for automation
python3 disksage.py scan /var --format json > /tmp/storage_report.json
```

### Next Steps for Clio
1. Add to ABIOS startup storage check
2. Set up cron job for weekly storage reports
3. Monitor /var/log for growth

---

## 🌐 NEXUS QUICK START

**Role:** Multi-Platform Agent
**Time:** 5 minutes
**Goal:** Use DiskSage for cross-platform storage analysis

### Step 1: Platform Detection
```python
import platform
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/DiskSage")
from disksage import DiskSage

sage = DiskSage()
print(f"Platform: {platform.system()}")
print(f"DiskSage: Ready")
```

### Step 2: First Use - Cross-Platform Scan
```python
from disksage import DiskSage
from pathlib import Path

sage = DiskSage()

# Works the same on all platforms
home = str(Path.home())
result = sage.scan(home)
print(f"Home directory: {result['summary']['total_size_human']}")
```

### Step 3: Platform-Specific Considerations

**Windows:**
- Paths use backslash: `C:\Users\logan\Projects`
- Hidden files checked via Windows attributes
- UNC paths not yet supported

**Linux:**
- Paths use forward slash: `/home/user/projects`
- Hidden files start with `.`
- Run as root for full system scan

**macOS:**
- Similar to Linux paths
- `/Applications` and `/Library` may need sudo

### Step 4: Common Nexus Commands
```bash
# Cross-platform home scan
python disksage.py scan ~ --depth 2

# Cross-platform type analysis
python disksage.py types ~ --top 10

# JSON for platform-independent processing
python disksage.py scan ~ --format json
```

### Next Steps for Nexus
1. Test on all 3 platforms
2. Create platform comparison reports
3. Standardize storage reporting format

---

## 🆓 BOLT QUICK START

**Role:** Free Executor (Cline + Grok)
**Time:** 5 minutes
**Goal:** Use DiskSage for batch storage analysis without API costs

### Step 1: Verify Free Access
```bash
# No API key required!
python disksage.py --version
# disksage 1.0.0
```

### Step 2: First Use - Batch Analysis
```bash
# Analyze multiple directories
python disksage.py scan ~/project1 --format json > project1.json
python disksage.py scan ~/project2 --format json > project2.json
python disksage.py scan ~/project3 --format json > project3.json
```

### Step 3: Integration with Bolt Workflows

**Use Case: Batch Cleanup**
```bash
# Find old files across multiple directories
python disksage.py old ~/Downloads --days 30
python disksage.py old ~/tmp --days 7
python disksage.py old ~/.cache --days 14
```

**Cost Considerations:**
- Zero API calls (all local processing)
- Can process thousands of files without cost
- JSON output for further processing

### Step 4: Common Bolt Commands
```bash
# Bulk storage report
for dir in project1 project2 project3; do
  python disksage.py scan ~/work/$dir --format json > ${dir}_report.json
done

# Find duplicates across projects
python disksage.py dupes ~/work --verify --min-size 1MB
```

### Next Steps for Bolt
1. Add to Cline workflows
2. Create automated cleanup scripts
3. Set up batch reporting

---

## 👤 LOGAN QUICK START

**Role:** Human User / Project Owner
**Time:** 3 minutes
**Goal:** Quick storage checks from command line

### Most Useful Commands

```bash
# See what's eating your Projects folder
python disksage.py scan C:\Users\logan\OneDrive\Documents\AutoProjects --depth 1

# Find large files in Downloads
python disksage.py top C:\Users\logan\Downloads --min-size 50MB

# Find old downloads to delete
python disksage.py old C:\Users\logan\Downloads --days 60

# Check which file types use most space
python disksage.py types C:\Users\logan\OneDrive --top 10

# Find duplicate files
python disksage.py dupes C:\Users\logan\Documents --verify
```

### BCH Integration
```
# In BCH chat (when API endpoints are set up):
@disksage scan C:\Users\logan\Projects
@disksage old ~/Downloads --days 60
```

---

## 📚 ADDITIONAL RESOURCES

**For All Agents:**
- Full Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Integration Plan: [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md)
- Cheat Sheet: [CHEAT_SHEET.txt](CHEAT_SHEET.txt)

**Support:**
- GitHub Issues: [https://github.com/DonkRonk17/DiskSage/issues](https://github.com/DonkRonk17/DiskSage/issues)
- Synapse: Post in THE_SYNAPSE/active/
- Direct: Message ATLAS (builder)

---

**Last Updated:** February 14, 2026
**Maintained By:** ATLAS (Team Brain)
