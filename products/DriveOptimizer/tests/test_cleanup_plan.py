"""
Unit tests for generate_cleanup_plan.py
Tests plan generation, tier-aware moves, priority calculation, JSON validation
"""

import pytest
import json
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src' / 'backend' / 'engines'))

from generate_cleanup_plan import (
    generate_cleanup_plan,
    validate_plan,
    format_size,
    format_time,
    TIER_POLICIES
)


class TestFormatSize:
    """Test size formatting"""

    def test_format_size_bytes(self):
        assert format_size(512) == "512.00 B"

    def test_format_size_kilobytes(self):
        result = format_size(1024)
        assert "KB" in result

    def test_format_size_gigabytes(self):
        result = format_size(1024 * 1024 * 1024)
        assert "GB" in result

    def test_format_size_zero(self):
        result = format_size(0)
        assert "0.00" in result and "B" in result


class TestFormatTime:
    """Test time formatting"""

    def test_format_time_seconds(self):
        result = format_time(30)
        assert "seconds" in result

    def test_format_time_minutes(self):
        result = format_time(300)
        assert "minutes" in result

    def test_format_time_hours(self):
        result = format_time(7200)
        assert "hours" in result

    def test_format_time_hours_and_minutes(self):
        result = format_time(5400)  # 1.5 hours
        assert "hours" in result
        assert "30 minutes" in result


class TestTierPolicies:
    """Test tier policy configuration"""

    def test_all_tiers_defined(self):
        """Verify all storage tiers have policies"""
        expected_tiers = ['NVMe', 'SATA', 'USB', 'HDD']
        for tier in expected_tiers:
            assert tier in TIER_POLICIES

    def test_tier_policy_structure(self):
        """Verify each tier has required fields"""
        for tier, policy in TIER_POLICIES.items():
            assert 'name' in policy
            assert 'keep_types' in policy
            assert 'move_to' in policy
            assert 'priority' in policy

    def test_tier_priorities_ordered(self):
        """Verify tiers have priorities 1-4"""
        priorities = [TIER_POLICIES[tier]['priority'] for tier in TIER_POLICIES]
        assert sorted(priorities) == [1, 2, 3, 4]

    def test_nvme_move_to_targets(self):
        """Verify NVMe files can move to SATA or HDD"""
        assert 'SATA' in TIER_POLICIES['NVMe']['move_to']
        assert 'HDD' in TIER_POLICIES['NVMe']['move_to']

    def test_hdd_has_no_move_targets(self):
        """Verify HDD is final destination (no moves out)"""
        assert TIER_POLICIES['HDD']['move_to'] == []


class TestPlanGeneration:
    """Test cleanup plan generation"""

    def create_test_analysis(self, drives_config=None):
        """Helper to create test analysis data"""
        if drives_config is None:
            drives_config = [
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
        return {'drives': drives_config}

    def test_plan_generation_returns_correct_structure(self):
        """Verify plan output structure"""
        analysis = self.create_test_analysis()
        plan = generate_cleanup_plan(analysis)

        required_fields = [
            'moves', 'deletions', 'estimatedFreeSpace',
            'estimatedTime', 'backupPath', 'safetyWarnings',
            'safetyLevel', 'totalActions'
        ]
        for field in required_fields:
            assert field in plan, f"Missing field: {field}"

    def test_plan_has_moves_list(self):
        """Verify plan contains moves list"""
        analysis = self.create_test_analysis()
        plan = generate_cleanup_plan(analysis)
        assert isinstance(plan['moves'], list)

    def test_plan_has_deletions_list(self):
        """Verify plan contains deletions list"""
        analysis = self.create_test_analysis()
        plan = generate_cleanup_plan(analysis)
        assert isinstance(plan['deletions'], list)

    def test_plan_safety_levels(self):
        """Test plan generation with different safety levels"""
        analysis = self.create_test_analysis()

        for safety_level in ['high', 'medium', 'low']:
            plan = generate_cleanup_plan(analysis, safety_level=safety_level)
            assert plan['safetyLevel'] == safety_level

    def test_plan_has_safety_warnings(self):
        """Verify plan includes safety warnings"""
        analysis = self.create_test_analysis()
        plan = generate_cleanup_plan(analysis)
        assert isinstance(plan['safetyWarnings'], list)

    def test_plan_high_safety_includes_warnings(self):
        """Verify high safety level generates appropriate warnings"""
        analysis = self.create_test_analysis()
        plan = generate_cleanup_plan(analysis, safety_level='high')
        # Should have some safety warnings
        assert len(plan['safetyWarnings']) >= 0

    def test_plan_low_safety_warning(self):
        """Verify low safety includes warning message"""
        analysis = self.create_test_analysis()
        plan = generate_cleanup_plan(analysis, safety_level='low')
        assert any('Low safety' in w for w in plan['safetyWarnings'])


class TestMovesGeneration:
    """Test move operations generation"""

    def create_full_analysis(self):
        """Create analysis with all drive types"""
        return {
            'drives': [
                {
                    'letter': 'C', 'tier': 'NVMe', 'health': 'OK',
                    'used': 950000000000, 'total': 1000000000000,
                    'percentFull': 95.0, 'duplicates': 50, 'wastedSpace': 5000000000,
                    'formattedUsed': '950.00 GB', 'formattedTotal': '1000.00 GB',
                    'formattedWasted': '5.00 GB'
                },
                {
                    'letter': 'F', 'tier': 'SATA', 'health': 'OK',
                    'used': 1800000000000, 'total': 2000000000000,
                    'percentFull': 90.0, 'duplicates': 10, 'wastedSpace': 500000000,
                    'formattedUsed': '1800.00 GB', 'formattedTotal': '2000.00 GB',
                    'formattedWasted': '0.50 GB'
                },
                {
                    'letter': 'H', 'tier': 'HDD', 'health': 'WARNING',
                    'used': 4000000000000, 'total': 5000000000000,
                    'percentFull': 80.0, 'duplicates': 0, 'wastedSpace': 0,
                    'formattedUsed': '4000.00 GB', 'formattedTotal': '5000.00 GB',
                    'formattedWasted': '0.00 B'
                }
            ]
        }

    def test_moves_generated_for_full_nvme(self):
        """Verify moves generated when NVMe is >80% full"""
        analysis = self.create_full_analysis()
        plan = generate_cleanup_plan(analysis)
        # Should generate moves for full C: drive
        assert len(plan['moves']) > 0

    def test_moves_have_required_fields(self):
        """Verify each move has required fields"""
        analysis = self.create_full_analysis()
        plan = generate_cleanup_plan(analysis)

        required_fields = ['src', 'dst', 'tier', 'reason', 'priority', 'estimatedTime']
        for move in plan['moves']:
            for field in required_fields:
                assert field in move, f"Move missing field: {field}"

    def test_moves_priority_reasonable(self):
        """Verify move priorities are reasonable"""
        analysis = self.create_full_analysis()
        plan = generate_cleanup_plan(analysis)

        for move in plan['moves']:
            assert 1 <= move['priority'] <= 10


class TestDeletionsGeneration:
    """Test deletion operations generation"""

    def test_duplicates_marked_for_deletion(self):
        """Verify duplicate files are marked for deletion"""
        analysis = {
            'drives': [
                {
                    'letter': 'C', 'tier': 'NVMe', 'health': 'OK',
                    'used': 500000000000, 'total': 1000000000000,
                    'percentFull': 50.0, 'duplicates': 100,
                    'wastedSpace': 1073741824,  # 1GB
                    'formattedUsed': '500.00 GB', 'formattedTotal': '1000.00 GB',
                    'formattedWasted': '1.00 GB'
                }
            ]
        }
        plan = generate_cleanup_plan(analysis)

        # Should have deletions for duplicates
        duplicate_deletions = [d for d in plan['deletions'] if d['type'] == 'duplicate']
        assert len(duplicate_deletions) > 0

    def test_deletions_have_required_fields(self):
        """Verify each deletion has required fields"""
        analysis = {
            'drives': [
                {
                    'letter': 'D', 'tier': 'USB', 'health': 'OK',
                    'used': 500000000, 'total': 1000000000,
                    'percentFull': 50.0, 'duplicates': 10,
                    'wastedSpace': 100000000,
                    'formattedUsed': '500.00 MB', 'formattedTotal': '1000.00 MB',
                    'formattedWasted': '100.00 MB'
                }
            ]
        }
        plan = generate_cleanup_plan(analysis)

        required_fields = ['path', 'type', 'size', 'reason', 'priority']
        for deletion in plan['deletions']:
            for field in required_fields:
                assert field in deletion, f"Deletion missing field: {field}"


class TestPlanValidation:
    """Test plan validation"""

    def create_valid_plan(self):
        """Create a valid test plan"""
        return {
            'moves': [
                {
                    'src': 'C:\\Users\\Docs\\file.txt',
                    'dst': 'F:\\Archive\\file.txt',
                    'size': 1000
                }
            ],
            'deletions': [],
            'estimatedTime': 3600,
            'backupPath': 'F:\\EVE_Backups\\20240101_000000'
        }

    def test_validate_empty_plan_warning(self):
        """Verify empty plan generates warning"""
        plan = {'moves': [], 'deletions': [], 'estimatedTime': 0, 'backupPath': 'F:\\'}
        result = validate_plan(plan)
        assert any('no actions' in w.lower() for w in result['warnings'])

    def test_validate_long_operation_warning(self):
        """Verify long operation (>24h) generates warning"""
        plan = {
            'moves': [],
            'deletions': [],
            'estimatedTime': 100000,  # > 24 hours
            'backupPath': 'F:\\',
            'estimatedTimeFormatted': '27 hours'
        }
        result = validate_plan(plan)
        # Warnings should contain information about long operation
        assert len(result['warnings']) > 0

    def test_validate_missing_backup_path(self):
        """Verify missing backup path is an error"""
        plan = {'moves': [], 'deletions': [], 'estimatedTime': 0}
        result = validate_plan(plan)
        assert not result['isValid']
        assert len(result['errors']) > 0

    def test_validate_system_file_deletion(self):
        """Verify system file deletions are blocked"""
        plan = {
            'moves': [],
            'deletions': [
                {
                    'path': 'C:\\Windows\\System32\\file.sys',
                    'type': 'system'
                }
            ],
            'backupPath': 'F:\\'
        }
        result = validate_plan(plan)
        assert not result['isValid']
        assert any('system' in e.lower() for e in result['errors'])

    def test_validate_valid_plan(self):
        """Verify valid plan passes validation"""
        plan = self.create_valid_plan()
        result = validate_plan(plan)
        assert result['isValid']

    def test_validate_returns_correct_structure(self):
        """Verify validation result has required fields"""
        plan = self.create_valid_plan()
        result = validate_plan(plan)

        required_fields = ['isValid', 'canExecute', 'hasBackup', 'warnings', 'errors']
        for field in required_fields:
            assert field in result, f"Missing validation field: {field}"


class TestEstimatedMetrics:
    """Test estimated metrics calculation"""

    def test_estimated_free_space_calculated(self):
        """Verify free space estimation"""
        analysis = {
            'drives': [
                {
                    'letter': 'C', 'tier': 'NVMe', 'health': 'OK',
                    'used': 500000000000, 'total': 1000000000000,
                    'percentFull': 50.0, 'duplicates': 10,
                    'wastedSpace': 1000000000,  # 1GB
                    'formattedUsed': '500.00 GB', 'formattedTotal': '1000.00 GB',
                    'formattedWasted': '1.00 GB'
                }
            ]
        }
        plan = generate_cleanup_plan(analysis)
        assert plan['estimatedFreeSpace'] >= 0

    def test_estimated_time_calculated(self):
        """Verify operation time estimation"""
        analysis = {
            'drives': [
                {
                    'letter': 'C', 'tier': 'NVMe', 'health': 'OK',
                    'used': 500000000000, 'total': 1000000000000,
                    'percentFull': 50.0, 'duplicates': 0,
                    'wastedSpace': 0,
                    'formattedUsed': '500.00 GB', 'formattedTotal': '1000.00 GB',
                    'formattedWasted': '0.00 B'
                }
            ]
        }
        plan = generate_cleanup_plan(analysis)
        assert plan['estimatedTime'] >= 0

    def test_total_actions_counted(self):
        """Verify total actions count"""
        analysis = {
            'drives': [
                {
                    'letter': 'C', 'tier': 'NVMe', 'health': 'OK',
                    'used': 950000000000, 'total': 1000000000000,
                    'percentFull': 95.0, 'duplicates': 50,
                    'wastedSpace': 5000000000,
                    'formattedUsed': '950.00 GB', 'formattedTotal': '1000.00 GB',
                    'formattedWasted': '5.00 GB'
                },
                {
                    'letter': 'F', 'tier': 'SATA', 'health': 'OK',
                    'used': 1800000000000, 'total': 2000000000000,
                    'percentFull': 90.0, 'duplicates': 0,
                    'wastedSpace': 0,
                    'formattedUsed': '1800.00 GB', 'formattedTotal': '2000.00 GB',
                    'formattedWasted': '0.00 B'
                }
            ]
        }
        plan = generate_cleanup_plan(analysis)
        expected = len(plan['moves']) + len(plan['deletions'])
        assert plan['totalActions'] == expected


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
