"""
Director agent for EVE Nexus.
Routes voice commands to appropriate department factories using deterministic state machine.
"""

import json
import uuid
from datetime import datetime
from typing import Optional, Dict, Any
from pathlib import Path

from .state_machine import StateMachine, Task, State


class Director:
    """
    Director orchestrates task routing through EVE Nexus.
    Deterministic routing using state machines, not LLM-based.
    """

    def __init__(self, departments_config_path: str = "../departments.json"):
        self.state_machine = StateMachine()
        self.departments = self._load_departments(departments_config_path)
        self.routing_keywords = self.departments.get("routing_rules", {}).get("keywords", {})
        self.default_department = self.departments.get("routing_rules", {}).get("default_department", "engineering")

    def _load_departments(self, config_path: str) -> Dict[str, Any]:
        """Load department configuration."""
        path = Path(config_path)
        if path.exists():
            with open(path, 'r') as f:
                return json.load(f)
        return {"departments": {}, "routing_rules": {}}

    def route_command(self, voice_command: str) -> Task:
        """
        Route a voice command to the appropriate department.
        Returns a Task that has been processed through the state machine.
        """
        # Create task
        task = Task(
            task_id=str(uuid.uuid4()),
            voice_command=voice_command,
            timeout_seconds=120
        )

        # Transition to ROUTING state
        self.state_machine.step(task)
        assert task.state == State.ROUTING, f"Expected ROUTING state, got {task.state}"

        # Determine target department using keyword matching
        target_dept = self._match_department(voice_command)
        task.target_department = target_dept

        # Check if we found a department
        if task.target_department is None:
            self.state_machine.step(task)  # Transitions to FAILED
            return task

        # Transition to EXECUTING
        self.state_machine.step(task)
        assert task.state == State.EXECUTING, f"Expected EXECUTING state, got {task.state}"

        return task

    def _match_department(self, voice_command: str) -> Optional[str]:
        """
        Deterministically match voice command to department using keyword rules.
        Not LLM-based.
        """
        command_lower = voice_command.lower()

        # Check keywords for each department
        for dept, keywords in self.routing_keywords.items():
            for keyword in keywords:
                if keyword.lower() in command_lower:
                    return dept

        # Default to engineering if no match
        return self.default_department

    def get_department_agents(self, department: str) -> list[str]:
        """Get list of agents for a department."""
        dept_config = self.departments.get("departments", {}).get(department, {})
        return dept_config.get("agents", [])

    def get_department_timeout(self, department: str) -> int:
        """Get timeout for a department."""
        dept_config = self.departments.get("departments", {}).get(department, {})
        return dept_config.get("timeout_seconds", 120)

    def is_gating_layer(self, department: str) -> bool:
        """Check if department is a gating layer (QA)."""
        dept_config = self.departments.get("departments", {}).get(department, {})
        return dept_config.get("is_gating_layer", False)

    def validate_task_result(self, task: Task) -> bool:
        """
        Validate task result schema (simplified).
        In production, would validate against strict JSON schema.
        """
        if not task.result:
            return False
        if "status" not in task.result:
            return False
        if "output" not in task.result:
            return False
        return True

    def process_complete(self, task: Task) -> Task:
        """Mark task as complete and transition to COMPLETE state."""
        self.state_machine.step(task)  # Validates → QA_CHECKING
        self.state_machine.step(task)  # QA_CHECKING → COMPLETE

        return task

    def process_failed(self, task: Task, error: str) -> Task:
        """Mark task as failed."""
        task.error = error
        task.state = State.FAILED
        task.completed_at = datetime.now()
        return task

    def escalate(self, task: Task, reason: str) -> Task:
        """Escalate task to human review."""
        task.error = reason
        task.state = State.ESCALATED
        task.completed_at = datetime.now()
        return task

    def export_task_trace(self, task: Task) -> str:
        """Export complete task trace for observability."""
        return self.state_machine.export_task_as_json(task)

    def list_departments(self) -> Dict[str, str]:
        """List all available departments with descriptions."""
        depts = {}
        for name, config in self.departments.get("departments", {}).items():
            depts[name] = config.get("description", "")
        return depts
