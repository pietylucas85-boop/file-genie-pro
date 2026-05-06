import json
import os
from collections import defaultdict

# Configuration: drives to analyze
DRIVES_CONFIG = ['C', 'D', 'E', 'F', 'H', 'J']

# Drive tier mapping
DRIVE_TIERS = {
    'C': 'NVMe',      # System drive - fast
    'D': 'USB',       # USB 3.0
    'E': 'SATA',      # SATA SSD
    'F': 'SATA',      # SATA SSD
    'H': 'HDD',       # Hard drive
    'J': 'HDD'        # Hard drive
}

# Mock health status - in production, use WMI or S.M.A.R.T. tools
DRIVE_HEALTH = {
    'C': 'OK',        # System drive usually healthy
    'D': 'OK',        # Most drives are OK
    'E': 'OK',
    'F': 'OK',
    'H': 'WARNING',   # Older HDD may have issues
    'J': 'WARNING'
}

def get_drive_tier(drive_letter):
    """Returns the tier of the drive: 'NVMe' | 'SATA' | 'USB' | 'HDD'"""
    return DRIVE_TIERS.get(drive_letter.upper(), 'HDD')

def get_drive_health(drive_letter):
    """Returns the health of the drive: 'CRITICAL' | 'WARNING' | 'OK'"""
    return DRIVE_HEALTH.get(drive_letter.upper(), 'UNKNOWN')

def format_size(size):
    """Format size in bytes to human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} PB"

def get_drive_usage(drive_letter):
    """Get drive space usage using os.statvfs() (Windows-compatible via ctypes)."""
    try:
        import ctypes
        import sys

        drive_path = f"{drive_letter}:\\"

        # On Windows, use ctypes to get disk usage
        if sys.platform == 'win32':
            free_bytes = ctypes.c_ulonglong(0)
            total_bytes = ctypes.c_ulonglong(0)
            ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                ctypes.c_wchar_p(drive_path),
                None,
                ctypes.pointer(total_bytes),
                ctypes.pointer(free_bytes)
            )
            total = total_bytes.value
            free = free_bytes.value
            used = total - free
            return {
                'total': total,
                'used': used,
                'free': free,
                'percentFull': (used / total * 100) if total > 0 else 0
            }
        else:
            # Fallback for non-Windows (shouldn't happen in production)
            import shutil
            stat = shutil.disk_usage(drive_path)
            return {
                'total': stat.total,
                'used': stat.used,
                'free': stat.free,
                'percentFull': (stat.used / stat.total * 100) if stat.total > 0 else 0
            }
    except Exception as e:
        print(f"Error getting drive usage for {drive_letter}: {e}")
        return {
            'total': 0,
            'used': 0,
            'free': 0,
            'percentFull': 0
        }

def analyze_duplicates(files):
    """Analyze files for duplicates using hash."""
    hashes = defaultdict(list)
    for f in files:
        if f.get('hash') and f.get('hash') != "SKIPPED_LARGE":
            hashes[f['hash']].append(f)

    duplicates = {k: v for k, v in hashes.items() if len(v) > 1}

    wasted_size = 0
    for k, v in duplicates.items():
        # Wasted is size * (count - 1)
        wasted_size += v[0]['size'] * (len(v) - 1)

    return duplicates, wasted_size

def group_projects(files):
    """Group files into projects based on folder structure."""
    projects = defaultdict(lambda: {'count': 0, 'size': 0, 'files': []})

    for f in files:
        path_parts = f['path'].split(os.sep)
        if len(path_parts) > 2:
            # Use the second level folder as "Project"
            project_name = path_parts[1]
            projects[project_name]['count'] += 1
            projects[project_name]['size'] += f['size']

    return projects

def analyze_all_drives(drives):
    """
    Analyze all configured drives.

    Returns:
    {
      "drives": [
        {
          "letter": "C",
          "tier": "NVMe",
          "health": "OK",
          "used": 512000000000,
          "total": 1000000000000,
          "percentFull": 51.2,
          "duplicates": 45,
          "wastedSpace": 1073741824
        },
        ...
      ],
      "totalDuplicates": 150,
      "totalWastedSpace": 5368709120,
      "projects": { "ProjectName": {...} }
    }
    """

    drives_info = []
    all_duplicates = 0
    all_wasted_space = 0
    all_projects = {}

    for drive_letter in drives:
        print(f"Analyzing drive {drive_letter}:")

        # Get drive usage
        usage = get_drive_usage(drive_letter)

        # In production, scan the drive for files and compute duplicates
        # For now, we'll mock this data
        files = []  # Would be populated from actual drive scan
        duplicates, wasted = analyze_duplicates(files)
        projects = group_projects(files)

        drive_info = {
            'letter': drive_letter,
            'tier': get_drive_tier(drive_letter),
            'health': get_drive_health(drive_letter),
            'used': usage['used'],
            'total': usage['total'],
            'percentFull': usage['percentFull'],
            'duplicates': len(duplicates),
            'wastedSpace': wasted,
            'formattedUsed': format_size(usage['used']),
            'formattedTotal': format_size(usage['total']),
            'formattedWasted': format_size(wasted)
        }

        drives_info.append(drive_info)
        all_duplicates += len(duplicates)
        all_wasted_space += wasted
        all_projects.update(projects)

    return {
        'drives': drives_info,
        'totalDuplicates': all_duplicates,
        'totalWastedSpace': all_wasted_space,
        'totalWastedSpaceFormatted': format_size(all_wasted_space),
        'projects': all_projects
    }

def main():
    """Main entry point for command-line usage."""
    print(f"Analyzing drives: {', '.join(DRIVES_CONFIG)}")
    analysis = analyze_all_drives(DRIVES_CONFIG)

    # Output as JSON
    print(json.dumps(analysis, indent=2))

    return analysis

if __name__ == "__main__":
    main()
