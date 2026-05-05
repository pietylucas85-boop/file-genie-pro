"""
Escalation handler for EVE Nexus.
Manages timeouts, cost budgets, and human escalation.
Prevents agent thrashing and infinite loops.
"""

from datetime import datetime
from typing import Callable, Optional
from enum import Enum
import json

from .state_machine import Task, State


class EscalationReason(Enum):
    """Reasons for escalation."""
    TIMEOUT = "timeout"
    COST_EXCEEDED = "cost_exceeded"
    MAX_ITERATIONS = "max_iterations"
    DEADLOCK = "deadlock"
    USER_REQUEST = "user_request"
    QUALITY_GATE_FAILURE = "quality_gate_failure"


class EscalationHandler:
    """
    Handles task escalation to human review.
    Prevents infinite loops and resource exhaustion.
    """

    def __init__(self):
        self.escalated_tasks = []
        self.escalation_callbacks: list[Callable[[Task, EscalationReason], None]] = []

    def check_task_health(self, task: Task) -> Optional[EscalationReason]:
        """
        Check if a task needs escalation.
        Returns escalation reason if escalation needed, None otherwise.
        """
        # Check timeout
        if task.is_timed_out():
            return EscalationReason.TIMEOUT

        # Check cost budget
        if task.is_over_budget():
            return EscalationReason.COST_EXCEEDED

        # Check max iterations
        if not task.can_iterate():
            return EscalationReason.MAX_ITERATIONS

        return None

    def escalate(
        self,
        task: Task,
        reason: EscalationReason,
        human_message: str = ""
    ) -> Task:
        """
        Escalate a task to human review.
        Returns updated task with ESCALATED state.
        """
        task.state = State.ESCALATED
        task.completed_at = datetime.now()

        escalation_record = {
            "task_id": task.task_id,
            "reason": reason.value,
            "timestamp": datetime.now().isoformat(),
            "elapsed_seconds": task.elapsed_seconds(),
            "iterations": task.iteration_count,
            "cost_spent": task.cost_spent,
            "voice_command": task.voice_command,
            "target_department": task.target_department,
            "human_message": human_message
        }

        self.escalated_tasks.append(escalation_record)

        # Trigger callbacks
        for callback in self.escalation_callbacks:
            try:
                callback(task, reason)
            except Exception as e:
                print(f"Error in escalation callback: {e}")

        return task

    def register_callback(self, callback: Callable[[Task, EscalationReason], None]):
        """Register a callback to be called on escalation."""
        self.escalation_callbacks.append(callback)

    def get_escalated_tasks(self) -> list[dict]:
        """Get all escalated tasks."""
        return self.escalated_tasks

    def get_escalation_stats(self) -> dict:
        """Get escalation statistics."""
        if not self.escalated_tasks:
            return {
                "total_escalations": 0,
                "by_reason": {},
                "average_time_to_escalation": 0
            }

        reason_counts = {}
        total_time = 0

        for record in self.escalated_tasks:
            reason = record["reason"]
            reason_counts[reason] = reason_counts.get(reason, 0) + 1
            total_time += record.get("elapsed_seconds", 0)

        return {
            "total_escalations": len(self.escalated_tasks),
            "by_reason": reason_counts,
            "average_time_to_escalation": total_time / len(self.escalated_tasks) if self.escalated_tasks else 0
        }

    def export_escalations_as_json(self) -> str:
        """Export all escalations as JSON for analysis."""
        return json.dumps(self.escalated_tasks, indent=2)


class TimeoutPolicy:
    """Defines timeout behavior for different task types."""

    STRICT = 60  # 1 minute - for simple routing tasks
    NORMAL = 120  # 2 minutes - for standard tasks
    GENEROUS = 300  # 5 minutes - for complex operations like code generation

    @staticmethod
    def get_policy_for_department(department: str) -> int:
        """Get timeout policy for a department."""
        policies = {
            "hr": TimeoutPolicy.NORMAL,
            "sales": TimeoutPolicy.NORMAL,
            "engineering": TimeoutPolicy.GENEROUS,
            "finance": TimeoutPolicy.NORMAL,
            "qa": TimeoutPolicy.GENEROUS
        }
        return policies.get(department, TimeoutPolicy.NORMAL)


class BudgetPolicy:
    """Defines cost budget for different task types."""

    MINIMAL = 0.10  # $0.10 - simple lookups
    STANDARD = 1.00  # $1.00 - standard tasks
    COMPLEX = 5.00  # $5.00 - complex reasoning/generation
    PREMIUM = 10.00  # $10.00 - multi-step orchestration

    @staticmethod
    def get_budget_for_department(department: str) -> float:
        """Get cost budget for a department."""
        budgets = {
            "hr": BudgetPolicy.STANDARD,
            "sales": BudgetPolicy.COMPLEX,
            "engineering": BudgetPolicy.COMPLEX,
            "finance": BudgetPolicy.COMPLEX,
            "qa": BudgetPolicy.STANDARD
        }
        return budgets.get(department, BudgetPolicy.STANDARD)

    @staticmethod
    def get_model_for_task(task_complexity: str) -> str:
        """Route to appropriate model based on complexity."""
        routing = {
            "simple": "haiku",  # Cheap, fast
            "standard": "sonnet",  # Balanced
            "complex": "opus"  # Most capable
        }
        return routing.get(task_complexity, "sonnet")
