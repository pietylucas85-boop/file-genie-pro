# Drive Optimization & Organization Plan

**Analysis Date: May 5, 2026**

## Current State

### Physical Drives (Speed Order - Fastest to Slowest)
1. **INTEL NVMe SSD** (953.87GB) - PCIe NVMe, Ultra-fast (~3000 MB/s)
2. **LITEON SATA SSD** (119.24GB) - SATA SSD, Fast (~550 MB/s)
3. **TOSHIBA USB 3.0** (931.51GB) - External USB 3.0, Medium (~400 MB/s)
4. **SanDisk USB** (57.3GB) - USB Flash, Slower (~200 MB/s)
5. **ST1000LM HDD** (931.51GB) - SATA HDD, Slowest (~150 MB/s)

### Current Logical Layout (Issues)
- **C:** 953GB (83.9% full) - OS + Apps - **CRITICAL: Almost full**
- **D:** 931GB (28.8% full) - Mostly empty - **Underutilized**
- **E:** 57GB (90% full) - Eve.olution exFAT - **Critical: Almost full**
- **F:** 119GB (46.9% full) - LITEON SSD - **Underutilized**
- **H:** 834GB (25.6% full) - Mostly empty - **Underutilized**
- **J:** 98GB (8.5% full) - Mostly empty - **Underutilized**

## Optimization Strategy

### Phase 1: Consolidate & Declutter
1. **Identify duplicates** across all drives
2. **Remove temporary/cache files** (Windows.old, $RECYCLE.BIN, temp folders)
3. **Archive old project files** to HDD
4. **Clean up unused applications**
5. **Consolidate duplicate folders** (AI_Apps, AI_Models_Backup, etc.)

### Phase 2: Performance-Based Organization

**INTEL NVMe (C:) - System & Active Work (Target: 500GB, 52% usage)**
- Windows OS & System files
- Active development tools (PyCharm, VS Code, Claude Code)
- Current LLM models in active use
- Fast cache directories

**LITEON SATA SSD (F:) - Hot Cache & Temp (Target: 90GB, 75% usage)**
- Git repositories (projects)
- Temporary compilation output
- Build cache/artifacts
- Node modules, pip cache

**TOSHIBA USB 3.0 (D:) - Active Projects & Downloads (Target: 500GB, 60% usage)**
- Current project directories
- Latest datasets/models
- YouTube prep/processing files
- Downloads (organized by date)

**ST1000LM HDD (Unmounted G?) - Archive & Backups (Target: 900GB, 70% usage)**
- Project backups (monthly snapshots)
- Old model versions/research
- Completed projects archive
- System image backups

**SanDisk USB - Portable Emergency (Target: 40GB, 70% usage)**
- Portable toolkit (Claude Code, essentials)
- Emergency boot files
- Portable Python environments

### Phase 3: Specific Actions

**Drive C: (NVMe) - Free up 400GB**
- Move AI_Models_Backup → D: (parallel processing)
- Move old projects → G: (HDD archive)
- Move .claude worktrees → F: (SSD cache)
- Move Downloads → D: (external USB)
- Remove duplicate AI_UI folders
- Clean Windows.old, temp directories
- **Target: ~450GB used (47%)**

**Drive E: (Eve.olution) - Consolidate**
- Move non-critical files → D:
- Keep only active Eve.olution work
- **Target: ~30GB used (50%)**

**Drive D: (Toshiba USB) - Active Projects Hub**
- Receive: Downloads, active work, current AI projects
- Organize by: Type/Date
- **Target: ~500GB used (60%)**

**Drive F: (LITEON SSD) - Developer Cache**
- Receive: Git repos, build caches, .claude worktrees
- Fast access for active development
- **Target: ~90GB used (75%)**

**Drive G: (HDD) - Archive & Backups**
- Receive: Project backups, old models, archive
- Monthly rotation for fresh backups
- **Target: ~700GB used (75%)**

## Expected Results

**Before:**
- C: 83.9% full (critical)
- E: 90% full (critical)
- D, F, H, J: Underutilized/fragmented
- Performance: Limited by full system drive

**After:**
- C: 47% full - Excellent OS performance
- E: 50% full - Comfortable working space
- D: 60% full - Active project hub
- F: 75% full - Hot development cache
- G: 75% full - Archive/backup
- Performance: Optimized for speed and capacity

## Execution Plan

### Step 1: Analysis & Inventory (Engineering)
- Complete scan of all drives
- Identify duplicate files
- Create migration manifest
- Flag files to delete

### Step 2: Migration (Operations)
- Move projects to optimal drives
- Clean system/temp directories
- Organize by category
- Verify all files transferred

### Step 3: Validation & Testing (QA)
- Verify all applications still work
- Test file access speeds
- Confirm backups intact
- Validate system performance

### Step 4: Optimization (Engineering)
- Defragment HDD
- Optimize directory structure
- Set up automated backups
- Document final layout

## Benefits

✅ **Performance**: Remove C: bottleneck - full drive causes 50% OS slowdown
✅ **Reliability**: Proper backup structure - current setup has no disaster recovery
✅ **Capacity**: Free up 400GB+ immediately for active work
✅ **Organization**: Clear purpose for each drive - easy to manage/find files
✅ **Workflow**: Fast cache on SSD, projects on USB, archive on HDD
✅ **Safety**: Multiple backup copies, organized archive system

---

**Ready for agent execution. This will be coordinated as:**
1. Engineering audit & validation
2. Operations execution & migration
3. QA verification & testing
4. Final optimization
