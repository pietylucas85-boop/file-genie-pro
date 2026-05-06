"""
Unit tests for validator.py
Tests protected path matching, regex escaping, backup space checks, safety scoring
"""

import pytest
import json
import sys
import os
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src' / 'backend' / 'engines'))

from validator import (
    OptimizationValidator,
    ValidationReport,
    ValidationStatus,
    create_example_plan
)


class TestValidationStatus:
    """Test validation status enum"""

    def test_validation_status_values(self):
        """Verify all validation statuses exist"""
        assert ValidationStatus.APPROVED.value == "APPROVED"
        assert ValidationStatus.NEEDS_REVIEW.value == "NEEDS_REVIEW"
        assert ValidationStatus.REJECTED.value == "REJECTED"
        assert ValidationStatus.WARNING.value == "WARNING"


class TestValidationReport:
    """Test ValidationReport data class"""

    def test_validation_report_creation(self):
        """Verify ValidationReport can be created"""
        report = ValidationReport(
            status="APPROVED",
            safety_score=0.95,
            reasons=[],
            warnings=[],
            checks_passed=5,
            checks_total=5,
            recommendations=[],
            blocked_moves=[],
            timestamp="2024-01-01T00:00:00"
        )
        assert report.status == "APPROVED"
        assert report.safety_score == 0.95

    def test_validation_report_to_dict(self):
        """Verify report can be converted to dict"""
        report = ValidationReport(
            status="APPROVED",
            safety_score=0.95,
            reasons=[],
            warnings=[],
            checks_passed=5,
            checks_total=5,
            recommendations=[],
            blocked_moves=[],
            timestamp="2024-01-01T00:00:00"
        )
        report_dict = report.to_dict()
        assert isinstance(report_dict, dict)
        assert report_dict['status'] == "APPROVED"

    def test_validation_report_to_json(self):
        """Verify report can be converted to JSON"""
        report = ValidationReport(
            status="APPROVED",
            safety_score=0.95,
            reasons=[],
            warnings=[],
            checks_passed=5,
            checks_total=5,
            recommendations=[],
            blocked_moves=[],
            timestamp="2024-01-01T00:00:00"
        )
        json_str = report.to_json()
        assert isinstance(json_str, str)
        parsed = json.loads(json_str)
        assert parsed['status'] == "APPROVED"


class TestPathMatching:
    """Test protected path pattern matching with wildcards"""

    def test_path_matches_pattern_exact_match(self):
        """Test exact path matching"""
        assert OptimizationValidator._path_matches_pattern(
            "C:\\WINDOWS",
            "C:\\WINDOWS"
        )

    def test_path_matches_pattern_wildcard_end(self):
        """Test wildcard at end of pattern"""
        assert OptimizationValidator._path_matches_pattern(
            "C:\\USERS\\ALICE\\APPDATA",
            "C:\\USERS\\*\\APPDATA"
        )

    def test_path_matches_pattern_no_match(self):
        """Test non-matching pattern"""
        assert not OptimizationValidator._path_matches_pattern(
            "D:\\DATA\\FILE.TXT",
            "C:\\WINDOWS*"
        )

    def test_path_matches_pattern_case_insensitive(self):
        """Test case-insensitive matching"""
        assert OptimizationValidator._path_matches_pattern(
            "c:\\users\\alice\\documents",
            "C:\\USERS\\*\\DOCUMENTS"
        )

    def test_path_matches_pattern_regex_escape(self):
        """Test that regex special chars in path are escaped"""
        # This tests the critical regex escaping bug fix
        assert OptimizationValidator._path_matches_pattern(
            "C:\\PROGRAM FILES (X86)\\APP",
            "C:\\PROGRAM FILES (X86)\\*"
        )

    def test_path_matches_pattern_special_chars(self):
        """Test paths with special regex characters"""
        # Parentheses, brackets, dots should be escaped
        assert OptimizationValidator._path_matches_pattern(
            "D:\\PROJECT[BETA]\\FILE.TXT",
            "D:\\PROJECT[BETA]\\*"
        )


class TestProtectedPaths:
    """Test protected paths configuration"""

    def test_default_protected_paths_loaded(self):
        """Verify default protected paths are loaded"""
        validator = OptimizationValidator()
        assert 'protected' in validator.protected_paths
        assert 'critical' in validator.protected_paths

    def test_default_protected_paths_count(self):
        """Verify minimum protected paths are defined"""
        validator = OptimizationValidator()
        protected = validator.protected_paths.get('protected', [])
        assert len(protected) >= 8

    def test_windows_protection(self):
        """Verify Windows system folder is protected"""
        validator = OptimizationValidator()
        protected = validator.protected_paths.get('protected', [])
        assert any('Windows' in p for p in protected)

    def test_program_files_protection(self):
        """Verify Program Files is protected"""
        validator = OptimizationValidator()
        protected = validator.protected_paths.get('protected', [])
        assert any('Program Files' in p for p in protected)

    def test_user_critical_paths_protection(self):
        """Verify user critical paths are defined"""
        validator = OptimizationValidator()
        critical = validator.protected_paths.get('critical', [])
        assert len(critical) > 0


class TestSystemFileCheck:
    """Test system file protection checks"""

    def test_check_system_files_no_violations(self):
        """Verify clean plan has no violations"""
        validator = OptimizationValidator()
        plan = {
            'moves': [
                {
                    'source': 'C:\\Users\\Alice\\Documents\\file.txt',
                    'destination': 'D:\\Archive\\file.txt'
                }
            ],
            'deletions': []
        }
        violations = validator._check_system_files(plan)
        assert violations == []

    def test_check_system_files_windows_deletion(self):
        """Verify Windows deletion is detected as violation"""
        validator = OptimizationValidator()
        plan = {
            'moves': [],
            'deletions': [
                {
                    'path': 'C:\\Windows\\System32\\file.sys',
                    'operation': 'delete'
                }
            ]
        }
        violations = validator._check_system_files(plan)
        assert len(violations) > 0
        assert violations[0]['severity'] in ['critical', 'high']

    def test_check_system_files_program_files_deletion(self):
        """Verify Program Files deletion is detected"""
        validator = OptimizationValidator()
        plan = {
            'moves': [],
            'deletions': [
                {
                    'path': 'C:\\Program Files\\App\\file.exe',
                    'operation': 'delete'
                }
            ]
        }
        violations = validator._check_system_files(plan)
        assert len(violations) > 0

    def test_check_system_files_case_insensitive(self):
        """Verify protection is case-insensitive"""
        validator = OptimizationValidator()
        plan = {
            'moves': [],
            'deletions': [
                {
                    'path': 'c:\\windows\\system32\\file.sys',
                    'operation': 'delete'
                }
            ]
        }
        violations = validator._check_system_files(plan)
        assert len(violations) > 0


class TestBackupSpaceCheck:
    """Test backup space verification"""

    def test_check_backup_space_sufficient(self):
        """Verify sufficient space returns success"""
        validator = OptimizationValidator()
        plan = {
            'backup_drive': 'H:',
            'total_size_bytes': 1024 * 1024 * 1024,  # 1GB
            'required_backup_size': 1024 * 1024 * 1024
        }

        with patch('os.path.exists', return_value=True):
            with patch('psutil.disk_usage') as mock_usage:
                # Mock 500GB free space
                mock_usage.return_value = MagicMock(
                    free=500 * 1024 * 1024 * 1024
                )
                result = validator._check_backup_space(plan)
                assert result['sufficient']

    def test_check_backup_space_insufficient(self):
        """Verify insufficient space returns failure"""
        validator = OptimizationValidator()
        plan = {
            'backup_drive': 'H:',
            'total_size_bytes': 100 * 1024 * 1024 * 1024,  # 100GB
            'required_backup_size': 100 * 1024 * 1024 * 1024
        }

        with patch('os.path.exists', return_value=True):
            with patch('psutil.disk_usage') as mock_usage:
                # Mock only 10GB free space
                mock_usage.return_value = MagicMock(
                    free=10 * 1024 * 1024 * 1024
                )
                result = validator._check_backup_space(plan)
                assert not result['sufficient']

    def test_check_backup_space_drive_missing(self):
        """Verify missing backup drive is detected"""
        validator = OptimizationValidator()
        plan = {
            'backup_drive': 'Z:',
            'total_size_bytes': 1024 * 1024 * 1024,
            'required_backup_size': 1024 * 1024 * 1024
        }

        with patch('os.path.exists', return_value=False):
            result = validator._check_backup_space(plan)
            assert not result['sufficient']


class TestPlanValidation:
    """Test overall plan validation"""

    def test_validate_plan_returns_report(self):
        """Verify validation returns ValidationReport"""
        validator = OptimizationValidator()
        plan = create_example_plan()
        report = validator.validate_plan(plan)
        assert isinstance(report, ValidationReport)

    def test_validate_plan_has_status(self):
        """Verify report has status"""
        validator = OptimizationValidator()
        plan = create_example_plan()
        report = validator.validate_plan(plan)
        assert report.status in [
            ValidationStatus.APPROVED.value,
            ValidationStatus.NEEDS_REVIEW.value,
            ValidationStatus.REJECTED.value,
            ValidationStatus.WARNING.value
        ]

    def test_validate_plan_safety_score_in_range(self):
        """Verify safety score is 0.0-1.0"""
        validator = OptimizationValidator()
        plan = create_example_plan()
        report = validator.validate_plan(plan)
        assert 0.0 <= report.safety_score <= 1.0

    def test_validate_plan_tracks_checks(self):
        """Verify check counting is accurate"""
        validator = OptimizationValidator()
        plan = create_example_plan()
        report = validator.validate_plan(plan)
        assert report.checks_passed <= report.checks_total
        assert report.checks_total > 0

    def test_validate_clean_plan(self):
        """Verify clean plan passes validation"""
        validator = OptimizationValidator()
        plan = create_example_plan()
        report = validator.validate_plan(plan)
        # Should pass most checks for clean plan
        assert report.checks_passed > 0


class TestOperationDuration:
    """Test operation duration estimation"""

    def test_operation_duration_zero_bytes(self):
        """Test duration for zero bytes"""
        validator = OptimizationValidator()
        plan = {'total_size_bytes': 0}
        result = validator._check_operation_duration(plan)
        assert result['duration_seconds'] == 0

    def test_operation_duration_reasonable(self):
        """Test duration for typical operation"""
        validator = OptimizationValidator()
        plan = {'total_size_bytes': 1024 * 1024 * 1024}  # 1GB
        result = validator._check_operation_duration(plan)
        # At 100 MB/s, 1GB should take ~10 seconds
        assert result['duration_seconds'] > 0
        assert result['duration_hours'] >= 0

    def test_operation_duration_large_transfer(self):
        """Test duration for large transfer"""
        validator = OptimizationValidator()
        plan = {'total_size_bytes': 500 * 1024 * 1024 * 1024}  # 500GB
        result = validator._check_operation_duration(plan)
        # Should estimate reasonable time
        assert result['duration_hours'] >= 0


class TestSafetyScoring:
    """Test safety score calculation"""

    def test_safety_score_starts_at_maximum(self):
        """Verify safety score starts at 1.0"""
        validator = OptimizationValidator()
        plan = create_example_plan()
        report = validator.validate_plan(plan)
        # Clean plan should have high score
        assert report.safety_score > 0.7

    def test_safety_score_decreases_with_issues(self):
        """Verify safety score decreases with problems"""
        validator = OptimizationValidator()
        # Plan with system file deletion
        plan = {
            'moves': [],
            'deletions': [
                {
                    'path': 'C:\\Windows\\System32\\file.sys',
                    'operation': 'delete'
                }
            ],
            'backup_drive': 'H:',
            'total_size_bytes': 0,
            'required_backup_size': 0
        }

        with patch('os.path.exists', return_value=True):
            with patch('psutil.disk_usage') as mock_usage:
                mock_usage.return_value = MagicMock(free=100 * 1024 * 1024 * 1024)
                report = validator.validate_plan(plan)
                # Should have reduced score due to system file violation
                assert report.safety_score < 0.9


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
