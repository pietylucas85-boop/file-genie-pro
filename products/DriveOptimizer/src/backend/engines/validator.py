"""
Drive Optimizer - Validation Engine
Ensures optimization operations are safe before execution
"""

import json
import os
import re
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Tuple
from enum import Enum
import psutil
import logging

# Setup logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class ValidationStatus(Enum):
    """Validation status codes"""
    APPROVED = "APPROVED"
    NEEDS_REVIEW = "NEEDS_REVIEW"
    REJECTED = "REJECTED"
    WARNING = "WARNING"


@dataclass
class ValidationReport:
    """Validation report structure"""
    status: str  # APPROVED, NEEDS_REVIEW, REJECTED
    safety_score: float  # 0.0 to 1.0
    reasons: List[str]  # Why status was set
    warnings: List[str]  # Non-blocking warnings
    checks_passed: int
    checks_total: int
    recommendations: List[str]
    blocked_moves: List[Dict[str, Any]]
    timestamp: str

    def to_dict(self):
        """Convert to dictionary"""
        return asdict(self)

    def to_json(self):
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), indent=2)


class OptimizationValidator:
    """
    Validates optimization plans before execution.
    Ensures system files are protected and operations are safe.
    """

    def __init__(self, protected_paths_config: str = None):
        """
        Initialize validator with protected paths configuration

        Args:
            protected_paths_config: Path to protected-paths.json file
        """
        self.protected_paths = self._load_protected_paths(protected_paths_config)
        self.checks_passed = 0
        self.checks_total = 0

    def _load_protected_paths(self, config_path: str = None) -> Dict[str, List[str]]:
        """Load protected paths from configuration file"""
        if config_path is None:
            # Try to find the config file relative to this script
            config_path = Path(__file__).parent.parent / "config" / "protected-paths.json"

        try:
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    return json.load(f)
            else:
                logger.warning(f"Protected paths config not found at {config_path}, using defaults")
                return self._get_default_protected_paths()
        except Exception as e:
            logger.error(f"Error loading protected paths: {e}")
            return self._get_default_protected_paths()

    @staticmethod
    def _get_default_protected_paths() -> Dict[str, List[str]]:
        """Get default protected paths"""
        return {
            "protected": [
                "C:\\Windows",
                "C:\\Program Files",
                "C:\\Program Files (x86)",
                "C:\\ProgramData",
                "C:\\$RECYCLE.BIN",
                "C:\\System Volume Information",
                "C:\\boot",
                "C:\\Recovery"
            ],
            "critical": [
                "C:\\Users\\*\\AppData",
                "C:\\Users\\*\\Documents",
                "C:\\Users\\*\\Desktop"
            ],
            "systemCritical": [
                "pagefile.sys",
                "hiberfil.sys"
            ]
        }

    def validate_plan(self, plan: Dict[str, Any]) -> ValidationReport:
        """
        Validate an optimization plan

        Args:
            plan: Optimization plan with moves, deletions, etc.

        Returns:
            ValidationReport with status and details
        """
        from datetime import datetime

        self.checks_passed = 0
        self.checks_total = 0

        reasons = []
        warnings = []
        blocked_moves = []
        recommendations = []
        safety_score = 1.0

        # Check 1: System file protection
        self.checks_total += 1
        system_violations = self._check_system_files(plan)
        if system_violations:
            self.checks_total += len(system_violations)
            for violation in system_violations:
                reasons.append(f"System file protection violation: {violation['reason']}")
                blocked_moves.append(violation)
                safety_score -= 0.2
        else:
            self.checks_passed += 1

        # Check 2: Backup space availability
        self.checks_total += 1
        backup_check = self._check_backup_space(plan)
        if not backup_check['sufficient']:
            reasons.append(f"Insufficient backup space: {backup_check['message']}")
            safety_score -= 0.2
        else:
            self.checks_passed += 1

        # Check 3: File access and locks
        self.checks_total += 1
        locked_files = self._check_file_access(plan)
        if locked_files:
            warnings.append(f"Found {len(locked_files)} potentially locked files")
            safety_score -= 0.1
        else:
            self.checks_passed += 1

        # Check 4: Permissions
        self.checks_total += 1
        permission_issues = self._check_permissions(plan)
        if permission_issues:
            warnings.extend([f"Permission issue: {issue}" for issue in permission_issues])
            safety_score -= 0.1
        else:
            self.checks_passed += 1

        # Check 5: Destination accessibility
        self.checks_total += 1
        destination_check = self._check_destinations(plan)
        if not destination_check['accessible']:
            reasons.append(f"Destination not accessible: {destination_check['message']}")
            safety_score -= 0.2
        else:
            self.checks_passed += 1

        # Check 6: Operation duration
        self.checks_total += 1
        duration_check = self._check_operation_duration(plan)
        if duration_check['duration_hours'] > 8:
            warnings.append(f"Long operation estimated: {duration_check['duration_hours']} hours")
            safety_score -= 0.05
        else:
            self.checks_passed += 1

        # Add recommendations
        if safety_score < 0.9:
            recommendations.append("Review blocked moves before proceeding")
        if warnings:
            recommendations.append("Address warnings to improve safety")
        if len(plan.get('moves', [])) > 1000:
            recommendations.append("Large number of operations - consider breaking into smaller batches")

        # Determine overall status
        status = self._determine_status(safety_score, reasons, warnings)

        # Ensure safety score is within bounds
        safety_score = max(0.0, min(1.0, safety_score))

        report = ValidationReport(
            status=status,
            safety_score=safety_score,
            reasons=reasons,
            warnings=warnings,
            checks_passed=self.checks_passed,
            checks_total=self.checks_total,
            recommendations=recommendations,
            blocked_moves=blocked_moves,
            timestamp=datetime.now().isoformat()
        )

        return report

    def _check_system_files(self, plan: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Check for protected system files in the plan

        Returns:
            List of violations found
        """
        violations = []
        protected = self.protected_paths.get('protected', [])
        critical = self.protected_paths.get('critical', [])

        moves = plan.get('moves', [])
        deletes = plan.get('deletions', [])

        # Check deletions
        for delete_op in deletes:
            file_path = delete_op.get('path', '').upper()

            # Check against protected paths
            for protected_path in protected:
                if file_path.startswith(protected_path.upper()):
                    violations.append({
                        'path': delete_op.get('path'),
                        'operation': 'delete',
                        'reason': f'Protected system path: {protected_path}',
                        'severity': 'critical'
                    })
                    break

            # Check against critical paths
            for critical_path in critical:
                if self._path_matches_pattern(file_path, critical_path.upper()):
                    violations.append({
                        'path': delete_op.get('path'),
                        'operation': 'delete',
                        'reason': f'Critical user data path: {critical_path}',
                        'severity': 'high'
                    })
                    break

        # Check moves to protected locations
        for move_op in moves:
            dest_path = move_op.get('destination', '').upper()

            for protected_path in protected:
                if dest_path.startswith(protected_path.upper()):
                    violations.append({
                        'path': move_op.get('source'),
                        'destination': move_op.get('destination'),
                        'operation': 'move',
                        'reason': f'Cannot move to protected path: {protected_path}',
                        'severity': 'critical'
                    })
                    break

        return violations

    def _check_backup_space(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Check if backup drive has sufficient space

        Returns:
            Dict with 'sufficient' boolean and 'message'
        """
        backup_drive = plan.get('backup_drive', 'H:')
        total_size_bytes = plan.get('total_size_bytes', 0)
        required_backup_size = plan.get('required_backup_size', total_size_bytes)

        # Add 2GB safety margin
        safety_margin = 2 * 1024 * 1024 * 1024  # 2GB

        try:
            # Check if drive exists and has space
            drive_path = backup_drive if backup_drive.endswith('\\') else backup_drive + '\\'
            if not os.path.exists(drive_path):
                return {
                    'sufficient': False,
                    'message': f'Backup drive {backup_drive} not found'
                }

            disk_usage = psutil.disk_usage(drive_path)
            available_space = disk_usage.free

            # Convert to GB for display
            required_gb = (required_backup_size + safety_margin) / (1024 * 1024 * 1024)
            available_gb = available_space / (1024 * 1024 * 1024)

            if available_space >= (required_backup_size + safety_margin):
                return {
                    'sufficient': True,
                    'message': f'Backup space sufficient: {available_gb:.2f}GB available',
                    'available_gb': available_gb,
                    'required_gb': required_gb
                }
            else:
                return {
                    'sufficient': False,
                    'message': f'Insufficient space: need {required_gb:.2f}GB, have {available_gb:.2f}GB'
                }
        except Exception as e:
            return {
                'sufficient': False,
                'message': f'Error checking backup space: {str(e)}'
            }

    def _check_file_access(self, plan: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Check for locked or inaccessible files

        Returns:
            List of files that might be locked
        """
        locked_files = []

        moves = plan.get('moves', [])
        for move_op in moves:
            source = move_op.get('source', '')

            try:
                # Try to open file for read access
                if os.path.isfile(source):
                    with open(source, 'rb'):
                        pass  # Just check if we can open it
            except IOError:
                locked_files.append({
                    'path': source,
                    'reason': 'File may be locked by another process'
                })
            except Exception as e:
                locked_files.append({
                    'path': source,
                    'reason': f'Error accessing file: {str(e)}'
                })

        return locked_files

    def _check_permissions(self, plan: Dict[str, Any]) -> List[str]:
        """
        Check file and directory permissions

        Returns:
            List of permission issues
        """
        issues = []

        moves = plan.get('moves', [])
        for move_op in moves:
            source = move_op.get('source', '')
            dest = move_op.get('destination', '')

            try:
                # Check source is readable
                if not os.access(source, os.R_OK):
                    issues.append(f"Source not readable: {source}")

                # Check destination directory is writable
                dest_dir = os.path.dirname(dest)
                if dest_dir and not os.access(dest_dir, os.W_OK):
                    issues.append(f"Destination not writable: {dest_dir}")
            except Exception as e:
                issues.append(f"Permission check error for {source}: {str(e)}")

        return issues

    def _check_destinations(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Check that destination drives are accessible and writable

        Returns:
            Dict with 'accessible' boolean and 'message'
        """
        moves = plan.get('moves', [])
        destinations = set()

        for move_op in moves:
            dest = move_op.get('destination', '')
            if dest:
                # Extract drive letter
                drive = dest.split(':')[0] + ':' if ':' in dest else dest
                destinations.add(drive)

        try:
            for drive in destinations:
                drive_path = drive if drive.endswith('\\') else drive + '\\'

                if not os.path.exists(drive_path):
                    return {
                        'accessible': False,
                        'message': f'Destination drive {drive} not found'
                    }

                if not os.access(drive_path, os.W_OK):
                    return {
                        'accessible': False,
                        'message': f'Destination drive {drive} not writable'
                    }

            return {
                'accessible': True,
                'message': f'All {len(destinations)} destination drive(s) accessible and writable'
            }
        except Exception as e:
            return {
                'accessible': False,
                'message': f'Error checking destinations: {str(e)}'
            }

    def _check_operation_duration(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Estimate operation duration based on file sizes

        Returns:
            Dict with estimated duration
        """
        total_size_bytes = plan.get('total_size_bytes', 0)

        # Assume average transfer speed of 100 MB/s
        # (actual speed varies by disk and system)
        average_speed_mb_s = 100

        total_size_mb = total_size_bytes / (1024 * 1024)
        duration_seconds = (total_size_mb / average_speed_mb_s) if average_speed_mb_s > 0 else 0
        duration_hours = duration_seconds / 3600

        return {
            'duration_seconds': duration_seconds,
            'duration_hours': duration_hours,
            'estimated_completion': f'{int(duration_hours)}h {int((duration_hours % 1) * 60)}m'
        }

    def _determine_status(self, safety_score: float, reasons: List[str],
                         warnings: List[str]) -> str:
        """Determine overall validation status"""
        if reasons:  # Has critical issues
            return ValidationStatus.REJECTED.value

        if safety_score < 0.8:
            return ValidationStatus.NEEDS_REVIEW.value

        if warnings:
            return ValidationStatus.WARNING.value

        return ValidationStatus.APPROVED.value

    @staticmethod
    def _path_matches_pattern(path: str, pattern: str) -> bool:
        """Check if path matches a pattern (with wildcards)"""
        # Convert wildcard pattern to regex
        # Escape special regex chars first, then replace * with .*
        pattern = re.escape(pattern)
        pattern = pattern.replace(r'\*', '.*')
        regex = f"^{pattern}.*"
        return bool(re.match(regex, path, re.IGNORECASE))


def create_example_plan() -> Dict[str, Any]:
    """Create an example optimization plan for testing"""
    return {
        'plan_id': 'test-plan-001',
        'backup_drive': 'H:',
        'total_size_bytes': 1024 * 1024 * 1024,  # 1GB
        'required_backup_size': 1024 * 1024 * 1024,
        'moves': [
            {
                'source': 'C:\\Users\\TestUser\\Downloads\\large_file.zip',
                'destination': 'D:\\Downloads\\large_file.zip',
                'size_bytes': 512 * 1024 * 1024
            },
            {
                'source': 'C:\\Users\\TestUser\\Documents\\project.docx',
                'destination': 'D:\\Documents\\project.docx',
                'size_bytes': 10 * 1024 * 1024
            }
        ],
        'deletions': []
    }


if __name__ == '__main__':
    # Test the validator
    validator = OptimizationValidator()

    # Test with a safe plan
    plan = create_example_plan()
    report = validator.validate_plan(plan)

    print("Validation Report:")
    print(report.to_json())
    print(f"\nStatus: {report.status}")
    print(f"Safety Score: {report.safety_score:.2f}")
    print(f"Checks Passed: {report.checks_passed}/{report.checks_total}")
