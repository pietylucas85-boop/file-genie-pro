import json
from typing import Dict, List, Any

# Tier-aware movement logic
TIER_POLICIES = {
    'NVMe': {
        'name': 'System (C:)',
        'keep_types': ['system', 'os', 'program files'],
        'move_to': ['SATA', 'HDD'],
        'priority': 1
    },
    'SATA': {
        'name': 'Active Work (F:)',
        'keep_types': ['active', 'projects', 'work'],
        'move_to': ['USB', 'HDD'],
        'priority': 2
    },
    'USB': {
        'name': 'Downloads (D:)',
        'keep_types': ['downloads', 'active projects'],
        'move_to': ['HDD'],
        'priority': 3
    },
    'HDD': {
        'name': 'Archive (H:, J:)',
        'keep_types': ['archive', 'backup', 'old'],
        'move_to': [],
        'priority': 4
    }
}

def generate_cleanup_plan(analysis: Dict[str, Any], safety_level: str = 'high') -> Dict[str, Any]:
    """
    Generate an optimization plan based on drive analysis.

    Args:
        analysis: Output from analyze_all_drives()
        safety_level: 'high', 'medium', 'low'

    Returns:
    {
      "moves": [
        {
          "src": "C:\\Users\\Eve\\...",
          "dst": "F:\\Archive\\...",
          "tier": "NVMe -> SATA",
          "reason": "System drive optimization",
          "priority": 9,
          "estimatedTime": 2500,
          "safetyCheck": "verify_destination_exists"
        },
        ...
      ],
      "deletions": [
        {
          "path": "D:\\...",
          "type": "duplicate",
          "size": 1073741824,
          "reason": "Duplicate of C:\\...",
          "priority": 5,
          "safetyCheck": "backup_first"
        },
        ...
      ],
      "estimatedFreeSpace": 107374182400,
      "estimatedTime": 3600,
      "backupPath": "F:\\EVE_Backups\\{timestamp}",
      "safetyWarnings": []
    }
    """

    moves = []
    deletions = []
    safety_warnings = []

    # Extract drives info
    drives_by_letter = {d['letter']: d for d in analysis.get('drives', [])}
    drives_by_tier = {}
    for letter, info in drives_by_letter.items():
        tier = info['tier']
        if tier not in drives_by_tier:
            drives_by_tier[tier] = []
        drives_by_tier[tier].append(letter)

    # ========== PHASE 1: Handle NVMe (C:) Optimization ==========
    if 'NVMe' in drives_by_tier and 'C' in drives_by_tier['NVMe']:
        nvme_drive = drives_by_letter['C']
        if nvme_drive['percentFull'] > 80:
            safety_warnings.append(f"C: drive is {nvme_drive['percentFull']:.1f}% full - urgent optimization needed")

        # Move non-system files to SATA or HDD
        if 'SATA' in drives_by_tier:
            target = drives_by_tier['SATA'][0]  # e.g., 'F'
            moves.append({
                'src': 'C:\\Users\\Documents',
                'dst': f'{target}:\\Archive\\Documents',
                'tier': f'NVMe -> SATA',
                'reason': 'Free up system drive space',
                'priority': 9,
                'estimatedTime': 3600,
                'safetyCheck': 'verify_destination_exists'
            })

    # ========== PHASE 2: Handle SATA (F:) ==========
    if 'SATA' in drives_by_tier:
        for sata_drive in drives_by_tier['SATA']:
            sata_info = drives_by_letter[sata_drive]
            if sata_info['percentFull'] > 90:
                # Move to HDD
                if 'HDD' in drives_by_tier:
                    target = drives_by_tier['HDD'][0]
                    moves.append({
                        'src': f'{sata_drive}:\\Archives',
                        'dst': f'{target}:\\LongTermArchive',
                        'tier': f'SATA -> HDD',
                        'reason': 'Archive aged content to HDD',
                        'priority': 7,
                        'estimatedTime': 7200,
                        'safetyCheck': 'verify_backup_exists'
                    })

    # ========== PHASE 3: Handle USB (D:) ==========
    if 'USB' in drives_by_tier:
        for usb_drive in drives_by_tier['USB']:
            usb_info = drives_by_letter[usb_drive]
            if usb_info['duplicates'] > 0:
                # Move duplicates to backup location
                if 'HDD' in drives_by_tier:
                    target = drives_by_tier['HDD'][0]
                    deletions.append({
                        'path': f'{usb_drive}:\\_DUPLICATES',
                        'type': 'duplicates',
                        'size': usb_info['wastedSpace'],
                        'reason': f"{usb_info['duplicates']} duplicate files found",
                        'priority': 5,
                        'safetyCheck': 'backup_first'
                    })

    # ========== PHASE 4: Duplicate Handling (All Drives) ==========
    total_deleted_size = 0
    for drive in analysis.get('drives', []):
        if drive['duplicates'] > 0 and drive['wastedSpace'] > 0:
            deletion = {
                'path': f"{drive['letter']}:\\_EVE_CLEANUP\\Duplicates",
                'type': 'duplicate',
                'size': drive['wastedSpace'],
                'reason': f"{drive['duplicates']} duplicate files consuming {drive['formattedWasted']}",
                'priority': 5 - len([d for d in analysis.get('drives', []) if d['percentFull'] > 80]),
                'safetyCheck': 'backup_first'
            }
            deletions.append(deletion)
            total_deleted_size += drive['wastedSpace']

    # ========== Calculate Summary ==========
    estimated_free = total_deleted_size
    for move in moves:
        if 'size' in move:
            estimated_free += move['size']

    estimated_time = 0
    for move in moves:
        estimated_time += move.get('estimatedTime', 0)
    for deletion in deletions:
        estimated_time += deletion.get('estimatedTime', 300)

    # Generate backup path
    import time
    timestamp = time.strftime('%Y%m%d_%H%M%S')
    backup_path = f"F:\\EVE_Backups\\{timestamp}" if 'SATA' in drives_by_tier else f"H:\\EVE_Backups\\{timestamp}"

    # ========== Safety Checks ==========
    if safety_level == 'high':
        if len(moves) > 0:
            safety_warnings.append("High safety: All moves will be logged and reversible")
        if len(deletions) > 0:
            safety_warnings.append("High safety: Duplicates will be quarantined before deletion")
    elif safety_level == 'medium':
        if len(deletions) > 100:
            safety_warnings.append("Medium safety: Large number of deletions may take time")
    else:  # low
        safety_warnings.append("Low safety: Reduced verification checks - use with caution")

    return {
        'moves': moves,
        'deletions': deletions,
        'estimatedFreeSpace': estimated_free,
        'estimatedFreeSpaceFormatted': format_size(estimated_free),
        'estimatedTime': estimated_time,
        'estimatedTimeFormatted': format_time(estimated_time),
        'backupPath': backup_path,
        'safetyWarnings': safety_warnings,
        'safetyLevel': safety_level,
        'totalActions': len(moves) + len(deletions)
    }

def format_size(size):
    """Format size in bytes to human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} PB"

def format_time(seconds):
    """Format seconds to human-readable time."""
    if seconds < 60:
        return f"{seconds} seconds"
    elif seconds < 3600:
        return f"{seconds // 60} minutes"
    else:
        return f"{seconds // 3600} hours {(seconds % 3600) // 60} minutes"

def validate_plan(plan: Dict[str, Any]) -> Dict[str, bool]:
    """
    Validate a cleanup plan for safety and feasibility.

    Returns:
    {
      "isValid": true,
      "canExecute": true,
      "hasBackup": false,
      "warnings": ["..."],
      "errors": []
    }
    """
    warnings = []
    errors = []

    # Check for empty plan
    if len(plan.get('moves', [])) == 0 and len(plan.get('deletions', [])) == 0:
        warnings.append("Plan has no actions")

    # Check estimated time
    if plan.get('estimatedTime', 0) > 86400:  # > 24 hours
        warnings.append(f"Plan will take {plan.get('estimatedTimeFormatted')} - consider breaking into smaller batches")

    # Check backup path exists
    backup_path = plan.get('backupPath')
    if not backup_path:
        errors.append("No backup path specified")

    # Check for system files in deletions
    for deletion in plan.get('deletions', []):
        if 'system' in deletion['path'].lower() or 'windows' in deletion['path'].lower():
            errors.append(f"System files detected in deletions: {deletion['path']}")

    return {
        'isValid': len(errors) == 0,
        'canExecute': len(errors) == 0 and plan.get('estimatedTime', 0) < 86400,
        'hasBackup': plan.get('backupPath') is not None,
        'warnings': warnings,
        'errors': errors
    }

def main():
    """Example usage."""
    # Mock analysis data
    analysis = {
        'drives': [
            {
                'letter': 'C',
                'tier': 'NVMe',
                'health': 'OK',
                'used': 512000000000,
                'total': 1000000000000,
                'percentFull': 51.2,
                'duplicates': 45,
                'wastedSpace': 1073741824,
                'formattedUsed': '512.00 GB',
                'formattedTotal': '1000.00 GB',
                'formattedWasted': '1.00 GB'
            },
            {
                'letter': 'F',
                'tier': 'SATA',
                'health': 'OK',
                'used': 800000000000,
                'total': 2000000000000,
                'percentFull': 40.0,
                'duplicates': 0,
                'wastedSpace': 0,
                'formattedUsed': '800.00 GB',
                'formattedTotal': '2000.00 GB',
                'formattedWasted': '0.00 B'
            }
        ]
    }

    plan = generate_cleanup_plan(analysis, safety_level='high')
    print(json.dumps(plan, indent=2))
    return plan

if __name__ == "__main__":
    main()
