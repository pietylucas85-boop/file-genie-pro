"""
Drive Optimizer - Pre-Flight Checklist Module
Performs pre-optimization checks and generates user-facing checklist
"""

import os
import json
import psutil
import subprocess
from pathlib import Path
from dataclasses import dataclass
from typing import List, Dict, Any, Tuple
from enum import Enum
from datetime import datetime
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class CheckStatus(Enum):
    """Check status codes"""
    PASSED = "PASSED"
    WARNING = "WARNING"
    FAILED = "FAILED"


@dataclass
class CheckResult:
    """Individual check result"""
    name: str
    status: str  # PASSED, WARNING, FAILED
    message: str
    details: Dict[str, Any] = None

    def to_dict(self):
        return {
            'name': self.name,
            'status': self.status,
            'message': self.message,
            'details': self.details or {}
        }


class PreFlightChecklist:
    """
    Pre-flight checks to ensure system is ready for optimization
    """

    def __init__(self):
        self.checks: List[CheckResult] = []
        self.warnings: List[str] = []
        self.errors: List[str] = []

    def run_all_checks(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run all pre-flight checks

        Args:
            plan: The optimization plan to validate against

        Returns:
            Dict with all check results and summary
        """
        self.checks = []
        self.warnings = []
        self.errors = []

        # Run all checks
        self._check_disk_space(plan)
        self._check_backup_path(plan)
        self._check_target_drives_online(plan)
        self._check_running_processes(plan)
        self._estimate_operation_duration(plan)
        self._check_system_resources()
        self._check_antivirus_interference()

        # Generate summary
        return self._generate_report()

    def _check_disk_space(self, plan: Dict[str, Any]) -> None:
        """Check available disk space on all involved drives"""
        total_size = plan.get('total_size_bytes', 0)
        moves = plan.get('moves', [])

        # Collect all drives involved
        drives = set()
        drives.add(plan.get('backup_drive', 'H:').split(':')[0] + ':')

        for move in moves:
            dest = move.get('destination', '')
            if ':' in dest:
                drives.add(dest.split(':')[0] + ':')

        all_sufficient = True
        details = {}

        for drive in drives:
            try:
                drive_path = drive + '\\' if not drive.endswith('\\') else drive
                if os.path.exists(drive_path):
                    disk = psutil.disk_usage(drive_path)
                    free_gb = disk.free / (1024 ** 3)
                    total_gb = disk.total / (1024 ** 3)
                    used_pct = disk.percent

                    details[drive] = {
                        'free_gb': round(free_gb, 2),
                        'total_gb': round(total_gb, 2),
                        'used_percent': used_pct
                    }

                    # Need at least 5GB free for safety
                    if free_gb < 5:
                        all_sufficient = False
                else:
                    all_sufficient = False
                    details[drive] = {'error': 'Drive not found'}
            except Exception as e:
                all_sufficient = False
                details[drive] = {'error': str(e)}

        status = CheckStatus.PASSED.value if all_sufficient else CheckStatus.FAILED.value
        message = "Sufficient disk space on all drives" if all_sufficient \
            else "One or more drives have insufficient space (need 5GB minimum free)"

        self.checks.append(CheckResult(
            name="Available Disk Space",
            status=status,
            message=message,
            details=details
        ))

    def _check_backup_path(self, plan: Dict[str, Any]) -> None:
        """Verify backup path is accessible and writable"""
        backup_path = plan.get('backup_drive', 'H:')

        try:
            backup_full = backup_path + '\\' if not backup_path.endswith('\\') else backup_path

            if not os.path.exists(backup_full):
                self.checks.append(CheckResult(
                    name="Backup Path Accessibility",
                    status=CheckStatus.FAILED.value,
                    message=f"Backup path {backup_path} not found or not accessible"
                ))
                return

            if not os.access(backup_full, os.W_OK):
                self.checks.append(CheckResult(
                    name="Backup Path Accessibility",
                    status=CheckStatus.FAILED.value,
                    message=f"Backup path {backup_path} is not writable"
                ))
                return

            # Check if path has subdirectories
            try:
                items = os.listdir(backup_full)
                details = {
                    'path': backup_path,
                    'accessible': True,
                    'writable': True,
                    'item_count': len(items)
                }
            except:
                details = {
                    'path': backup_path,
                    'accessible': True,
                    'writable': True
                }

            self.checks.append(CheckResult(
                name="Backup Path Accessibility",
                status=CheckStatus.PASSED.value,
                message=f"Backup path {backup_path} is accessible and writable",
                details=details
            ))
        except Exception as e:
            self.checks.append(CheckResult(
                name="Backup Path Accessibility",
                status=CheckStatus.FAILED.value,
                message=f"Error checking backup path: {str(e)}"
            ))

    def _check_target_drives_online(self, plan: Dict[str, Any]) -> None:
        """Verify all target drives are online and accessible"""
        moves = plan.get('moves', [])
        drives = set()

        for move in moves:
            dest = move.get('destination', '')
            if ':' in dest:
                drive = dest.split(':')[0] + ':'
                drives.add(drive)

        all_online = True
        details = {}

        for drive in drives:
            try:
                drive_path = drive + '\\' if not drive.endswith('\\') else drive
                if os.path.exists(drive_path):
                    details[drive] = {'online': True, 'accessible': True}
                else:
                    all_online = False
                    details[drive] = {'online': False, 'accessible': False}
            except Exception as e:
                all_online = False
                details[drive] = {'online': False, 'error': str(e)}

        status = CheckStatus.PASSED.value if all_online else CheckStatus.FAILED.value
        message = f"All {len(drives)} target drive(s) are online" if all_online \
            else "One or more target drives are offline"

        self.checks.append(CheckResult(
            name="Target Drives Online",
            status=status,
            message=message,
            details=details
        ))

    def _check_running_processes(self, plan: Dict[str, Any]) -> None:
        """Detect running processes that might lock files"""
        potentially_blocking = [
            'explorer.exe',
            'Windows Search',
            'Antimalware Service Executable',
            'Backup',
            'OneDrive',
            'Sync',
            'iCloud'
        ]

        blocking_processes = []

        try:
            for proc in psutil.process_iter(['name']):
                try:
                    proc_name = proc.name()
                    for blocking in potentially_blocking:
                        if blocking.lower() in proc_name.lower():
                            blocking_processes.append(proc_name)
                            break
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
        except Exception as e:
            logger.warning(f"Error checking processes: {e}")

        status = CheckStatus.WARNING.value if blocking_processes else CheckStatus.PASSED.value
        message = f"Found {len(blocking_processes)} potentially blocking process(es)" \
            if blocking_processes else "No blocking processes detected"

        self.checks.append(CheckResult(
            name="Running Process Check",
            status=status,
            message=message,
            details={'processes': blocking_processes} if blocking_processes else {}
        ))

    def _estimate_operation_duration(self, plan: Dict[str, Any]) -> None:
        """Estimate total operation duration"""
        total_size = plan.get('total_size_bytes', 0)

        # Assume 100 MB/s average (typical SSD speed)
        average_speed_mb_s = 100

        total_size_mb = total_size / (1024 * 1024)
        duration_seconds = (total_size_mb / average_speed_mb_s) if average_speed_mb_s > 0 else 0
        duration_hours = duration_seconds / 3600
        duration_minutes = (duration_hours % 1) * 60

        status = CheckStatus.PASSED.value if duration_hours <= 8 else CheckStatus.WARNING.value
        message = f"Estimated operation duration: {int(duration_hours)}h {int(duration_minutes)}m"

        if duration_hours > 8:
            message += " (longer than 8 hours - consider breaking into smaller batches)"
            status = CheckStatus.WARNING.value

        self.checks.append(CheckResult(
            name="Operation Duration Estimate",
            status=status,
            message=message,
            details={
                'total_size_mb': round(total_size_mb, 2),
                'estimated_speed_mb_s': average_speed_mb_s,
                'duration_hours': round(duration_hours, 2),
                'duration_minutes': round(duration_minutes, 0)
            }
        ))

    def _check_system_resources(self) -> None:
        """Check available system memory and CPU"""
        try:
            memory = psutil.virtual_memory()
            cpu_percent = psutil.cpu_percent(interval=0.5)

            memory_available_gb = memory.available / (1024 ** 3)
            memory_used_pct = memory.percent

            status = CheckStatus.PASSED.value
            message = f"System resources adequate (Memory: {memory_used_pct}% used, CPU: {cpu_percent}% used)"

            if memory_available_gb < 1:
                status = CheckStatus.WARNING.value
                message = f"Low available memory: {memory_available_gb:.2f}GB available"

            if cpu_percent > 80:
                status = CheckStatus.WARNING.value
                message += " - High CPU usage detected"

            self.checks.append(CheckResult(
                name="System Resources",
                status=status,
                message=message,
                details={
                    'memory_used_percent': memory_used_pct,
                    'memory_available_gb': round(memory_available_gb, 2),
                    'cpu_percent': cpu_percent
                }
            ))
        except Exception as e:
            self.checks.append(CheckResult(
                name="System Resources",
                status=CheckStatus.WARNING.value,
                message=f"Could not check system resources: {str(e)}"
            ))

    def _check_antivirus_interference(self) -> None:
        """Check if antivirus software might interfere"""
        # This is a simple check - in production, you'd want more sophisticated detection
        potential_av = [
            'MSEssentials.exe',
            'windefend.exe',
            'McShield.exe',
            'avgwdsvc.exe',
            'Norton',
            'Trend Micro'
        ]

        av_found = []

        try:
            for proc in psutil.process_iter(['name']):
                try:
                    proc_name = proc.name()
                    for av in potential_av:
                        if av.lower() in proc_name.lower():
                            av_found.append(proc_name)
                            break
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
        except Exception as e:
            logger.warning(f"Error checking AV: {e}")

        status = CheckStatus.PASSED.value if not av_found else CheckStatus.WARNING.value
        message = f"Antivirus software detected: {', '.join(av_found)}" if av_found \
            else "No antivirus interference expected"

        if av_found:
            message += " - consider temporarily disabling real-time scanning"

        self.checks.append(CheckResult(
            name="Antivirus Interference Check",
            status=status,
            message=message,
            details={'av_processes': av_found} if av_found else {}
        ))

    def _generate_report(self) -> Dict[str, Any]:
        """Generate pre-flight report"""
        passed = sum(1 for c in self.checks if c.status == CheckStatus.PASSED.value)
        warnings = sum(1 for c in self.checks if c.status == CheckStatus.WARNING.value)
        failed = sum(1 for c in self.checks if c.status == CheckStatus.FAILED.value)

        overall_status = CheckStatus.FAILED.value if failed > 0 \
            else CheckStatus.WARNING.value if warnings > 0 \
            else CheckStatus.PASSED.value

        return {
            'timestamp': datetime.now().isoformat(),
            'overall_status': overall_status,
            'summary': {
                'total_checks': len(self.checks),
                'passed': passed,
                'warnings': warnings,
                'failed': failed
            },
            'checks': [check.to_dict() for check in self.checks],
            'can_proceed': overall_status != CheckStatus.FAILED.value,
            'recommendations': self._generate_recommendations()
        }

    def _generate_recommendations(self) -> List[str]:
        """Generate recommendations based on check results"""
        recommendations = []

        for check in self.checks:
            if check.status == CheckStatus.WARNING.value:
                if 'Disk Space' in check.name:
                    recommendations.append("Free up at least 10GB on system drives before proceeding")
                elif 'Running Process' in check.name:
                    recommendations.append("Close blocking applications (especially Explorer and sync services)")
                elif 'Duration' in check.name:
                    recommendations.append("Consider breaking large operations into smaller batches")
                elif 'Memory' in check.name:
                    recommendations.append("Close unnecessary applications to free up memory")
                elif 'Antivirus' in check.name:
                    recommendations.append("Temporarily disable real-time scanning for faster operation")

            elif check.status == CheckStatus.FAILED.value:
                if 'Backup' in check.name:
                    recommendations.append("Verify backup drive is connected and accessible")
                elif 'Drives' in check.name:
                    recommendations.append("Ensure all target drives are connected and online")
                elif 'Space' in check.name:
                    recommendations.append("Free up disk space before proceeding")

        if not recommendations:
            recommendations.append("System ready for optimization")

        return recommendations


def create_example_checklist_plan() -> Dict[str, Any]:
    """Create an example plan for checklist testing"""
    return {
        'backup_drive': 'H:',
        'total_size_bytes': 10 * 1024 * 1024 * 1024,  # 10GB
        'moves': [
            {'source': 'C:\\Users\\Test\\Downloads', 'destination': 'D:\\Downloads'},
            {'source': 'C:\\Users\\Test\\Documents', 'destination': 'D:\\Documents'}
        ]
    }


if __name__ == '__main__':
    # Test the pre-flight checks
    checklist = PreFlightChecklist()
    plan = create_example_checklist_plan()

    report = checklist.run_all_checks(plan)

    print("Pre-Flight Checklist Report:")
    print(json.dumps(report, indent=2))
