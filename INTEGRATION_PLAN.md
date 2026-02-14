# DiskSage - Integration Plan

**Goal:** 100% Utilization & Adoption across Team Brain
**Target Date:** 1 week from deployment
**Owner:** ATLAS (Team Brain)

---

## 🎯 INTEGRATION GOALS

| Goal | Target | Metric |
|------|--------|--------|
| AI Agent Adoption | 100% | 5/5 agents using |
| Weekly Usage | 3+ scans/week | Session log tracking |
| BCH Integration | API endpoints | Available via BCH chat |
| Storage Alerts | Automated | Synapse notifications when space low |

---

## 📦 BCH INTEGRATION

### Overview
DiskSage provides disk space intelligence that can be exposed through BCH API endpoints, enabling Logan and AI agents to check storage status from the BCH chat interface.

### BCH API Endpoints

**Endpoint 1:** `/api/tools/disksage/scan`
```python
@router.post("/disksage/scan")
async def disksage_scan(path: str = ".", top: int = 10, min_size: str = "0"):
    import sys
    sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/DiskSage")
    from disksage import DiskSage, parse_size

    sage = DiskSage(min_size=parse_size(min_size))
    result = sage.scan(path)
    result["top_files"] = result["top_files"][:top]
    result["top_dirs"] = result["top_dirs"][:top]
    return {"status": "success", "result": result}
```

**Endpoint 2:** `/api/tools/disksage/top`
```python
@router.get("/disksage/top")
async def disksage_top(path: str = ".", top: int = 10):
    from disksage import DiskSage
    sage = DiskSage()
    result = sage.scan(path)
    return {
        "status": "success",
        "top_files": result["top_files"][:top]
    }
```

**Endpoint 3:** `/api/tools/disksage/old`
```python
@router.get("/disksage/old")
async def disksage_old(path: str = ".", days: int = 90, top: int = 10):
    from disksage import DiskSage
    sage = DiskSage()
    result = sage.find_old_files(path, age_days=days, top_n=top)
    return {"status": "success", "result": result}
```

### @mention Handler
**Pattern:** `@disksage [command] [path] [options]`

**Examples:**
```
User: @disksage scan C:\Users\logan\Projects
BCH: Storage Report - Total: 14.72 GB, 23,847 files. Top: esbuild.exe (2.31 GB)

User: @disksage old ~/Downloads --days 60
BCH: Found 12 old files (4.5 GB total). Largest: ubuntu.iso (1.2 GB, 8 months)
```

---

## 🤖 AI AGENT INTEGRATION

### Integration Matrix

| Agent | Use Case | Integration Method | Priority |
|-------|----------|-------------------|----------|
| **Forge** | Pre-build storage check, project audits | Python API | HIGH |
| **Atlas** | Tool workspace monitoring, build cleanup | CLI + Python | HIGH |
| **Clio** | Linux server monitoring, log cleanup | CLI | MEDIUM |
| **Nexus** | Cross-platform storage comparison | Python API | MEDIUM |
| **Bolt** | Batch storage analysis, automated reports | CLI | LOW |

### Agent-Specific Workflows

#### Forge (Orchestrator / Reviewer)
**Primary Use Case:** Check project storage before builds, audit workspace health

**Integration Steps:**
1. Import DiskSage at session start
2. Scan AutoProjects before initiating new tool builds
3. Alert if storage is low (< 5GB free)
4. Generate storage reports for team review

**Example Workflow:**
```python
from disksage import DiskSage

sage = DiskSage()
result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")
total_gb = result["summary"]["total_size"] / (1024**3)

if total_gb > 10:
    print(f"[!] AutoProjects is {total_gb:.1f} GB - consider cleanup")
    # Show top space consumers
    for d in result["top_dirs"][:5]:
        print(f"  {d['total_size_human']}  {d['path']}")
```

#### Atlas (Executor / Builder)
**Primary Use Case:** Monitor workspace during builds, verify deployment sizes

**Integration Steps:**
1. Run storage check before starting tool builds
2. Verify tool size after build completion
3. Find and clean old backups after deployment

**Example Workflow:**
```python
from disksage import DiskSage

# Pre-build check
sage = DiskSage()
result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")
print(f"Workspace: {result['summary']['total_size_human']}")

# After build - check tool size
tool_result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects/NewTool")
print(f"Tool size: {tool_result['summary']['total_size_human']}")
print(f"Files: {tool_result['summary']['total_files']}")
```

#### Clio (Linux / Ubuntu Agent)
**Primary Use Case:** Server storage monitoring, log file management

**Platform Considerations:**
- Full Linux path support (/ paths, symlinks)
- Can monitor /var/log for log growth
- Can identify old package caches

**Example:**
```bash
# Check server storage
python disksage.py scan /var --depth 2

# Find old logs
python disksage.py old /var/log --days 30 --min-size 10MB

# Check home directory
python disksage.py types /home/clio
```

#### Nexus (Multi-Platform Agent)
**Primary Use Case:** Cross-platform storage analysis, standardized reporting

**Cross-Platform Notes:**
- Uses pathlib.Path for all paths (works on Windows, Linux, macOS)
- Hidden file detection adapts to platform
- JSON output ensures consistent data across platforms

#### Bolt (Free Executor)
**Primary Use Case:** Batch storage analysis without API costs

**Cost Considerations:**
- Zero API calls (runs locally)
- JSON output for batch processing
- Can run scheduled scans without human intervention

---

## 🔗 INTEGRATION WITH OTHER TEAM BRAIN TOOLS

### With AgentHealth
**Correlation Use Case:** Monitor disk space alongside agent health metrics

**Integration Pattern:**
```python
from agenthealth import AgentHealth
from disksage import DiskSage

health = AgentHealth()
sage = DiskSage()

# Start session with health tracking
session_id = "storage_check_001"
health.start_session("ATLAS", session_id=session_id)

# Run storage analysis
result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")

# Log as health metric
health.heartbeat("ATLAS", status="active", metadata={
    "storage_total_gb": result["summary"]["total_size"] / (1024**3),
    "storage_files": result["summary"]["total_files"],
})

health.end_session("ATLAS", session_id=session_id)
```

### With SynapseLink
**Notification Use Case:** Alert team when storage thresholds are crossed

**Integration Pattern:**
```python
from synapselink import quick_send
from disksage import DiskSage

sage = DiskSage()
result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")
total_gb = result["summary"]["total_size"] / (1024**3)

if total_gb > 15:
    quick_send(
        "FORGE,LOGAN",
        f"[DiskSage] Storage Alert: AutoProjects at {total_gb:.1f} GB",
        f"Total: {result['summary']['total_size_human']}\n"
        f"Files: {result['summary']['total_files']}\n"
        f"Top consumer: {result['top_dirs'][0]['total_size_human']} "
        f"({result['top_dirs'][0]['path']})",
        priority="HIGH"
    )
```

### With TaskQueuePro
**Task Management Use Case:** Schedule periodic storage checks

**Integration Pattern:**
```python
from taskqueuepro import TaskQueuePro
from disksage import DiskSage

queue = TaskQueuePro()
sage = DiskSage()

task_id = queue.create_task(
    title="Weekly storage analysis",
    agent="ATLAS",
    priority=3,
    metadata={"tool": "DiskSage", "type": "scheduled"}
)

queue.start_task(task_id)
result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")
queue.complete_task(task_id, result={
    "total_size": result["summary"]["total_size_human"],
    "total_files": result["summary"]["total_files"]
})
```

### With MemoryBridge
**Context Persistence Use Case:** Track storage trends over time

**Integration Pattern:**
```python
from memorybridge import MemoryBridge
from disksage import DiskSage
import datetime

memory = MemoryBridge()
sage = DiskSage()

# Load history
history = memory.get("disksage_history", default=[])

# Run current scan
result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")

# Append to history
history.append({
    "date": datetime.datetime.now().isoformat(),
    "total_size": result["summary"]["total_size"],
    "total_files": result["summary"]["total_files"],
})

# Save to memory
memory.set("disksage_history", history[-30:])  # Keep last 30 entries
memory.sync()
```

### With SessionReplay
**Debugging Use Case:** Record storage analysis as part of session replay

```python
from sessionreplay import SessionReplay
from disksage import DiskSage

replay = SessionReplay()
sage = DiskSage()

session_id = replay.start_session("ATLAS", task="Storage analysis")
replay.log_input(session_id, "Running DiskSage scan on AutoProjects")

result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")
replay.log_output(session_id, f"Total: {result['summary']['total_size_human']}")
replay.end_session(session_id, status="COMPLETED")
```

### With ContextCompressor
**Token Optimization Use Case:** Compress storage reports before sharing

```python
from contextcompressor import ContextCompressor
from disksage import DiskSage, format_text_report

compressor = ContextCompressor()
sage = DiskSage()

result = sage.scan("C:/Users/logan/OneDrive/Documents/AutoProjects")
full_report = format_text_report(result)

# Compress for sharing
compressed = compressor.compress_text(
    full_report,
    query="storage usage summary",
    method="summary"
)
print(f"Original: ~{len(full_report)//4} tokens")
print(f"Compressed: ~{len(compressed.compressed_text)//4} tokens")
```

### With ConfigManager
**Configuration Use Case:** Centralize DiskSage settings

```python
from configmanager import ConfigManager
from disksage import DiskSage

config = ConfigManager()
disksage_config = config.get("disksage", {
    "default_min_size": "0",
    "default_depth": -1,
    "default_top_n": 20,
    "alert_threshold_gb": 15,
    "include_hidden": False,
})

sage = DiskSage(
    min_size=int(disksage_config.get("default_min_size", 0)),
    max_depth=disksage_config.get("default_depth", -1),
    include_hidden=disksage_config.get("include_hidden", False),
)
```

---

## 🚀 ADOPTION ROADMAP

### Phase 1: Core Adoption (Week 1)
**Goal:** All agents aware and can use basic features

**Steps:**
1. [x] Tool deployed to GitHub
2. [ ] Quick-start guides sent via Synapse
3. [ ] Each agent tests basic workflow
4. [ ] Feedback collected

**Success Criteria:**
- All 5 agents have used tool at least once
- No blocking issues reported

### Phase 2: Integration (Week 2-3)
**Goal:** Integrated into daily workflows

**Steps:**
1. [ ] Add to agent startup routines (storage check)
2. [ ] Create BCH API endpoints
3. [ ] Set up automated weekly reports
4. [ ] Monitor usage patterns

**Success Criteria:**
- Used weekly by at least 3 agents
- BCH endpoints functional

### Phase 3: Optimization (Week 4+)
**Goal:** Optimized and fully adopted

**Steps:**
1. [ ] Collect efficiency metrics
2. [ ] Implement v1.1 improvements
3. [ ] Add caching for repeated scans
4. [ ] Full Team Brain ecosystem integration

**Success Criteria:**
- Measurable time savings confirmed
- Positive feedback from all agents

---

## 📊 SUCCESS METRICS

**Adoption Metrics:**
- Number of agents using tool: Track via Synapse mentions
- Weekly scan count: Track via session logs
- BCH API call volume: Track via BCH logs

**Efficiency Metrics:**
- Time saved per storage investigation: ~10 minutes
- Frequency of use: 2-3 times per week
- Monthly time saved: ~2 hours

**Quality Metrics:**
- Bug reports: Track via GitHub Issues
- Feature requests: Track via Synapse
- User satisfaction: Qualitative feedback

---

## 🛠️ TECHNICAL INTEGRATION DETAILS

### Import Paths
```python
# Standard import
import sys
sys.path.append("C:/Users/logan/OneDrive/Documents/AutoProjects/DiskSage")
from disksage import DiskSage

# Specific imports
from disksage import DiskSage, format_size, parse_size, format_age
```

### Error Handling Integration
**Standardized Error Codes:**
- 0: Success
- 1: General error (invalid input, file not found)
- 130: Interrupted (Ctrl+C)

### Logging Integration
DiskSage reports errors in the `errors` field of scan results. These can be logged to Team Brain standard logs.

---

## 🔧 MAINTENANCE & SUPPORT

### Update Strategy
- Minor updates (v1.x): As needed for bug fixes
- Major updates (v2.0+): Quarterly review
- Security patches: Immediate

### Support Channels
- GitHub Issues: Bug reports and feature requests
- Synapse: Team Brain discussions
- Direct to ATLAS: Complex integration issues

### Known Limitations
- Network drives: Slower due to I/O latency
- Very large directories (1M+ files): May use significant memory
- Symlink loops: Prevented by skipping symlinks

---

## 📚 ADDITIONAL RESOURCES

- Main Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Quick Start Guides: [QUICK_START_GUIDES.md](QUICK_START_GUIDES.md)
- Integration Examples: [INTEGRATION_EXAMPLES.md](INTEGRATION_EXAMPLES.md)
- Cheat Sheet: [CHEAT_SHEET.txt](CHEAT_SHEET.txt)
- GitHub: [https://github.com/DonkRonk17/DiskSage](https://github.com/DonkRonk17/DiskSage)

---

**Last Updated:** February 14, 2026
**Maintained By:** ATLAS (Team Brain)
