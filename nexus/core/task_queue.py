"""
Task queue for EVE Nexus.
Manages task execution for multiple users with priority and scheduling.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum
from pathlib import Path
import json
import uuid


class QueuePriority(Enum):
    """Task priority levels."""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4


@dataclass
class QueuedTask:
    """A task in the user queue."""
    task_id: str
    user_id: str
    voice_command: str
    workflow_id: Optional[str] = None
    priority: QueuePriority = QueuePriority.NORMAL
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    status: str = "queued"  # queued, executing, complete, failed
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    execution_time_seconds: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "task_id": self.task_id,
            "user_id": self.user_id,
            "voice_command": self.voice_command,
            "workflow_id": self.workflow_id,
            "priority": self.priority.name,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "status": self.status,
            "result": self.result,
            "error": self.error,
            "execution_time_seconds": self.execution_time_seconds
        }


class TaskQueue:
    """Manages task queuing for multiple users."""

    def __init__(self, queue_dir: str = "./task_queue"):
        self.queue_dir = Path(queue_dir)
        self.queue_dir.mkdir(exist_ok=True)

        # In-memory queues
        self.queues: Dict[str, List[QueuedTask]] = {}  # user_id -> list of tasks
        self.all_tasks: Dict[str, QueuedTask] = {}  # task_id -> task
        self.user_history: Dict[str, List[str]] = {}  # user_id -> task_ids

        self._load_queue_from_disk()

    def enqueue_task(
        self,
        user_id: str,
        voice_command: str,
        workflow_id: Optional[str] = None,
        priority: QueuePriority = QueuePriority.NORMAL
    ) -> QueuedTask:
        """Add a task to a user's queue."""
        task_id = f"task-{str(uuid.uuid4())[:8]}"
        task = QueuedTask(
            task_id=task_id,
            user_id=user_id,
            voice_command=voice_command,
            workflow_id=workflow_id,
            priority=priority
        )

        # Add to all_tasks
        self.all_tasks[task_id] = task

        # Add to user queue
        if user_id not in self.queues:
            self.queues[user_id] = []
            self.user_history[user_id] = []

        self.queues[user_id].append(task)
        self.user_history[user_id].append(task_id)

        # Sort by priority (higher priority first)
        self.queues[user_id].sort(
            key=lambda t: (datetime.fromisoformat(t.created_at), -t.priority.value)
        )

        self._save_queue_to_disk()
        return task

    def dequeue_task(self, user_id: str) -> Optional[QueuedTask]:
        """Get the next task for a user."""
        if user_id not in self.queues or len(self.queues[user_id]) == 0:
            return None

        # Get first queued task
        for task in self.queues[user_id]:
            if task.status == "queued":
                return task

        return None

    def start_task(self, task_id: str) -> bool:
        """Mark a task as started."""
        if task_id in self.all_tasks:
            task = self.all_tasks[task_id]
            task.status = "executing"
            task.started_at = datetime.now().isoformat()
            self._save_queue_to_disk()
            return True
        return False

    def complete_task(
        self,
        task_id: str,
        result: Dict[str, Any],
        execution_time_seconds: float
    ) -> bool:
        """Mark a task as completed."""
        if task_id in self.all_tasks:
            task = self.all_tasks[task_id]
            task.status = "complete"
            task.completed_at = datetime.now().isoformat()
            task.result = result
            task.execution_time_seconds = execution_time_seconds
            self._save_queue_to_disk()
            return True
        return False

    def fail_task(self, task_id: str, error: str) -> bool:
        """Mark a task as failed."""
        if task_id in self.all_tasks:
            task = self.all_tasks[task_id]
            task.status = "failed"
            task.completed_at = datetime.now().isoformat()
            task.error = error
            self._save_queue_to_disk()
            return True
        return False

    def get_user_queue(self, user_id: str) -> List[QueuedTask]:
        """Get all tasks in a user's queue."""
        return self.queues.get(user_id, [])

    def get_user_history(self, user_id: str) -> List[QueuedTask]:
        """Get task history for a user."""
        task_ids = self.user_history.get(user_id, [])
        return [self.all_tasks[task_id] for task_id in task_ids if task_id in self.all_tasks]

    def get_task(self, task_id: str) -> Optional[QueuedTask]:
        """Get a task by ID."""
        return self.all_tasks.get(task_id)

    def get_queue_stats(self, user_id: str) -> Dict[str, Any]:
        """Get statistics for a user's queue."""
        tasks = self.get_user_queue(user_id)
        history = self.get_user_history(user_id)

        queued = sum(1 for t in tasks if t.status == "queued")
        executing = sum(1 for t in tasks if t.status == "executing")
        completed = sum(1 for t in history if t.status == "complete")
        failed = sum(1 for t in history if t.status == "failed")
        total_time = sum(t.execution_time_seconds for t in history if t.status == "complete")

        return {
            "user_id": user_id,
            "queued_count": queued,
            "executing_count": executing,
            "completed_count": completed,
            "failed_count": failed,
            "total_tasks": len(history),
            "total_execution_time": total_time
        }

    def get_all_queues_stats(self) -> Dict[str, Dict[str, Any]]:
        """Get statistics for all user queues."""
        stats = {}
        for user_id in self.queues.keys():
            stats[user_id] = self.get_queue_stats(user_id)
        return stats

    def _save_queue_to_disk(self):
        """Save queue to disk."""
        # Save all tasks
        for task_id, task in self.all_tasks.items():
            task_file = self.queue_dir / f"{task_id}.json"
            with open(task_file, 'w') as f:
                json.dump(task.to_dict(), f, indent=2)

        # Save queue index
        queue_index = {
            "queues": {
                user_id: [t.task_id for t in tasks]
                for user_id, tasks in self.queues.items()
            },
            "user_history": self.user_history,
            "updated_at": datetime.now().isoformat()
        }
        index_file = self.queue_dir / "index.json"
        with open(index_file, 'w') as f:
            json.dump(queue_index, f, indent=2)

    def _load_queue_from_disk(self):
        """Load queue from disk."""
        # Load index
        index_file = self.queue_dir / "index.json"
        if index_file.exists():
            try:
                with open(index_file, 'r') as f:
                    index = json.load(f)
                    self.user_history = index.get("user_history", {})
            except Exception as e:
                pass

        # Load task files
        for task_file in self.queue_dir.glob("*.json"):
            if task_file.name != "index.json":
                try:
                    with open(task_file, 'r') as f:
                        data = json.load(f)
                        task = QueuedTask(
                            task_id=data["task_id"],
                            user_id=data["user_id"],
                            voice_command=data["voice_command"],
                            workflow_id=data.get("workflow_id"),
                            priority=QueuePriority[data.get("priority", "NORMAL")],
                            created_at=data["created_at"],
                            started_at=data.get("started_at"),
                            completed_at=data.get("completed_at"),
                            status=data["status"],
                            result=data.get("result"),
                            error=data.get("error"),
                            execution_time_seconds=data.get("execution_time_seconds", 0.0)
                        )
                        self.all_tasks[task.task_id] = task

                        # Rebuild user queues
                        if task.user_id not in self.queues:
                            self.queues[task.user_id] = []
                        self.queues[task.user_id].append(task)

                except Exception as e:
                    pass

        # Sort queues by priority
        for user_id in self.queues:
            self.queues[user_id].sort(
                key=lambda t: (datetime.fromisoformat(t.created_at), -t.priority.value)
            )
