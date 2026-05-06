# Drive Optimizer Pro - Core Engine
# Production-grade disk optimization and file management

param(
    [string]$SystemId = "default",
    [switch]$AnalyzeOnly = $false,
    [switch]$DryRun = $false,
    [string]$OutputJson = ""
)

# ============================================================================
# CONFIGURATION & CONSTANTS
# ============================================================================

$Config = @{
    BackupDays = 30
    SafeDeletionPatterns = @(
        "*.tmp", "*.temp", "~*", "*.bak",
        "thumbs.db", "desktop.ini",
        ".git\objects", "node_modules", "__pycache__",
        ".gradle", ".m2", "pip-cache"
    )
    CriticalPaths = @(
        "C:\Windows",
        "C:\Program Files",
        "C:\Users\$env:USERNAME\AppData\Roaming\Microsoft"
    )
    PerformanceTiers = @{
        "C:" = @{Name = "System_NVMe"; Speed = 3000; Purpose = "OS and Active Apps"; TargetFill = 60}
        "D:" = @{Name = "USB3_Active"; Speed = 400; Purpose = "Active Projects"; TargetFill = 70}
        "E:" = @{Name = "SSD_Cache"; Speed = 550; Purpose = "Build Cache"; TargetFill = 75}
        "F:" = @{Name = "HDD_Archive"; Speed = 150; Purpose = "Archive Storage"; TargetFill = 80}
    }
}

# ============================================================================
# LOGGING & UTILITIES
# ============================================================================

class OptimizerLog {
    [datetime]$StartTime
    [array]$Entries = @()
    [string]$SystemId

    OptimizerLog([string]$id) {
        $this.SystemId = $id
        $this.StartTime = Get-Date
    }

    [void] LogInfo([string]$message) {
        $entry = @{
            Timestamp = Get-Date
            Level = "INFO"
            Message = $message
        }
        $this.Entries += $entry
        Write-Host "[INFO] $message" -ForegroundColor White
    }

    [void] LogSuccess([string]$message) {
        $entry = @{
            Timestamp = Get-Date
            Level = "SUCCESS"
            Message = $message
        }
        $this.Entries += $entry
        Write-Host "[SUCCESS] $message" -ForegroundColor Green
    }

    [void] LogWarning([string]$message) {
        $entry = @{
            Timestamp = Get-Date
            Level = "WARNING"
            Message = $message
        }
        $this.Entries += $entry
        Write-Host "[WARNING] $message" -ForegroundColor Yellow
    }

    [void] LogError([string]$message) {
        $entry = @{
            Timestamp = Get-Date
            Level = "ERROR"
            Message = $message
        }
        $this.Entries += $entry
        Write-Host "[ERROR] $message" -ForegroundColor Red
    }

    [object] GetReport() {
        return @{
            SystemId = $this.SystemId
            StartTime = $this.StartTime
            EndTime = Get-Date
            Duration = ((Get-Date) - $this.StartTime).TotalSeconds
            TotalEntries = $this.Entries.Count
            Entries = $this.Entries
        }
    }
}

# ============================================================================
# DRIVE ANALYSIS
# ============================================================================

function Get-DriveAnalysis {
    param([array]$Drives)

    $analysis = @()

    foreach ($drive in $Drives) {
        try {
            $vol = Get-Volume -DriveLetter $drive.TrimEnd(':') -ErrorAction SilentlyContinue
            if ($vol -and $vol.Size -gt 0) {
                $used = ($vol.Size - $vol.SizeRemaining) / 1GB
                $free = $vol.SizeRemaining / 1GB
                $percentFull = [math]::Round(($used / ($vol.Size / 1GB)) * 100, 1)

                $driveData = @{
                    Drive = $drive
                    Label = $vol.FileSystemLabel
                    Total = [math]::Round($vol.Size / 1GB, 1)
                    Used = [math]::Round($used, 1)
                    Free = [math]::Round($free, 1)
                    PercentFull = $percentFull
                    FileSystem = $vol.FileSystem
                    HealthStatus = "Healthy"
                }

                # Warn if drive is critically full
                if ($percentFull -gt 90) {
                    $driveData.HealthStatus = "Critical"
                } elseif ($percentFull -gt 80) {
                    $driveData.HealthStatus = "Warning"
                }

                $analysis += $driveData
            }
        } catch {
            # Skip inaccessible drives
        }
    }

    return $analysis
}

# ============================================================================
# DUPLICATE FILE DETECTION
# ============================================================================

function Find-DuplicateFiles {
    param(
        [string]$RootPath,
        [string]$Log
    )

    $Log.LogInfo("Scanning for duplicate files in $RootPath...")
    $duplicates = @{}
    $fileHashes = @{}

    try {
        $files = Get-ChildItem -Path $RootPath -File -Recurse -ErrorAction SilentlyContinue |
                 Where-Object { $_.Length -gt 1MB }  # Only check files > 1MB

        foreach ($file in $files) {
            try {
                $hash = (Get-FileHash $file.FullName -Algorithm MD5 -ErrorAction SilentlyContinue).Hash
                if ($hash) {
                    if ($fileHashes.ContainsKey($hash)) {
                        if (-not $duplicates.ContainsKey($hash)) {
                            $duplicates[$hash] = @($fileHashes[$hash])
                        }
                        $duplicates[$hash] += $file.FullName
                    } else {
                        $fileHashes[$hash] = $file.FullName
                    }
                }
            } catch {
                # Skip files that can't be hashed
            }
        }
    } catch {
        $Log.LogWarning("Error scanning $RootPath : $_")
    }

    $duplicateGroups = @()
    foreach ($hash in $duplicates.Keys) {
        $group = @{
            Hash = $hash
            Count = $duplicates[$hash].Count
            Files = $duplicates[$hash]
            TotalSize = 0
        }

        foreach ($file in $duplicates[$hash]) {
            if (Test-Path $file) {
                $group.TotalSize += (Get-Item $file).Length
            }
        }

        $duplicateGroups += $group
    }

    return $duplicateGroups
}

# ============================================================================
# CLEANUP ANALYSIS
# ============================================================================

function Analyze-CleanupOpportunities {
    param([string]$Log)

    $Log.LogInfo("Analyzing cleanup opportunities...")
    $cleanupData = @{
        TempFiles = 0
        CacheFiles = 0
        DuplicateFiles = 0
        UnusedApplications = 0
        TotalSpaceSavings = 0
        Details = @()
    }

    # Analyze temp directories
    $tempDirs = @(
        "C:\Windows\Temp",
        "C:\Users\$env:USERNAME\AppData\Local\Temp"
    )

    foreach ($dir in $tempDirs) {
        if (Test-Path $dir) {
            $size = (Get-ChildItem $dir -Recurse -Force -ErrorAction SilentlyContinue |
                    Measure-Object -Property Length -Sum).Sum / 1MB

            if ($size -gt 0) {
                $cleanupData.TempFiles += $size
                $cleanupData.Details += @{
                    Type = "Temp"
                    Path = $dir
                    Size = [math]::Round($size, 2)
                }
            }
        }
    }

    # Analyze cache directories
    $cacheDirs = @(
        "C:\Users\$env:USERNAME\AppData\Local\Temp\Low",
        "C:\Users\$env:USERNAME\.gradle\caches"
    )

    foreach ($dir in $cacheDirs) {
        if (Test-Path $dir) {
            $size = (Get-ChildItem $dir -Recurse -Force -ErrorAction SilentlyContinue |
                    Measure-Object -Property Length -Sum).Sum / 1MB

            if ($size -gt 0) {
                $cleanupData.CacheFiles += $size
            }
        }
    }

    $cleanupData.TotalSpaceSavings = $cleanupData.TempFiles + $cleanupData.CacheFiles
    return $cleanupData
}

# ============================================================================
# MAIN EXECUTION
# ============================================================================

$log = New-Object OptimizerLog($SystemId)

$log.LogInfo("========================================")
$log.LogInfo("DRIVE OPTIMIZER PRO - ANALYSIS ENGINE")
$log.LogInfo("========================================")

# Get available drives
$drives = @('C', 'D', 'E', 'F', 'G', 'H', 'J')
$driveAnalysis = Get-DriveAnalysis $drives

$log.LogInfo("Drive Analysis Complete:")
foreach ($drive in $driveAnalysis) {
    $status = "OK"
    if ($drive.HealthStatus -eq "Critical") { $status = "CRITICAL" }
    elseif ($drive.HealthStatus -eq "Warning") { $status = "WARNING" }

    $log.LogInfo("  $($drive.Drive) [$status] - $($drive.Used)GB / $($drive.Total)GB ($($drive.PercentFull)% full)")
}

# Find duplicates on C: drive
$duplicates = Find-DuplicateFiles "C:\" $log

# Analyze cleanup opportunities
$cleanupOps = Analyze-CleanupOpportunities $log

# Generate report
$report = @{
    SystemId = $SystemId
    Timestamp = Get-Date
    Drives = $driveAnalysis
    Duplicates = $duplicates | Select-Object -First 10
    CleanupOpportunities = $cleanupOps
    LogEntries = $log.GetReport()
}

$log.LogSuccess("========================================")
$log.LogSuccess("ANALYSIS COMPLETE")
$log.LogSuccess("========================================")
$log.LogSuccess("Space recoverable: $([math]::Round(($cleanupOps.TotalSpaceSavings / 1024), 2))GB")

# Output results
if ($OutputJson) {
    $report | ConvertTo-Json -Depth 10 | Out-File -FilePath $OutputJson
    $log.LogSuccess("Report saved to: $OutputJson")
}

return $report
