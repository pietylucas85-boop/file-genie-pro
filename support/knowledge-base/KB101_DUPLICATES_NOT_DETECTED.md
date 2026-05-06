# KB101: File Genie Doesn't Detect Duplicates

**Category**: Troubleshooting  
**Created**: May 22, 2026  
**Last Updated**: May 22, 2026

---

## Issue
File Genie Pro analysis completes but shows "0 duplicates found" when you know you have duplicate files.

---

## Causes & Solutions

### 1. Cache Not Cleared
File Genie caches analysis results. Old cache can cause issues.

**Solution**:
1. Click "Settings" (gear icon, top-right)
2. Find "Cache" section
3. Click "Clear Cache"
4. Restart File Genie Pro
5. Run analysis again

### 2. Excluding Common Folders
Check if you've excluded the folders containing duplicates.

**Solution**:
1. Click "Settings"
2. Find "Excluded Folders"
3. Review list - remove if too restrictive
4. Re-run analysis

Default exclusions (safe to keep):
- Windows system folders
- Program Files
- AppData (some system folders)

### 3. File Types Excluded
File Genie may not scan certain file types.

**Solution**:
1. Settings → "File Types"
2. Verify you want to scan:
   - Documents (.doc, .docx, .pdf)
   - Images (.jpg, .png, .bmp)
   - Videos (.mp4, .avi)
   - Archives (.zip, .7z, .rar)
3. Uncheck to exclude, check to include

### 4. Drive Not Fully Scanned
Large drives may timeout on slow systems.

**Solution**:
1. Try analyzing one drive at a time
2. Close other programs (browsers, etc.)
3. Increase scan timeout in Settings
4. Try again

### 5. Insufficient RAM
If system runs low on RAM, scan may incomplete.

**Solution**:
1. Close browser tabs, Slack, Teams, etc.
2. Restart Windows
3. Run File Genie immediately after restart
4. Let it complete without interruption

### 6. No Real Duplicates
Your files might be unique (different dates, slightly different content).

**Solution**:
1. Click "View Settings" in results
2. Check detection method:
   - "Exact Match" (100% identical)
   - "Similar Files" (fuzzy matching)
3. Switch to "Similar Files" for near-duplicates

**Note**: File Genie uses hash-based detection (MD5/SHA256) for 99.9% accuracy. If it says 0 duplicates, you likely don't have exact duplicates.

---

## Advanced: Manual Duplicate Check

Want to verify before contacting support?

**Windows PowerShell**:
```powershell
# Count files in a folder
Get-ChildItem -Path "C:\Users\YourName\Downloads" -Recurse | 
  Group-Object -Property Name | 
  Where-Object { $_.Count -gt 1 }
```

If this shows files with same name, they might be duplicates (File Genie will catch these).

---

## Still Not Working?

**Next steps**:
1. Export system info: Help → "Export System Diagnostics"
2. Note the drive size and file count
3. Contact support: support@filegeniepro.com
4. Attach diagnostics file

We'll investigate further.

---

## Related Articles
- [KB003: Analysis Takes Too Long](KB103_ANALYSIS_SLOW.md)
- [KB012: Understanding Analysis Results](KB012_ANALYSIS_RESULTS.md)
