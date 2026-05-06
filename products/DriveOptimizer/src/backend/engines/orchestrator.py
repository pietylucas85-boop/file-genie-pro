"""
FileGenie Orchestrator - Bridges File Genie analysis engines with Express.js API
"""

import json
import time
from typing import Dict, List, Any
from analyze_drives import analyze_all_drives, DRIVES_CONFIG
from generate_cleanup_plan import generate_cleanup_plan, validate_plan

class FileGenieOrchestrator:
    """
    Orchestrates the entire file optimization workflow.
    """

    def __init__(self):
        self.sessions = {}  # Store session state
        self.drives = DRIVES_CONFIG

    def analyze_all_drives(self, drives: List[str] = None) -> Dict[str, Any]:
        """
        Analyze all configured drives.

        Args:
            drives: Optional list of drive letters to analyze (default: configured drives)

        Returns:
        {
          "status": "completed",
          "timestamp": "2026-05-05T14:30:00",
          "drives": [
            {
              "letter": "C",
              "tier": "NVMe",
              "health": "OK",
              "used": 512000000000,
              "total": 1000000000000,
              "percentFull": 51.2,
              "duplicates": 45,
              "wastedSpace": 1073741824,
              "formattedUsed": "512.00 GB",
              "formattedTotal": "1000.00 GB",
              "formattedWasted": "1.00 GB"
            },
            ...
          ],
          "totalDuplicates": 150,
          "totalWastedSpace": 5368709120,
          "totalWastedSpaceFormatted": "5.00 GB",
          "projects": {}
        }
        """
        if drives is None:
            drives = self.drives

        try:
            analysis = analyze_all_drives(drives)
            analysis['status'] = 'completed'
            analysis['timestamp'] = time.strftime('%Y-%m-%dT%H:%M:%S')
            return analysis
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'timestamp': time.strftime('%Y-%m-%dT%H:%M:%S')
            }

    def generate_optimization_plan(self, analysis: Dict[str, Any], options: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Generate an optimization plan based on drive analysis.

        Args:
            analysis: Output from analyze_all_drives()
            options: Plan options {safety: 'high'|'medium'|'low', dryRun: bool}

        Returns:
        {
          "planId": "plan_uuid",
          "status": "generated",
          "analysis": {...},
          "moves": [...],
          "deletions": [...],
          "estimatedFreeSpace": 107374182400,
          "estimatedFreeSpaceFormatted": "100.00 GB",
          "estimatedTime": 3600,
          "estimatedTimeFormatted": "1 hour 0 minutes",
          "backupPath": "F:\\EVE_Backups\\20260505_143000",
          "safetyLevel": "high",
          "safetyWarnings": [...],
          "totalActions": 150,
          "validation": {
            "isValid": true,
            "canExecute": true,
            "hasBackup": true,
            "warnings": [],
            "errors": []
          }
        }
        """
        if options is None:
            options = {}

        try:
            safety_level = options.get('safety', 'high')
            plan = generate_cleanup_plan(analysis, safety_level=safety_level)
            validation = validate_plan(plan)

            return {
                'planId': f"plan_{int(time.time())}",
                'status': 'generated',
                'analysis': analysis,
                'moves': plan.get('moves', []),
                'deletions': plan.get('deletions', []),
                'estimatedFreeSpace': plan.get('estimatedFreeSpace', 0),
                'estimatedFreeSpaceFormatted': plan.get('estimatedFreeSpaceFormatted', '0 B'),
                'estimatedTime': plan.get('estimatedTime', 0),
                'estimatedTimeFormatted': plan.get('estimatedTimeFormatted', '0 seconds'),
                'backupPath': plan.get('backupPath'),
                'safetyLevel': plan.get('safetyLevel'),
                'safetyWarnings': plan.get('safetyWarnings', []),
                'totalActions': plan.get('totalActions', 0),
                'validation': validation,
                'timestamp': time.strftime('%Y-%m-%dT%H:%M:%S')
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'timestamp': time.strftime('%Y-%m-%dT%H:%M:%S')
            }

    def validate_plan(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate a cleanup plan for safety and feasibility.

        Returns:
        {
          "planId": "plan_uuid",
          "isValid": true,
          "canExecute": true,
          "hasBackup": true,
          "warnings": [...],
          "errors": [],
          "timestamp": "2026-05-05T14:30:00"
        }
        """
        try:
            validation = validate_plan(plan)
            return {
                'planId': plan.get('planId'),
                'isValid': validation['isValid'],
                'canExecute': validation['canExecute'],
                'hasBackup': validation['hasBackup'],
                'warnings': validation['warnings'],
                'errors': validation['errors'],
                'timestamp': time.strftime('%Y-%m-%dT%H:%M:%S')
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'timestamp': time.strftime('%Y-%m-%dT%H:%M:%S')
            }

    def estimate_completion_time(self, plan: Dict[str, Any]) -> int:
        """
        Estimate the completion time for a plan in seconds.

        Returns: Integer seconds
        """
        return plan.get('estimatedTime', 0)

    def get_safety_summary(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get a safety summary for a plan.

        Returns:
        {
          "safetyLevel": "high",
          "isValid": true,
          "canExecute": true,
          "hasBackup": true,
          "warnings": [...],
          "errors": [],
          "riskFactors": [...],
          "recommendations": [...]
        }
        """
        validation = plan.get('validation', {})
        risk_factors = []
        recommendations = []

        # Analyze risk factors
        if plan.get('totalActions', 0) > 1000:
            risk_factors.append("Large number of actions - may take extended time")
            recommendations.append("Consider breaking into smaller batches")

        if plan.get('estimatedTime', 0) > 86400:
            risk_factors.append("Estimated time exceeds 24 hours")
            recommendations.append("Schedule execution during low-usage period")

        if len(validation.get('errors', [])) > 0:
            risk_factors.append(f"{len(validation['errors'])} validation errors detected")
            recommendations.append("Address validation errors before execution")

        if not validation.get('hasBackup', False):
            risk_factors.append("No backup location configured")
            recommendations.append("Create backup before executing plan")

        return {
            'safetyLevel': plan.get('safetyLevel', 'unknown'),
            'isValid': validation.get('isValid', False),
            'canExecute': validation.get('canExecute', False),
            'hasBackup': validation.get('hasBackup', False),
            'warnings': plan.get('safetyWarnings', []),
            'errors': validation.get('errors', []),
            'riskFactors': risk_factors,
            'recommendations': recommendations,
            'timestamp': time.strftime('%Y-%m-%dT%H:%M:%S')
        }

    def create_session(self, session_id: str, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Store session state."""
        self.sessions[session_id] = {
            'sessionId': session_id,
            'analysis': analysis,
            'plan': None,
            'executionId': None,
            'status': 'initialized',
            'createdAt': time.strftime('%Y-%m-%dT%H:%M:%S')
        }
        return self.sessions[session_id]

    def get_session(self, session_id: str) -> Dict[str, Any]:
        """Retrieve session state."""
        return self.sessions.get(session_id)

    def update_session(self, session_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update session state."""
        if session_id in self.sessions:
            self.sessions[session_id].update(updates)
            self.sessions[session_id]['updatedAt'] = time.strftime('%Y-%m-%dT%H:%M:%S')
        return self.sessions.get(session_id)
