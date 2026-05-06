# KB104: How Do I Recover Files From Backup?

**Category**: Troubleshooting  
**Created**: May 22, 2026  
**Last Updated**: May 22, 2026

---

## Overview
File Genie Pro creates an automatic backup before any optimization. You can restore from this backup within 7 days.

---

## Finding Your Backup

### Backup Location
By default, backup is saved to your **largest drive** (usually not C:)

```
Common Locations:
H:\System_Optimization_Backup_2026-05-27_140000\
E:\System_Optimization_Backup_2026-05-27_140000\
D:\System_Optimization_Backup_2026-05-27_140000\
```

### File Explorer Method
1. Open File Explorer
2. Go to each drive (D:, E:, F:, H:, J:)
3. Look for folder named: `System_Optimization_Backup_*`
4. Check the date in the folder name
5. If found, note the full path

---

## Recovery Via File Genie Pro

### Method 1: Undo Last Optimization
**Easiest method - if within 7 days**

1. Open File Genie Pro
2. Click "Results" (from last optimization)
3. Look for "UNDO" or "Restore Backup" button
4. Click it
5. Confirm restoration
6. Wait for restoration to complete (5-60 min depending on size)

### Method 2: Manual Recovery
**If Undo button unavailable**

1. Open File Genie Pro
2. Click "Settings" (gear icon)
3. Find "Recovery" section
4. Click "Browse Backups"
5. Select your backup folder
6. Click "Restore"
7. Confirm (this will undo changes)
8. Wait for restoration

---

## Manual Recovery (If File Genie Won't Start)

### Step 1: Locate Backup
1. Open File Explorer
2. Go to drive H:, E:, or D:
3. Find `System_Optimization_Backup_*` folder
4. Open it
5. You'll see a `backup_index.json` file and folders with your files

### Step 2: Restore Files Manually
**For moved files:**
1. Open the backup folder: `System_Optimization_Backup_*/moved_files/`
2. Copy files from backup
3. Paste back to original location
4. Done!

**For deleted files:**
1. Open the backup folder: `System_Optimization_Backup_*/deleted_files/`
2. Copy files from backup
3. Paste to desired location
4. Done!

### Step 3: Cleanup
1. Once restored, delete the backup folder (optional)
2. You now have your original files back

---

## What Gets Backed Up?

File Genie backs up everything it changed:
- Files moved to different drives
- Files deleted (sent to backup)
- File deletions
- Directory reorganizations

**Does NOT back up** (unchanged files):
- System files (protected)
- Read-only files (usually unchanged)
- Files not touched by optimization

---

## Recovery Examples

### Example 1: Accidentally Deleted Files
```
Problem: Optimization deleted files you wanted to keep

Solution:
1. File Genie Pro → Results → "Restore Backup" 
   OR
2. File Explorer → Backup folder → deleted_files → Copy back

Files restored in 10-15 minutes
```

### Example 2: Moved Files Lost
```
Problem: Optimization moved files to new drive, now can't find them

Solution:
1. File Genie Pro → Results → "Restore Backup"
   OR
2. File Explorer → Backup folder → moved_files → See where they are

Files restored in 30-60 minutes (depending on size)
```

### Example 3: System Unstable After Optimization
```
Problem: Computer acting strange after optimization

Solution:
1. Restore from backup to undo ALL changes
2. Computer returns to pre-optimization state
3. Try optimization again with higher safety score

Full recovery: 15-120 minutes depending on system
```

---

## Backup Limitations

### Time Limit
- Backups retained for **7 days**
- After 7 days, backup is deleted
- Important: Keep backups of critical files yourself!

### Space Requirements
- Backup requires space equal to files moved/deleted
- Usually 10-50% of recovered space
- File Genie checks space availability before backup

### Backup Integrity
- Backup verified before deletion
- Checksums validated during restoration
- If backup corrupted, you'll get a warning

---

## If Recovery Fails

**Contact Support**:
1. Open File Genie Pro
2. Help → "Contact Support"
3. Describe what went wrong
4. Attach system diagnostics (Help → Export Diagnostics)
5. Note backup folder location and date
6. We'll investigate within 24 hours

**What we'll do**:
- Attempt manual recovery
- Verify backup integrity
- Assist with file retrieval if possible
- Provide recovery instructions
- Full refund if unrecoverable

---

## Best Practices

1. **Keep Original Backups**
   - Always backup critical files yourself
   - Don't rely solely on File Genie backup
   - Use external drives or cloud storage

2. **Test Recovery**
   - After optimization, verify files are where expected
   - If unsure, restore backup and try again
   - Better safe than sorry!

3. **Monitor Backup Space**
   - Ensure you have backup space available
   - Delete old backups after 7+ days
   - Keep your largest drive clean

4. **Regular Backups**
   - Backup system before optimization
   - Use Windows Backup for critical data
   - 3-2-1 rule: 3 copies, 2 media types, 1 offsite

---

## Related Articles
- [KB106: Is My Data Safe?](KB106_DATA_SAFETY.md)
- [KB202: Backup & Recovery Guide](KB202_BACKUP_RECOVERY_GUIDE.md)
- [KB107: Optimization Failed - What Now?](KB107_OPTIMIZATION_FAILED.md)
