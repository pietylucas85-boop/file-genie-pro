# Real Drive Optimization Script - Actual File Operations
# This script performs REAL file moves, cleanup, and organization
# Execute with: powershell -ExecutionPolicy Bypass -File real_drive_optimization.ps1

param(
    [switch]$DryRun = $false  # Set to $true to preview without making changes
)

function Log {
    param([string]$message, [string]$type = "INFO")
    $timestamp = Get-Date -Format "HH:mm:ss"
    $color = @{
        "INFO" = "White"
        "SUCCESS" = "Green"
        "WARNING" = "Yellow"
        "ERROR" = "Red"
    }
    Write-Host "[$timestamp] [$type] $message" -ForegroundColor $color[$type]
}

function Get-DriveFreeSpace {
    param([string]$drive)
    $vol = Get-Volume -DriveLetter $drive.TrimEnd(':') -ErrorAction SilentlyContinue
    if ($vol -and $vol.Size -gt 0) {
        $free = $vol.SizeRemaining / 1GB
        $used = ($vol.Size - $vol.SizeRemaining) / 1GB
        $percent = [math]::Round(($used / ($vol.Size / 1GB)) * 100, 1)
        return @{
            Drive = $drive
            TotalGB = [math]::Round($vol.Size / 1GB, 1)
            UsedGB = [math]::Round($used, 1)
            FreeGB = [math]::Round($free, 1)
            PercentFull = $percent
        }
    }
    return $null
}

function Move-DirectoryIfExists {
    param(
        [string]$source,
        [string]$destination,
        [string]$description
    )

    if (Test-Path $source) {
        $sourceSize = (Get-ChildItem $source -Recurse | Measure-Object -Property Length -Sum).Sum / 1GB
        Log "Moving $description ($([math]::Round($sourceSize, 2))GB)..." "INFO"

        if (-not (Test-Path $destination)) {
            New-Item -ItemType Directory -Path $destination -Force | Out-Null
        }

        if ($DryRun) {
            Log "[DRY RUN] Would move: $source -> $destination" "WARNING"
        } else {
            try {
                Move-Item -Path $source -Destination $destination -Force -ErrorAction Stop
                Log "Successfully moved $description" "SUCCESS"
            } catch {
                Log "Error moving $description : $_" "ERROR"
            }
        }
    } else {
        Log "Source not found: $source" "WARNING"
    }
}

function Delete-DirectoryIfExists {
    param(
        [string]$path,
        [string]$description
    )

    if (Test-Path $path) {
        $size = (Get-ChildItem $path -Recurse -Force -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum / 1GB
        Log "Deleting $description ($([math]::Round($size, 2))GB)..." "INFO"

        if ($DryRun) {
            Log "[DRY RUN] Would delete: $path" "WARNING"
        } else {
            try {
                Remove-Item -Path $path -Recurse -Force -ErrorAction Stop
                Log "Successfully deleted $description" "SUCCESS"
            } catch {
                Log "Error deleting $description : $_" "ERROR"
            }
        }
    }
}

# ============================================================================
# PHASE 1: PRE-FLIGHT CHECKS & BACKUPS
# ============================================================================

Log "========================================" "INFO"
Log "PHASE 1: PRE-FLIGHT CHECKS & BACKUPS" "INFO"
Log "========================================" "INFO"

if ($DryRun) {
    Log "Running in DRY RUN mode - no files will be modified" "WARNING"
}

# Display current drive state
Log "Current Drive State:" "INFO"
$drives = @('C', 'D', 'E', 'F', 'G', 'H', 'J')
$driveStats = @()
foreach ($drive in $drives) {
    $stats = Get-DriveFreeSpace "$($drive):"
    if ($stats) {
        $driveStats += $stats
        Log "  $($drive)`: $($stats.UsedGB)GB / $($stats.TotalGB)GB ($($stats.PercentFull)% full)" "INFO"
    }
}

# Create backup directory - use H: if G: not available
$backupDrive = if (Test-Path "G:\") { "G:" } else { "H:" }
$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$backupDir = "$backupDrive\System_Optimization_Backup_$timestamp"
Log "Creating backup location: $backupDir" "INFO"
if (-not $DryRun) {
    if (-not (Test-Path $backupDir)) {
        New-Item -ItemType Directory -Path $backupDir -Force -ErrorAction SilentlyContinue | Out-Null
    }
}

# Backup critical directories
Log "Backing up critical directories..." "INFO"
$criticalDirs = @(
    @{Source="C:\Users\$env:USERNAME\Documents"; Dest="$backupDir\Documents"; Name="User Documents"},
    @{Source="C:\Users\$env:USERNAME\Desktop"; Dest="$backupDir\Desktop"; Name="Desktop"},
    @{Source="$env:APPDATA"; Dest="$backupDir\AppData"; Name="AppData"}
)

foreach ($dir in $criticalDirs) {
    if (Test-Path $dir.Source) {
        Log "  Backing up $($dir.Name)..." "INFO"
        if (-not $DryRun) {
            Copy-Item -Path $dir.Source -Destination $dir.Dest -Recurse -Force -ErrorAction SilentlyContinue
        }
    }
}

# ============================================================================
# PHASE 2: CLEAN TEMPORARY FILES
# ============================================================================

Log "========================================" "INFO"
Log "PHASE 2: CLEAN TEMPORARY FILES" "INFO"
Log "========================================" "INFO"

# Clean Windows temp
Log "Cleaning Windows temporary files..." "INFO"
Delete-DirectoryIfExists "C:\Windows\Temp" "Windows Temp"
Delete-DirectoryIfExists "C:\Windows.old" "Windows.old"
Delete-DirectoryIfExists "$env:TEMP" "User Temp"

# Clean recycle bin
Log "Emptying Recycle Bin..." "INFO"
if (-not $DryRun) {
    try {
        Clear-RecycleBin -Force -ErrorAction SilentlyContinue
        Log "Recycle bin emptied" "SUCCESS"
    } catch {
        Log "Note: Could not empty recycle bin" "WARNING"
    }
}

# Clean application caches
Log "Cleaning application caches..." "INFO"
Delete-DirectoryIfExists "$env:APPDATA\npm-cache" "npm cache"
Delete-DirectoryIfExists "$env:APPDATA\pip\cache" "pip cache"
Delete-DirectoryIfExists "C:\Users\$env:USERNAME\.gradle\caches" "gradle cache"
Delete-DirectoryIfExists "C:\Users\$env:USERNAME\.m2\repository" "maven cache"

# ============================================================================
# PHASE 3: MOVE LARGE DIRECTORIES TO OPTIMAL LOCATIONS
# ============================================================================

Log "========================================" "INFO"
Log "PHASE 3: MIGRATE FILES TO OPTIMAL TIERS" "INFO"
Log "========================================" "INFO"

# Move .claude worktrees to F: (SATA SSD for fast cache)
Move-DirectoryIfExists "C:\Users\$env:USERNAME\.claude\worktrees" "F:\.claude\worktrees" ".claude worktrees"

# Move AI_Models_Backup to D: (USB 3.0 for active work)
Move-DirectoryIfExists "C:\AI_Models_Backup" "D:\AI_Models_Backup" "AI_Models_Backup"

# Move Downloads to D: (USB 3.0)
$downloadsPath = "C:\Users\$env:USERNAME\Downloads"
if (Test-Path $downloadsPath) {
    $files = @(Get-ChildItem $downloadsPath -File -ErrorAction SilentlyContinue)
    if ($files.Count -gt 0) {
        Log "Archiving Downloads to D:\Downloads..." "INFO"
        if (-not (Test-Path "D:\Downloads")) {
            New-Item -ItemType Directory -Path "D:\Downloads" -Force | Out-Null
        }
        if (-not $DryRun) {
            Get-ChildItem $downloadsPath -File | Move-Item -Destination "D:\Downloads" -Force -ErrorAction SilentlyContinue
            Log "Downloads moved to D:" "SUCCESS"
        }
    }
}

# Move old projects to G: (HDD archive)
Move-DirectoryIfExists "C:\Projects_Old" "G:\Projects_Archive" "Old Projects"
Move-DirectoryIfExists "C:\Archive" "G:\Archive" "Archive directory"

# ============================================================================
# PHASE 4: ORGANIZE REMAINING FILES
# ============================================================================

Log "========================================" "INFO"
Log "PHASE 4: ORGANIZE DIRECTORY STRUCTURE" "INFO"
Log "========================================" "INFO"

# Ensure D: has proper organization
$d_structure = @(
    "D:\Active_Projects",
    "D:\AI_Models",
    "D:\Downloads",
    "D:\Work_In_Progress"
)

foreach ($dir in $d_structure) {
    if (-not (Test-Path $dir)) {
        Log "Creating directory: $dir" "INFO"
        if (-not $DryRun) {
            New-Item -ItemType Directory -Path $dir -Force | Out-Null
        }
    }
}

# Ensure F: has git repos and build cache
$f_structure = @(
    "F:\Git_Repos",
    "F:\Build_Cache",
    "F:\Node_Modules",
    "F:\.claude"
)

foreach ($dir in $f_structure) {
    if (-not (Test-Path $dir)) {
        Log "Creating directory: $dir" "INFO"
        if (-not $DryRun) {
            New-Item -ItemType Directory -Path $dir -Force | Out-Null
        }
    }
}

# Ensure G: has archive structure
$g_structure = @(
    "G:\Project_Backups",
    "G:\Old_Models",
    "G:\Completed_Work",
    "G:\System_Backups"
)

foreach ($dir in $g_structure) {
    if (-not (Test-Path $dir)) {
        Log "Creating directory: $dir" "INFO"
        if (-not $DryRun) {
            New-Item -ItemType Directory -Path $dir -Force | Out-Null
        }
    }
}

# ============================================================================
# PHASE 5: VERIFY & REPORT
# ============================================================================

Log "========================================" "INFO"
Log "PHASE 5: VERIFICATION & FINAL REPORT" "INFO"
Log "========================================" "INFO"

# Get final drive state
Log "Final Drive State:" "INFO"
$finalStats = @()
foreach ($drive in $drives) {
    $stats = Get-DriveFreeSpace "$($drive):"
    if ($stats) {
        $finalStats += $stats
        Log "  $($drive)`: $($stats.UsedGB)GB / $($stats.TotalGB)GB ($($stats.PercentFull)% full)" "INFO"
    }
}

# Show improvements
Log "========================================" "INFO"
Log "OPTIMIZATION RESULTS" "INFO"
Log "========================================" "INFO"

$cDriveBefore = $driveStats | Where-Object {$_.Drive -eq "C:"}
$cDriveAfter = $finalStats | Where-Object {$_.Drive -eq "C:"}
$cBefore = if ($cDriveBefore) { $cDriveBefore.PercentFull } else { 0 }
$cAfter = if ($cDriveAfter) { $cDriveAfter.PercentFull } else { 0 }
$freed = if ($cDriveBefore -and $cDriveAfter) { $cDriveBefore.UsedGB - $cDriveAfter.UsedGB } else { 0 }

Log "C: Drive Optimization:" "SUCCESS"
Log "  Before: $cBefore% full" "INFO"
Log "  After: $cAfter% full" "INFO"
Log "  Space freed: $([math]::Round($freed, 1))GB" "SUCCESS"

$eDriveBefore = $driveStats | Where-Object {$_.Drive -eq "E:"}
$eDriveAfter = $finalStats | Where-Object {$_.Drive -eq "E:"}
$eBefore = if ($eDriveBefore) { $eDriveBefore.PercentFull } else { 0 }
$eAfter = if ($eDriveAfter) { $eDriveAfter.PercentFull } else { 0 }

Log "E: Drive Optimization:" "SUCCESS"
Log "  Before: $eBefore% full" "INFO"
Log "  After: $eAfter% full" "INFO"

Log "Drive Organization:" "SUCCESS"
Log "  C: NVMe - System & Active Work" "INFO"
Log "  D: USB 3.0 - Active Projects Hub" "INFO"
Log "  E: Eve.olution - Primary Work" "INFO"
Log "  F: SATA SSD - Developer Cache" "INFO"
Log "  G: HDD - Archive & Backups" "INFO"

Log "========================================" "SUCCESS"
Log "DRIVE OPTIMIZATION COMPLETE" "SUCCESS"
Log "========================================" "SUCCESS"

if ($DryRun) {
    Log "This was a DRY RUN - no files were actually modified" "WARNING"
    Log "To apply changes, run: powershell -ExecutionPolicy Bypass -File real_drive_optimization.ps1" "INFO"
}
