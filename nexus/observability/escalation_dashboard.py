"""
Human Escalation Dashboard for EVE Nexus.
Displays escalated tasks requiring human review and intervention.
"""

import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from pathlib import Path


@dataclass
class EscalatedTask:
    """Represents an escalated task requiring human attention."""
    task_id: str
    voice_command: str
    target_department: str
    escalation_reason: str
    timestamp: str
    elapsed_seconds: float
    iterations: int
    cost_spent: float
    error_message: str
    state_at_escalation: str
    recommended_action: str
    human_assigned_to: Optional[str] = None
    resolution: Optional[str] = None
    resolved_at: Optional[str] = None


class EscalationDashboard:
    """
    Dashboard for managing escalated tasks.
    Provides visibility into what needs human attention.
    """

    def __init__(self, dashboard_dir: str = "./escalations"):
        self.dashboard_dir = Path(dashboard_dir)
        self.dashboard_dir.mkdir(exist_ok=True)
        self.escalated_tasks: Dict[str, EscalatedTask] = {}
        self._load_escalations_from_disk()

    def add_escalation(
        self,
        task_id: str,
        voice_command: str,
        target_department: str,
        escalation_reason: str,
        elapsed_seconds: float,
        iterations: int,
        cost_spent: float,
        error_message: str,
        state_at_escalation: str
    ) -> EscalatedTask:
        """Add an escalated task to the dashboard."""
        recommended_action = self._get_recommended_action(escalation_reason, error_message)

        task = EscalatedTask(
            task_id=task_id,
            voice_command=voice_command,
            target_department=target_department,
            escalation_reason=escalation_reason,
            timestamp=datetime.now().isoformat(),
            elapsed_seconds=elapsed_seconds,
            iterations=iterations,
            cost_spent=cost_spent,
            error_message=error_message,
            state_at_escalation=state_at_escalation,
            recommended_action=recommended_action
        )

        self.escalated_tasks[task_id] = task
        self._save_task(task)
        return task

    def get_pending_escalations(self) -> List[EscalatedTask]:
        """Get all escalations not yet resolved."""
        return [
            task for task in self.escalated_tasks.values()
            if task.resolution is None
        ]

    def get_escalations_by_department(self, department: str) -> List[EscalatedTask]:
        """Get escalations for a specific department."""
        return [
            task for task in self.escalated_tasks.values()
            if task.target_department == department
        ]

    def get_escalations_by_reason(self, reason: str) -> List[EscalatedTask]:
        """Get escalations for a specific reason."""
        return [
            task for task in self.escalated_tasks.values()
            if task.escalation_reason == reason
        ]

    def resolve_escalation(
        self,
        task_id: str,
        resolution: str,
        assigned_to: str = None
    ) -> Optional[EscalatedTask]:
        """Mark an escalation as resolved."""
        if task_id not in self.escalated_tasks:
            return None

        task = self.escalated_tasks[task_id]
        task.resolution = resolution
        task.resolved_at = datetime.now().isoformat()
        task.human_assigned_to = assigned_to

        self._save_task(task)
        return task

    def get_dashboard_summary(self) -> Dict[str, Any]:
        """Get dashboard summary statistics."""
        pending = self.get_pending_escalations()
        resolved = [t for t in self.escalated_tasks.values() if t.resolution]

        pending_by_reason = {}
        for task in pending:
            reason = task.escalation_reason
            pending_by_reason[reason] = pending_by_reason.get(reason, 0) + 1

        pending_by_dept = {}
        for task in pending:
            dept = task.target_department
            pending_by_dept[dept] = pending_by_dept.get(dept, 0) + 1

        return {
            "total_escalations": len(self.escalated_tasks),
            "pending_count": len(pending),
            "resolved_count": len(resolved),
            "pending_by_reason": pending_by_reason,
            "pending_by_department": pending_by_dept,
            "average_time_to_escalation": (
                sum(t.elapsed_seconds for t in pending) / len(pending) if pending else 0
            ),
            "total_cost_of_escalations": sum(t.cost_spent for t in self.escalated_tasks.values())
        }

    def _get_recommended_action(self, reason: str, error: str) -> str:
        """Generate recommended action for escalation."""
        actions = {
            "timeout": "Retry with longer timeout or split into smaller tasks",
            "cost_exceeded": "Approve higher budget or optimize task complexity",
            "max_iterations": "Investigate why task requires so many iterations",
            "deadlock": "Review agent routing logic for circular dependencies",
            "quality_gate_failure": "Check output schema and retry after validation"
        }
        return actions.get(reason, f"Investigate error: {error}")

    def display_dashboard(self):
        """Display formatted dashboard."""
        print("\n" + "="*80)
        print("EVE NEXUS - HUMAN ESCALATION DASHBOARD")
        print("="*80)

        summary = self.get_dashboard_summary()

        print(f"\nSummary:")
        print(f"  Total Escalations: {summary['total_escalations']}")
        print(f"  Pending: {summary['pending_count']}")
        print(f"  Resolved: {summary['resolved_count']}")
        print(f"  Total Cost: ${summary['total_cost_of_escalations']:.2f}")
        print(f"  Avg Time to Escalation: {summary['average_time_to_escalation']:.1f}s")

        if summary['pending_by_reason']:
            print(f"\nPending by Reason:")
            for reason, count in summary['pending_by_reason'].items():
                print(f"  {reason}: {count}")

        if summary['pending_by_department']:
            print(f"\nPending by Department:")
            for dept, count in summary['pending_by_department'].items():
                print(f"  {dept}: {count}")

        pending = self.get_pending_escalations()
        if pending:
            print(f"\nPending Escalations ({len(pending)} tasks):")
            print("-"*80)
            for task in pending[:5]:  # Show first 5
                print(f"\n  Task ID: {task.task_id}")
                print(f"  Command: {task.voice_command}")
                print(f"  Department: {task.target_department}")
                print(f"  Reason: {task.escalation_reason}")
                print(f"  Error: {task.error_message}")
                print(f"  Recommended: {task.recommended_action}")
                print(f"  Time Elapsed: {task.elapsed_seconds:.1f}s")
                print(f"  Cost: ${task.cost_spent:.2f}")

            if len(pending) > 5:
                print(f"\n  ... and {len(pending) - 5} more")

    def export_dashboard_as_json(self) -> str:
        """Export dashboard as JSON."""
        return json.dumps({
            "summary": self.get_dashboard_summary(),
            "escalations": [
                {
                    "task_id": t.task_id,
                    "command": t.voice_command,
                    "department": t.target_department,
                    "reason": t.escalation_reason,
                    "timestamp": t.timestamp,
                    "elapsed_seconds": t.elapsed_seconds,
                    "cost": t.cost_spent,
                    "recommended_action": t.recommended_action,
                    "resolution": t.resolution
                }
                for t in self.escalated_tasks.values()
            ]
        }, indent=2)

    def _save_task(self, task: EscalatedTask):
        """Save task to disk."""
        task_file = self.dashboard_dir / f"{task.task_id}.json"
        with open(task_file, 'w') as f:
            json.dump({
                "task_id": task.task_id,
                "voice_command": task.voice_command,
                "target_department": task.target_department,
                "escalation_reason": task.escalation_reason,
                "timestamp": task.timestamp,
                "elapsed_seconds": task.elapsed_seconds,
                "iterations": task.iterations,
                "cost_spent": task.cost_spent,
                "error_message": task.error_message,
                "state_at_escalation": task.state_at_escalation,
                "recommended_action": task.recommended_action,
                "human_assigned_to": task.human_assigned_to,
                "resolution": task.resolution,
                "resolved_at": task.resolved_at
            }, f, indent=2)

    def _load_escalations_from_disk(self):
        """Load escalations from disk."""
        for task_file in self.dashboard_dir.glob("*.json"):
            try:
                with open(task_file, 'r') as f:
                    data = json.load(f)
                    task = EscalatedTask(
                        task_id=data["task_id"],
                        voice_command=data["voice_command"],
                        target_department=data["target_department"],
                        escalation_reason=data["escalation_reason"],
                        timestamp=data["timestamp"],
                        elapsed_seconds=data["elapsed_seconds"],
                        iterations=data["iterations"],
                        cost_spent=data["cost_spent"],
                        error_message=data["error_message"],
                        state_at_escalation=data["state_at_escalation"],
                        recommended_action=data["recommended_action"],
                        human_assigned_to=data.get("human_assigned_to"),
                        resolution=data.get("resolution"),
                        resolved_at=data.get("resolved_at")
                    )
                    self.escalated_tasks[task.task_id] = task
            except Exception as e:
                pass
