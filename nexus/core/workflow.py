"""
Workflow engine for EVE Nexus.
Supports task chaining, dependencies, and complex multi-step execution.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Any
from datetime import datetime
from enum import Enum
import json
from pathlib import Path


class TaskStatus(Enum):
    """Task execution status."""
    PENDING = "pending"
    READY = "ready"
    EXECUTING = "executing"
    COMPLETE = "complete"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class WorkflowTask:
    """A single task in a workflow."""
    task_id: str
    command: str
    department: str
    depends_on: List[str] = field(default_factory=list)
    timeout_seconds: int = 120
    cost_budget: float = 1.0
    retry_count: int = 0
    max_retries: int = 3

    status: TaskStatus = TaskStatus.PENDING
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "task_id": self.task_id,
            "command": self.command,
            "department": self.department,
            "depends_on": self.depends_on,
            "timeout_seconds": self.timeout_seconds,
            "cost_budget": self.cost_budget,
            "retry_count": self.retry_count,
            "max_retries": self.max_retries,
            "status": self.status.value,
            "result": self.result,
            "error": self.error,
            "started_at": self.started_at,
            "completed_at": self.completed_at
        }


@dataclass
class Workflow:
    """A workflow of dependent tasks."""
    workflow_id: str
    name: str
    description: str
    tasks: Dict[str, WorkflowTask] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    status: str = "pending"
    total_cost: float = 0.0

    def add_task(self, task: WorkflowTask):
        """Add a task to the workflow."""
        self.tasks[task.task_id] = task

    def get_ready_tasks(self) -> List[WorkflowTask]:
        """Get all tasks that are ready to execute."""
        ready = []
        for task in self.tasks.values():
            if task.status == TaskStatus.PENDING:
                # Check if all dependencies are complete
                all_deps_complete = all(
                    self.tasks[dep_id].status == TaskStatus.COMPLETE
                    for dep_id in task.depends_on
                )
                if all_deps_complete:
                    ready.append(task)
        return ready

    def get_execution_order(self) -> List[List[str]]:
        """Get execution order as layers (tasks that can run in parallel)."""
        executed = set()
        order = []

        while len(executed) < len(self.tasks):
            layer = []
            for task_id, task in self.tasks.items():
                if task_id not in executed:
                    # Check if all deps are executed
                    all_deps_executed = all(
                        dep_id in executed for dep_id in task.depends_on
                    )
                    if all_deps_executed:
                        layer.append(task_id)

            if not layer:
                break  # Circular dependency

            order.append(layer)
            executed.update(layer)

        return order

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "workflow_id": self.workflow_id,
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "status": self.status,
            "total_cost": self.total_cost,
            "tasks": {
                task_id: task.to_dict()
                for task_id, task in self.tasks.items()
            }
        }


class WorkflowOrchestrator:
    """Orchestrates workflow execution."""

    def __init__(self, workflows_dir: str = "./workflows"):
        self.workflows_dir = Path(workflows_dir)
        self.workflows_dir.mkdir(exist_ok=True)
        self.workflows: Dict[str, Workflow] = {}
        self._load_workflows_from_disk()

    def create_workflow(self, workflow_id: str, name: str, description: str) -> Workflow:
        """Create a new workflow."""
        workflow = Workflow(
            workflow_id=workflow_id,
            name=name,
            description=description
        )
        self.workflows[workflow_id] = workflow
        return workflow

    def get_workflow(self, workflow_id: str) -> Optional[Workflow]:
        """Get a workflow by ID."""
        return self.workflows.get(workflow_id)

    def add_task_to_workflow(self, workflow_id: str, task: WorkflowTask):
        """Add a task to a workflow."""
        workflow = self.get_workflow(workflow_id)
        if workflow:
            workflow.add_task(task)

    def validate_workflow(self, workflow_id: str) -> tuple[bool, List[str]]:
        """Validate a workflow for circular dependencies and missing dependencies."""
        workflow = self.get_workflow(workflow_id)
        if not workflow:
            return False, ["Workflow not found"]

        errors = []

        # Check for missing dependencies
        for task_id, task in workflow.tasks.items():
            for dep_id in task.depends_on:
                if dep_id not in workflow.tasks:
                    errors.append(f"Task {task_id} depends on non-existent task {dep_id}")

        # Check for circular dependencies
        execution_order = workflow.get_execution_order()
        if len(execution_order) > 0 and sum(len(layer) for layer in execution_order) < len(workflow.tasks):
            errors.append("Workflow contains circular dependencies")

        return len(errors) == 0, errors

    def get_execution_plan(self, workflow_id: str) -> List[List[str]]:
        """Get the execution plan for a workflow."""
        workflow = self.get_workflow(workflow_id)
        if workflow:
            return workflow.get_execution_order()
        return []

    def save_workflow(self, workflow_id: str):
        """Save a workflow to disk."""
        workflow = self.get_workflow(workflow_id)
        if workflow:
            workflow_file = self.workflows_dir / f"{workflow_id}.json"
            with open(workflow_file, 'w') as f:
                json.dump(workflow.to_dict(), f, indent=2)

    def _load_workflows_from_disk(self):
        """Load workflows from disk."""
        for workflow_file in self.workflows_dir.glob("*.json"):
            try:
                with open(workflow_file, 'r') as f:
                    data = json.load(f)
                    workflow = Workflow(
                        workflow_id=data["workflow_id"],
                        name=data["name"],
                        description=data["description"],
                        created_at=data["created_at"],
                        started_at=data.get("started_at"),
                        completed_at=data.get("completed_at"),
                        status=data["status"],
                        total_cost=data["total_cost"]
                    )

                    for task_id, task_data in data.get("tasks", {}).items():
                        task = WorkflowTask(
                            task_id=task_data["task_id"],
                            command=task_data["command"],
                            department=task_data["department"],
                            depends_on=task_data.get("depends_on", []),
                            timeout_seconds=task_data.get("timeout_seconds", 120),
                            cost_budget=task_data.get("cost_budget", 1.0),
                            retry_count=task_data.get("retry_count", 0),
                            max_retries=task_data.get("max_retries", 3),
                            status=TaskStatus(task_data.get("status", "pending")),
                            result=task_data.get("result"),
                            error=task_data.get("error"),
                            started_at=task_data.get("started_at"),
                            completed_at=task_data.get("completed_at")
                        )
                        workflow.add_task(task)

                    self.workflows[workflow.workflow_id] = workflow
            except Exception as e:
                pass

    def list_workflows(self) -> List[str]:
        """List all workflow IDs."""
        return list(self.workflows.keys())

    def get_workflow_status(self, workflow_id: str) -> Dict[str, Any]:
        """Get status summary of a workflow."""
        workflow = self.get_workflow(workflow_id)
        if not workflow:
            return {}

        statuses = {}
        for status in TaskStatus:
            count = sum(1 for t in workflow.tasks.values() if t.status == status)
            statuses[status.value] = count

        return {
            "workflow_id": workflow_id,
            "name": workflow.name,
            "status": workflow.status,
            "total_tasks": len(workflow.tasks),
            "task_statuses": statuses,
            "total_cost": workflow.total_cost,
            "created_at": workflow.created_at,
            "started_at": workflow.started_at,
            "completed_at": workflow.completed_at
        }
