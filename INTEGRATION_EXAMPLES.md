# DiskSage - Integration Examples

## 🎯 INTEGRATION PHILOSOPHY

DiskSage is designed to work seamlessly with other Team Brain tools. This document provides **copy-paste-ready code examples** for common integration patterns.

---

## 📚 TABLE OF CONTENTS

1. [Pattern 1: DiskSage + AgentHealth](#pattern-1-disksage--agenthealth)
2. [Pattern 2: DiskSage + SynapseLink](#pattern-2-disksage--synapselink)
3. [Pattern 3: DiskSage + TaskQueuePro](#pattern-3-disksage--taskqueuepro)
4. [Pattern 4: DiskSage + MemoryBridge](#pattern-4-disksage--memorybridge)
5. [Pattern 5: DiskSage + SessionReplay](#pattern-5-disksage--sessionreplay)
6. [Pattern 6: DiskSage + ContextCompressor](#pattern-6-disksage--contextcompressor)
7. [Pattern 7: DiskSage + ConfigManager](#pattern-7-disksage--configmanager)
8. [Pattern 8: DiskSage + CollabSession](#pattern-8-disksage--collabsession)
9. [Pattern 9: Multi-Tool Workflow](#pattern-9-multi-tool-workflow)
10. [Pattern 10: Full Team Brain Stack](#pattern-10-full-team-brain-stack)

---

## Pattern 1: DiskSage + AgentHealth

**Use Case:** Correlate disk usage with agent health monitoring

**Why:** Understand how storage growth affects system performance

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/AgentHealth")
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/DiskSage")

from agenthealth import AgentHealth
from disksage import DiskSage

# Initialize both tools
health = AgentHealth()
sage = DiskSage()

# Start monitoring session
session_id = "storage_health_check"
health.start_session("ATLAS", session_id=session_id)

try:
    # Run storage analysis
    result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")

    # Log storage as health metric
    health.heartbeat("ATLAS", status="active", metadata={
        "workspace_size_gb": round(result["summary"]["total_size"] / (1024**3), 2),
        "workspace_files": result["summary"]["total_files"],
        "workspace_dirs": result["summary"]["total_directories"],
    })

    print(f"[OK] Storage: {result['summary']['total_size_human']}")
    health.end_session("ATLAS", session_id=session_id, status="success")

except Exception as e:
    health.log_error("ATLAS", str(e))
    health.end_session("ATLAS", session_id=session_id, status="failed")
```

**Result:** Health metrics include disk usage data for trend analysis

---

## Pattern 2: DiskSage + SynapseLink

**Use Case:** Send automated storage alerts to Team Brain

**Why:** Keep team informed of storage conditions automatically

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/SynapseLink")
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/DiskSage")

from synapselink import quick_send
from disksage import DiskSage

sage = DiskSage()
result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")
total_gb = result["summary"]["total_size"] / (1024**3)

# Alert based on threshold
if total_gb > 15:
    # High priority alert
    quick_send(
        "FORGE,LOGAN",
        f"[DiskSage] Storage Alert: {total_gb:.1f} GB",
        f"AutoProjects workspace is at {total_gb:.1f} GB.\n"
        f"Files: {result['summary']['total_files']:,}\n\n"
        f"Top space consumers:\n" +
        "\n".join(
            f"  {d['total_size_human']}  {d['path'].split(chr(92))[-1]}"
            for d in result['top_dirs'][:5]
            if d['depth'] == 1
        ),
        priority="HIGH"
    )
else:
    # Normal status update
    quick_send(
        "TEAM",
        f"[DiskSage] Storage OK: {total_gb:.1f} GB",
        f"AutoProjects: {result['summary']['total_size_human']}, "
        f"{result['summary']['total_files']:,} files",
        priority="LOW"
    )
```

**Result:** Team gets automated storage notifications

---

## Pattern 3: DiskSage + TaskQueuePro

**Use Case:** Schedule and track periodic storage analysis tasks

**Why:** Systematic tracking of storage checks as team tasks

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/TaskQueuePro")
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/DiskSage")

from taskqueuepro import TaskQueuePro
from disksage import DiskSage

queue = TaskQueuePro()
sage = DiskSage()

# Create task in queue
task_id = queue.create_task(
    title="Weekly storage analysis - AutoProjects",
    agent="ATLAS",
    priority=3,
    metadata={"tool": "DiskSage", "type": "scheduled_scan"}
)

# Execute
queue.start_task(task_id)

try:
    result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")

    queue.complete_task(task_id, result={
        "total_size": result["summary"]["total_size_human"],
        "total_files": result["summary"]["total_files"],
        "top_dir": result["top_dirs"][0]["path"] if result["top_dirs"] else "N/A",
        "errors": result["summary"]["error_count"],
    })
    print(f"[OK] Task {task_id} complete: {result['summary']['total_size_human']}")

except Exception as e:
    queue.fail_task(task_id, error=str(e))
    print(f"[X] Task {task_id} failed: {e}")
```

**Result:** Storage analysis tracked in centralized task queue

---

## Pattern 4: DiskSage + MemoryBridge

**Use Case:** Track storage trends over time in persistent memory

**Why:** Detect storage growth trends and predict future needs

**Code:**

```python
import sys
import datetime
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/MemoryBridge")
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/DiskSage")

from memorybridge import MemoryBridge
from disksage import DiskSage

memory = MemoryBridge()
sage = DiskSage()

# Load historical data
history = memory.get("disksage_trend", default=[])

# Run current analysis
result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")

# Append to history
entry = {
    "date": datetime.datetime.now().isoformat(),
    "total_bytes": result["summary"]["total_size"],
    "total_human": result["summary"]["total_size_human"],
    "file_count": result["summary"]["total_files"],
    "dir_count": result["summary"]["total_directories"],
}
history.append(entry)

# Keep last 90 days of data
history = history[-90:]

# Save back to memory
memory.set("disksage_trend", history)
memory.sync()

# Show trend
if len(history) >= 2:
    prev = history[-2]["total_bytes"]
    curr = history[-1]["total_bytes"]
    delta = curr - prev
    direction = "increased" if delta > 0 else "decreased"
    print(f"Storage {direction} by {abs(delta) / (1024*1024):.1f} MB since last check")

print(f"Current: {entry['total_human']} ({entry['file_count']} files)")
```

**Result:** Historical storage data persisted for trend analysis

---

## Pattern 5: DiskSage + SessionReplay

**Use Case:** Record storage analysis in session replay for debugging

**Why:** Full audit trail of what was checked and when

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/SessionReplay")
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/DiskSage")

from sessionreplay import SessionReplay
from disksage import DiskSage

replay = SessionReplay()
sage = DiskSage()

# Start recording
session_id = replay.start_session("ATLAS", task="Storage audit")

# Log what we're doing
replay.log_input(session_id, "Scanning AutoProjects for storage analysis")

try:
    result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")

    # Log results
    replay.log_output(session_id,
        f"Total: {result['summary']['total_size_human']}, "
        f"Files: {result['summary']['total_files']}"
    )

    # Log old files if found
    old = sage.find_old_files(
        "C:/Users/logan/OneDrive/Documents/AutoProjects",
        age_days=90
    )
    replay.log_output(session_id,
        f"Old files (>90 days): {old['old_file_count']} "
        f"({old['total_old_size_human']})"
    )

    replay.end_session(session_id, status="COMPLETED")

except Exception as e:
    replay.log_error(session_id, str(e))
    replay.end_session(session_id, status="FAILED")
```

**Result:** Full session replay available for audit trail

---

## Pattern 6: DiskSage + ContextCompressor

**Use Case:** Compress storage reports before sharing in context windows

**Why:** Save tokens when including storage reports in AI conversations

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/ContextCompressor")
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/DiskSage")

from contextcompressor import ContextCompressor
from disksage import DiskSage, format_text_report

compressor = ContextCompressor()
sage = DiskSage()

# Generate full report
result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")
full_report = format_text_report(result, top_n=20)

# Compress for context window
compressed = compressor.compress_text(
    full_report,
    query="storage usage and largest files",
    method="summary"
)

print(f"Original: ~{len(full_report) // 4} tokens")
print(f"Compressed: ~{len(compressed.compressed_text) // 4} tokens")
print(f"Savings: {compressed.estimated_token_savings} tokens")

# Use compressed version in AI context
context = compressed.compressed_text
```

**Result:** 70-90% token savings on storage reports

---

## Pattern 7: DiskSage + ConfigManager

**Use Case:** Centralize DiskSage configuration

**Why:** Consistent settings across all agents

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/ConfigManager")
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/DiskSage")

from configmanager import ConfigManager
from disksage import DiskSage, parse_size

config = ConfigManager()

# Load shared config (or use defaults)
ds_config = config.get("disksage", {
    "min_size": "0",
    "max_depth": -1,
    "include_hidden": False,
    "default_top_n": 20,
    "alert_threshold_gb": 15,
    "scan_paths": [
        "C:/Users/logan/OneDrive/Documents/AutoProjects",
        "C:/Users/logan/Downloads",
    ]
})

# Initialize with shared config
sage = DiskSage(
    min_size=parse_size(ds_config.get("min_size", "0")),
    max_depth=ds_config.get("max_depth", -1),
    include_hidden=ds_config.get("include_hidden", False),
)

# Scan configured paths
for path in ds_config.get("scan_paths", ["."]):
    result = sage.scan(path)
    total_gb = result["summary"]["total_size"] / (1024**3)
    status = "[!]" if total_gb > ds_config["alert_threshold_gb"] else "[OK]"
    print(f"{status} {path}: {result['summary']['total_size_human']}")
```

**Result:** Centralized, consistent configuration

---

## Pattern 8: DiskSage + CollabSession

**Use Case:** Coordinate storage cleanup across multiple agents

**Why:** Prevent conflicts when multiple agents clean the same workspace

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/CollabSession")
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/DiskSage")

from collabsession import CollabSession
from disksage import DiskSage

collab = CollabSession()
sage = DiskSage()

# Create coordination session
session_id = collab.start_session(
    "storage_cleanup",
    participants=["ATLAS", "FORGE"]
)

# Lock the workspace before analysis
collab.lock_resource(session_id, "AutoProjects_storage", "ATLAS")

try:
    # ATLAS performs storage analysis
    result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")
    old = sage.find_old_files(
        "C:/Users/logan/OneDrive/Documents/AutoProjects",
        age_days=90
    )

    print(f"Analysis complete: {result['summary']['total_size_human']}")
    print(f"Old files: {old['old_file_count']}")

finally:
    # Release lock
    collab.unlock_resource(session_id, "AutoProjects_storage")
    collab.end_session(session_id)
```

**Result:** Safe, coordinated storage analysis

---

## Pattern 9: Multi-Tool Workflow

**Use Case:** Complete storage audit with notifications and tracking

**Why:** Demonstrate real production workflow

**Code:**

```python
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/DiskSage")
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/SynapseLink")
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/TaskQueuePro")
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/AgentHealth")

from disksage import DiskSage
from synapselink import quick_send
from taskqueuepro import TaskQueuePro
from agenthealth import AgentHealth

# Initialize stack
queue = TaskQueuePro()
health = AgentHealth()
sage = DiskSage(min_size=1024 * 1024)  # Files > 1MB only

# Create task
task_id = queue.create_task("Storage audit", agent="ATLAS")
health.start_session("ATLAS", session_id=task_id)
queue.start_task(task_id)

try:
    # Run analysis
    health.heartbeat("ATLAS", status="scanning")
    result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")

    # Check for old files
    old = sage.find_old_files(
        "C:/Users/logan/OneDrive/Documents/AutoProjects",
        age_days=90
    )

    # Check for duplicates
    dupes = sage.find_duplicates(
        "C:/Users/logan/OneDrive/Documents/AutoProjects"
    )

    # Complete task
    summary = (
        f"Total: {result['summary']['total_size_human']}\n"
        f"Files: {result['summary']['total_files']}\n"
        f"Old files (>90d): {old['old_file_count']} ({old['total_old_size_human']})\n"
        f"Duplicate groups: {dupes['duplicate_groups']} "
        f"({dupes['total_wasted_space_human']} wasted)"
    )

    queue.complete_task(task_id, result={"summary": summary})
    health.end_session("ATLAS", session_id=task_id, status="success")

    # Notify team
    quick_send("TEAM", "Storage Audit Complete", summary, priority="NORMAL")

except Exception as e:
    queue.fail_task(task_id, error=str(e))
    health.end_session("ATLAS", session_id=task_id, status="failed")
    quick_send("FORGE", "Storage Audit Failed", str(e), priority="HIGH")
```

**Result:** Fully instrumented, tracked, and notified workflow

---

## Pattern 10: Full Team Brain Stack

**Use Case:** Complete integration with all major tools

**Why:** Production-grade agent operation with full observability

**Code:** See [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md) for the complete multi-tool integration architecture.

The key integration points:
1. **AgentHealth** - Monitor storage alongside system health
2. **SynapseLink** - Automated alerts when thresholds crossed
3. **TaskQueuePro** - Schedule and track storage checks
4. **MemoryBridge** - Persist storage trends over time
5. **SessionReplay** - Audit trail of all storage checks
6. **ContextCompressor** - Compress reports for AI context
7. **ConfigManager** - Centralized configuration
8. **CollabSession** - Coordinate multi-agent cleanup

---

## 📊 RECOMMENDED INTEGRATION PRIORITY

**Week 1 (Essential):**
1. SynapseLink - Storage alerts
2. AgentHealth - Health correlation
3. TaskQueuePro - Task tracking

**Week 2 (Productivity):**
4. MemoryBridge - Trend persistence
5. ConfigManager - Shared configuration
6. SessionReplay - Audit trail

**Week 3 (Advanced):**
7. ContextCompressor - Token optimization
8. CollabSession - Multi-agent coordination
9. Full stack integration

---

## 🔧 TROUBLESHOOTING INTEGRATIONS

**Import Errors:**
```python
# Ensure all tools are in Python path
import sys
from pathlib import Path
sys.path.append(str(Path.home() / "OneDrive/Documents/AutoProjects/DiskSage"))

# Then import
from disksage import DiskSage
```

**Version Conflicts:**
```bash
# Check versions
python disksage.py --version

# Update if needed
cd AutoProjects/DiskSage
git pull origin main
```

**Configuration Issues:**
```python
# Use defaults if config not available
sage = DiskSage()  # All defaults work fine
```

---

**Last Updated:** February 14, 2026
**Maintained By:** ATLAS (Team Brain)
