"""
Deterministic state machine for EVE Nexus routing.
Prevents deadlocks, thrashing, and non-deterministic behavior.
"""

from enum import Enum
from typing import Dict, Optional, Callable, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import json


class State(Enum):
    """States in the EVE Nexus routing pipeline."""
    IDLE = "idle"
    ROUTING = "routing"
    EXECUTING = "executing"
    VALIDATING = "validating"
    QA_CHECKING = "qa_checking"
    COMPLETE = "complete"
    FAILED = "failed"
    TIMEOUT = "timeout"
    ESCALATED = "escalated"


@dataclass
class Task:
    """Represents a task flowing through the state machine."""
    task_id: str
    voice_command: str
    source_department: Optional[str] = None
    target_department: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    timeout_seconds: int = 120
    state: State = State.IDLE
    result: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    iteration_count: int = 0
    max_iterations: int = 5
    cost_spent: float = 0.0
    cost_budget: float = 5.0

    def elapsed_seconds(self) -> float:
        """Calculate elapsed time since task creation."""
        return (datetime.now() - self.created_at).total_seconds()

    def is_timed_out(self) -> bool:
        """Check if task has exceeded timeout."""
        return self.elapsed_seconds() > self.timeout_seconds

    def is_over_budget(self) -> bool:
        """Check if task has exceeded cost budget."""
        return self.cost_spent > self.cost_budget

    def can_iterate(self) -> bool:
        """Check if task can iterate (not at max iterations)."""
        return self.iteration_count < self.max_iterations


class Transition:
    """Represents a state transition with guards and actions."""

    def __init__(
        self,
        from_state: State,
        to_state: State,
        guard: Optional[Callable[[Task], bool]] = None,
        action: Optional[Callable[[Task], None]] = None
    ):
        self.from_state = from_state
        self.to_state = to_state
        self.guard = guard or (lambda task: True)
        self.action = action or (lambda task: None)

    def can_transition(self, task: Task) -> bool:
        """Check if this transition is allowed given the task state."""
        if task.state != self.from_state:
            return False
        if task.is_timed_out():
            return False
        if task.is_over_budget():
            return False
        return self.guard(task)

    def execute(self, task: Task) -> None:
        """Execute the transition action."""
        self.action(task)
        task.state = self.to_state


class StateMachine:
    """Deterministic state machine for EVE Nexus task routing."""

    def __init__(self):
        self.transitions: Dict[State, list[Transition]] = {state: [] for state in State}
        self._setup_transitions()
        self.task_history: Dict[str, Task] = {}

    def _setup_transitions(self):
        """Define all valid state transitions (hard-coded, not LLM-based)."""

        # IDLE → ROUTING (when command received)
        self.add_transition(
            Transition(
                from_state=State.IDLE,
                to_state=State.ROUTING,
                action=lambda task: setattr(task, 'started_at', datetime.now())
            )
        )

        # ROUTING → EXECUTING (when department identified)
        self.add_transition(
            Transition(
                from_state=State.ROUTING,
                to_state=State.EXECUTING,
                guard=lambda task: task.target_department is not None
            )
        )

        # ROUTING → FAILED (if no department matched)
        self.add_transition(
            Transition(
                from_state=State.ROUTING,
                to_state=State.FAILED,
                guard=lambda task: task.target_department is None,
                action=lambda task: setattr(task, 'error', 'No department matched')
            )
        )

        # EXECUTING → VALIDATING (after factory completes)
        self.add_transition(
            Transition(
                from_state=State.EXECUTING,
                to_state=State.VALIDATING
            )
        )

        # VALIDATING → QA_CHECKING (validation passed)
        self.add_transition(
            Transition(
                from_state=State.VALIDATING,
                to_state=State.QA_CHECKING
            )
        )

        # VALIDATING → FAILED (validation failed)
        self.add_transition(
            Transition(
                from_state=State.VALIDATING,
                to_state=State.FAILED,
                action=lambda task: setattr(task, 'error', 'Validation failed')
            )
        )

        # QA_CHECKING → COMPLETE (QA passed)
        self.add_transition(
            Transition(
                from_state=State.QA_CHECKING,
                to_state=State.COMPLETE,
                action=lambda task: setattr(task, 'completed_at', datetime.now())
            )
        )

        # QA_CHECKING → FAILED (QA failed critical check)
        self.add_transition(
            Transition(
                from_state=State.QA_CHECKING,
                to_state=State.FAILED,
                action=lambda task: setattr(task, 'error', 'QA validation failed')
            )
        )

        # Any state → TIMEOUT (timeout exceeded)
        for state in State:
            if state != State.COMPLETE and state != State.FAILED and state != State.TIMEOUT:
                self.add_transition(
                    Transition(
                        from_state=state,
                        to_state=State.TIMEOUT,
                        guard=lambda task: task.is_timed_out(),
                        action=lambda task: setattr(task, 'error', f'Timeout after {task.timeout_seconds}s')
                    )
                )

        # Any state → ESCALATED (over budget or max iterations)
        for state in State:
            if state != State.COMPLETE and state != State.FAILED and state != State.ESCALATED:
                self.add_transition(
                    Transition(
                        from_state=state,
                        to_state=State.ESCALATED,
                        guard=lambda task: task.is_over_budget() or not task.can_iterate(),
                        action=lambda task: setattr(task, 'error', 'Escalated to human')
                    )
                )

    def add_transition(self, transition: Transition):
        """Register a state transition."""
        self.transitions[transition.from_state].append(transition)

    def step(self, task: Task) -> bool:
        """
        Attempt one state transition. Returns True if transition occurred.
        Returns False if no valid transition exists (deadlock).
        """
        for transition in self.transitions[task.state]:
            if transition.can_transition(task):
                transition.execute(task)
                return True

        # No valid transition = deadlock or terminal state
        return task.state in (State.COMPLETE, State.FAILED, State.TIMEOUT, State.ESCALATED)

    def process(self, task: Task) -> Task:
        """
        Process a task through the state machine until terminal state.
        Returns the completed task.
        """
        self.task_history[task.task_id] = task

        while task.state not in (State.COMPLETE, State.FAILED, State.TIMEOUT, State.ESCALATED):
            if not self.step(task):
                # Deadlock detected
                task.state = State.FAILED
                task.error = "State machine deadlock detected"
                break

            task.iteration_count += 1

            # Safety check: prevent infinite loops
            if task.iteration_count > 100:
                task.state = State.FAILED
                task.error = "Max iterations exceeded in state machine"
                break

        return task

    def get_task(self, task_id: str) -> Optional[Task]:
        """Retrieve a task from history."""
        return self.task_history.get(task_id)

    def export_task_as_json(self, task: Task) -> str:
        """Export task state as JSON for logging/observability."""
        return json.dumps({
            "task_id": task.task_id,
            "state": task.state.value,
            "voice_command": task.voice_command,
            "source_department": task.source_department,
            "target_department": task.target_department,
            "elapsed_seconds": task.elapsed_seconds(),
            "iterations": task.iteration_count,
            "cost_spent": task.cost_spent,
            "error": task.error,
            "created_at": task.created_at.isoformat(),
            "completed_at": task.completed_at.isoformat() if task.completed_at else None
        }, indent=2)
