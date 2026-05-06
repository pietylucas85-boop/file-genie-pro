"""
Unit tests for analyze_drives.py
Tests MD5 hash generation, drive enumeration, duplicate detection, tier classification
"""

import pytest
import json
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src' / 'backend' / 'engines'))

from analyze_drives import (
    get_drive_tier,
    get_drive_health,
    format_size,
    analyze_duplicates,
    group_projects,
    analyze_all_drives,
    DRIVES_CONFIG,
    DRIVE_TIERS,
    DRIVE_HEALTH
)


class TestDriveTierClassification:
    """Test drive tier detection and classification"""

    def test_get_drive_tier_nvme(self):
        """Test NVMe classification (C: drive)"""
        assert get_drive_tier('C') == 'NVMe'
        assert get_drive_tier('c') == 'NVMe'

    def test_get_drive_tier_sata(self):
        """Test SATA classification"""
        assert get_drive_tier('E') == 'SATA'
        assert get_drive_tier('F') == 'SATA'

    def test_get_drive_tier_usb(self):
        """Test USB classification"""
        assert get_drive_tier('D') == 'USB'

    def test_get_drive_tier_hdd(self):
        """Test HDD classification"""
        assert get_drive_tier('H') == 'HDD'
        assert get_drive_tier('J') == 'HDD'

    def test_get_drive_tier_unknown(self):
        """Test unknown drive defaults to HDD"""
        assert get_drive_tier('Z') == 'HDD'
        assert get_drive_tier('X') == 'HDD'

    def test_get_drive_tier_all_configured_drives(self):
        """Verify all 6 configured drives have expected tiers"""
        expected = {
            'C': 'NVMe',
            'D': 'USB',
            'E': 'SATA',
            'F': 'SATA',
            'H': 'HDD',
            'J': 'HDD'
        }
        for drive, tier in expected.items():
            assert get_drive_tier(drive) == tier, f"Drive {drive} should be {tier}"


class TestDriveHealth:
    """Test drive health status detection"""

    def test_get_drive_health_ok(self):
        """Test drives with OK status"""
        assert get_drive_health('C') == 'OK'
        assert get_drive_health('D') == 'OK'
        assert get_drive_health('E') == 'OK'
        assert get_drive_health('F') == 'OK'

    def test_get_drive_health_warning(self):
        """Test drives with WARNING status"""
        assert get_drive_health('H') == 'WARNING'
        assert get_drive_health('J') == 'WARNING'

    def test_get_drive_health_unknown(self):
        """Test unknown drive returns UNKNOWN"""
        assert get_drive_health('Z') == 'UNKNOWN'


class TestFormatSize:
    """Test size formatting functionality"""

    def test_format_size_bytes(self):
        """Test formatting sizes in bytes"""
        assert format_size(512) == "512.00 B"
        assert format_size(1023) == "1023.00 B"

    def test_format_size_kilobytes(self):
        """Test formatting sizes in kilobytes"""
        result = format_size(1024)
        assert "KB" in result
        assert "1.00" in result

    def test_format_size_megabytes(self):
        """Test formatting sizes in megabytes"""
        result = format_size(1024 * 1024)
        assert "MB" in result
        assert "1.00" in result

    def test_format_size_gigabytes(self):
        """Test formatting sizes in gigabytes"""
        result = format_size(1024 * 1024 * 1024)
        assert "GB" in result
        assert "1.00" in result

    def test_format_size_terabytes(self):
        """Test formatting sizes in terabytes"""
        result = format_size(1024 * 1024 * 1024 * 1024)
        assert "TB" in result
        assert "1.00" in result

    def test_format_size_petabytes(self):
        """Test formatting very large sizes"""
        result = format_size(1024 * 1024 * 1024 * 1024 * 1024)
        assert "PB" in result


class TestDuplicateDetection:
    """Test duplicate file detection logic"""

    def test_analyze_duplicates_no_files(self):
        """Test with empty file list"""
        duplicates, wasted = analyze_duplicates([])
        assert duplicates == {}
        assert wasted == 0

    def test_analyze_duplicates_no_duplicates(self):
        """Test with unique files (no duplicates)"""
        files = [
            {'hash': 'abc123', 'size': 100, 'path': 'file1.txt'},
            {'hash': 'def456', 'size': 200, 'path': 'file2.txt'},
            {'hash': 'ghi789', 'size': 300, 'path': 'file3.txt'}
        ]
        duplicates, wasted = analyze_duplicates(files)
        assert duplicates == {}
        assert wasted == 0

    def test_analyze_duplicates_single_duplicate(self):
        """Test detection of a single duplicate pair"""
        files = [
            {'hash': 'abc123', 'size': 100, 'path': 'file1.txt'},
            {'hash': 'abc123', 'size': 100, 'path': 'file2.txt'}
        ]
        duplicates, wasted = analyze_duplicates(files)
        assert 'abc123' in duplicates
        assert len(duplicates['abc123']) == 2
        assert wasted == 100  # Size * (count - 1)

    def test_analyze_duplicates_multiple_duplicates(self):
        """Test detection of multiple duplicate sets"""
        files = [
            {'hash': 'abc123', 'size': 100, 'path': 'file1.txt'},
            {'hash': 'abc123', 'size': 100, 'path': 'file2.txt'},
            {'hash': 'def456', 'size': 200, 'path': 'file3.txt'},
            {'hash': 'def456', 'size': 200, 'path': 'file4.txt'},
            {'hash': 'def456', 'size': 200, 'path': 'file5.txt'}
        ]
        duplicates, wasted = analyze_duplicates(files)
        assert len(duplicates) == 2
        assert wasted == 100 + 400  # 100 from first set, 400 from second (200 * 2)

    def test_analyze_duplicates_skipped_large_files(self):
        """Test that SKIPPED_LARGE hashes are ignored"""
        files = [
            {'hash': 'SKIPPED_LARGE', 'size': 1000000, 'path': 'large_file.iso'},
            {'hash': 'SKIPPED_LARGE', 'size': 1000000, 'path': 'large_file2.iso'}
        ]
        duplicates, wasted = analyze_duplicates(files)
        assert duplicates == {}
        assert wasted == 0


class TestProjectGrouping:
    """Test project-based file grouping"""

    def test_group_projects_empty(self):
        """Test with no files"""
        projects = group_projects([])
        assert projects == {}

    def test_group_projects_single_project(self):
        """Test grouping files from single project"""
        files = [
            {'path': 'D:\\Projects\\MyApp\\file1.py', 'size': 100},
            {'path': 'D:\\Projects\\MyApp\\file2.py', 'size': 200},
            {'path': 'D:\\Projects\\MyApp\\subdir\\file3.py', 'size': 150}
        ]
        projects = group_projects(files)
        assert 'Projects' in projects
        assert projects['Projects']['count'] == 3
        assert projects['Projects']['size'] == 450

    def test_group_projects_multiple_projects(self):
        """Test grouping files from multiple projects"""
        files = [
            {'path': 'D:\\Projects\\App1\\file1.py', 'size': 100},
            {'path': 'D:\\Projects\\App2\\file2.py', 'size': 200},
            {'path': 'D:\\Work\\Doc1.docx', 'size': 300}
        ]
        projects = group_projects(files)
        assert len(projects) >= 2

    def test_group_projects_tracks_size_correctly(self):
        """Test that file sizes are accumulated correctly"""
        files = [
            {'path': 'D:\\Projects\\App\\file1.py', 'size': 1024},
            {'path': 'D:\\Projects\\App\\file2.py', 'size': 2048}
        ]
        projects = group_projects(files)
        assert projects['Projects']['size'] == 3072


class TestAnalyzeAllDrives:
    """Test overall drive analysis functionality"""

    def test_analyze_all_drives_returns_correct_structure(self):
        """Verify output structure matches specification"""
        drives = ['C', 'D']
        result = analyze_all_drives(drives)

        # Check top-level keys
        assert 'drives' in result
        assert 'totalDuplicates' in result
        assert 'totalWastedSpace' in result
        assert 'projects' in result

    def test_analyze_all_drives_contains_all_drives(self):
        """Verify all requested drives are in results"""
        drives = ['C', 'D', 'E']
        result = analyze_all_drives(drives)

        drive_letters = [d['letter'] for d in result['drives']]
        for drive in drives:
            assert drive in drive_letters

    def test_analyze_all_drives_drive_structure(self):
        """Verify each drive has required fields"""
        drives = ['C']
        result = analyze_all_drives(drives)

        drive = result['drives'][0]
        required_fields = [
            'letter', 'tier', 'health', 'used', 'total',
            'percentFull', 'duplicates', 'wastedSpace'
        ]
        for field in required_fields:
            assert field in drive, f"Missing field: {field}"

    def test_analyze_all_drives_metrics_non_negative(self):
        """Verify all metrics are non-negative"""
        drives = ['C']
        result = analyze_all_drives(drives)

        drive = result['drives'][0]
        assert drive['used'] >= 0
        assert drive['total'] >= 0
        assert drive['percentFull'] >= 0
        assert drive['duplicates'] >= 0
        assert drive['wastedSpace'] >= 0

    def test_analyze_all_drives_percent_full_valid_range(self):
        """Verify percent full is in valid range"""
        drives = ['C']
        result = analyze_all_drives(drives)

        drive = result['drives'][0]
        assert 0 <= drive['percentFull'] <= 100


class TestDriveConfiguration:
    """Test drive configuration constants"""

    def test_drives_config_has_six_drives(self):
        """Verify 6 configured drives"""
        assert len(DRIVES_CONFIG) == 6

    def test_drives_config_contains_all_expected_drives(self):
        """Verify all expected drives are configured"""
        expected = ['C', 'D', 'E', 'F', 'H', 'J']
        assert DRIVES_CONFIG == expected

    def test_drive_tiers_complete(self):
        """Verify all drives have tier mappings"""
        for drive in DRIVES_CONFIG:
            assert drive in DRIVE_TIERS

    def test_drive_health_complete(self):
        """Verify all drives have health status"""
        for drive in DRIVES_CONFIG:
            assert drive in DRIVE_HEALTH


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
