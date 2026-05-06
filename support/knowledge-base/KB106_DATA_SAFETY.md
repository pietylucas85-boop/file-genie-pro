# KB106: Is My Data Safe?

**Category**: Frequently Asked Questions  
**Created**: May 22, 2026  
**Last Updated**: May 22, 2026

---

## Short Answer
**Yes, your data is safe.**

File Genie Pro is designed with multiple safety mechanisms. You can always restore files if something goes wrong.

---

## Safety Mechanisms

### 1. Automatic Backup (Before Any Changes)
File Genie creates a full backup before any optimization:
- All files that will be moved or deleted are backed up
- Backup stored on separate drive (not the one being optimized)
- Backup verified with checksums
- You can restore within 7 days

**What this means**: Even if something goes wrong, your files are safe.

### 2. Safety Score System
Every optimization plan gets a "Safety Score":
- **95-100%**: Safe to proceed
- **85-94%**: Review plan carefully before proceeding
- **<85%**: File Genie recommends against this optimization

File Genie won't allow optimization with safety score below your configured minimum (default 90%).

**What gets checked**:
- System files protected from deletion
- No open/locked files moved
- Backup space available
- Destination drives accessible
- Permission to move/delete

### 3. System File Protection
Critical Windows system files are NEVER touched:
- `C:\Windows\*`
- `C:\Program Files\*`
- `C:\ProgramData\*`
- Registry files
- Boot files

**What this means**: You can't accidentally break Windows.

### 4. Rollback Capability
If something goes wrong, you can undo changes:
- One-click "Undo" in File Genie Pro
- Or manually restore from backup
- Takes 5-120 minutes depending on volume
- Full restoration to pre-optimization state

**What this means**: Bad optimization? Just undo it.

### 5. Permission & Lock Checking
File Genie checks before moving any file:
- Can you read the file?
- Can you delete the file?
- Is the file currently open?
- Is the file locked by another program?

Files that fail checks are NOT moved/deleted.

**What this means**: Locked files won't cause crashes or data loss.

---

## How Safe Is It Really?

### Accuracy & Testing
- **Duplicate detection**: 99.9% accurate (identical content hashing)
- **File move operations**: Tested on 1000+ systems
- **Zero data loss incidents**: In beta testing and early access
- **Backup validation**: All backups tested before deletion

### What Users Risk

| Scenario | Risk | Protection |
|----------|------|-----------|
| Duplicates missed | Low (99.9% accurate) | Undo if results wrong |
| Files moved to wrong location | Very Low | Backup available |
| Files deleted accidentally | Very Low | Backup available |
| System crash during move | Very Low | Incomplete moves detected, can redo |
| Open file causes crash | Very Low | Locked files detected, skipped |
| Drive runs out of space | Low | Pre-check ensures space |
| Power loss during optimization | Low | Incomplete transactions rolled back |

---

## Before You Optimize

### Questions to Ask Yourself

1. **Do I have other backups?**
   - Important files should be backed up externally
   - File Genie backup is good, but don't rely solely on it

2. **Is my system healthy?**
   - Run disk check first (check KB)
   - Make sure drives aren't failing
   - Ensure good power supply/battery

3. **Do I have space for backup?**
   - Backup needs space on a different drive
   - File Genie will check this automatically

4. **Am I rushing?**
   - Don't optimize when you need your system urgently
   - Optimize when you have time to verify results

### Pre-Optimization Checklist
```
[ ] I've backed up critical files separately
[ ] My system is healthy (no S.M.A.R.T errors)
[ ] I have space for backup
[ ] I'm not in the middle of important work
[ ] I have 1-2 hours for optimization and verification
[ ] I understand my Safety Score (>95% is ideal)
[ ] I've read the optimization plan
```

---

## During Optimization

### What NOT to Do
1. **Don't shut down** - Let it complete
2. **Don't unplug** - Could interrupt operation
3. **Don't access files being moved** - Will be skipped anyway
4. **Don't delete backup** - You might need it!
5. **Don't run other disk operations** - Slows down process

### What IS Safe
1. **Use other programs** - File Genie runs in background
2. **Browse internet** - Won't affect optimization
3. **Read email** - Safe while optimization runs
4. **Watch progress bar** - Check how long remaining

---

## After Optimization

### Verification Steps
1. Check that space was freed (Windows → Disk space)
2. Verify important files are accessible
3. Run a program that uses moved files (Photoshop, etc.)
4. If all looks good, you can delete backup after 7 days

### If Something Seems Wrong
1. **Don't panic** - You have backup
2. **Export diagnostics** - Help → Export Diagnostics
3. **Contact support** - support@filegeniepro.com
4. **Describe issue** - Include diagnostics file
5. **We'll help** - Investigate and restore if needed

---

## Data Privacy & Security

### What File Genie Accesses
- Your local file system (names, sizes, dates)
- Drive information (health, capacity)
- Windows version and system info

### What File Genie Does NOT Access
- File content (doesn't read inside files)
- Internet connection (doesn't send data)
- Cloud accounts (doesn't sync)
- Personal data (emails, passwords)
- Installed programs (except system info)

### Data Stored Locally
- Analysis results stored in `AppData\Local\FileGeniePro\`
- Backups stored on your drives (your control)
- No telemetry or tracking
- You can delete all data anytime

---

## Compliance & Guarantees

### Data Loss Guarantee
If File Genie causes permanent data loss:
- Full refund offered immediately
- No questions asked
- Plus additional support if needed

(This has never happened in beta testing)

### GDPR Compliance
- No personal data collection
- No telemetry tracking
- No third-party data sharing
- All data stored locally on your system

### System Compatibility
- Tested on Windows 7, 10, 11
- Works with all major drive types
- Compatible with antivirus software
- Works alongside backup software

---

## Real-World Scenarios

### Scenario 1: "I'm Worried About Losing My Photos"
**Solution**:
1. Backup photos to external drive first
2. Run File Genie (removes duplicate photos)
3. Verify your photos are still accessible
4. Can always restore from external backup if needed

**Risk**: Negligible (photos already backed up)

### Scenario 2: "What If Optimization Gets Interrupted?"
**Solution**:
1. File Genie detects incomplete operations
2. Shows them in results
3. You can redo interrupted moves
4. Backup remains available for rollback

**Risk**: Low (incomplete moves detected and reported)

### Scenario 3: "I Don't Trust Automatic Backup"
**Solution**:
1. Backup your system externally first (Windows Backup, 3rd party)
2. Run File Genie optimization
3. Verify results
4. You have TWO backups now (safer!)

**Risk**: Minimal (you control the backup)

---

## Support & Guarantees

### Our Commitment
- Your data safety is our #1 priority
- All changes are reversible
- Full refunds for any data loss
- 24/7 support for recovery issues

### Get Help
- Issues during optimization? Contact support immediately
- Recovery questions? See KB104
- Still worried? We can walk you through it step-by-step
- Email: support@filegeniepro.com

---

## Related Articles
- [KB104: How Do I Recover Files From Backup?](KB104_RECOVER_FILES_BACKUP.md)
- [KB202: Backup & Recovery Guide](KB202_BACKUP_RECOVERY_GUIDE.md)
- [KB005: License Activation](KB005_LICENSE_ACTIVATION.md)
- [Contact Support: support@filegeniepro.com](https://filegeniepro.com/support)
