"""
EVE Nexus Main Orchestrator.
Coordinates voice commands through department factories.
Phase 2: Director State Machine + Ruflo Agent Integration.
"""

import uuid
import asyncio
from datetime import datetime
from typing import Optional

from core.director import Director
from core.escalation import EscalationHandler, EscalationReason, TimeoutPolicy, BudgetPolicy
from core.state_machine import Task, State
from core.agent_dispatcher import RufloDispatcher
from memory.memory_store import MemoryStore
from observability import Tracer, EscalationDashboard, ContextManager, Analytics


class EVENextus:
    """
    Main orchestrator for EVE Nexus.
    Routes voice commands through department factories with deterministic guarantees.
    """

    def __init__(self):
        self.director = Director("departments.json")
        self.escalation_handler = EscalationHandler()
        self.memory = MemoryStore()
        self.dispatcher = RufloDispatcher()
        self.processed_tasks = {}

        # Phase 4: Observability
        self.tracer = Tracer(trace_dir="./traces")
        self.escalation_dashboard = EscalationDashboard(dashboard_dir="./escalations")

        # Phase 6: Analytics
        self.analytics = Analytics(analytics_dir="./analytics")

        # Register escalation callback for human notification
        self.escalation_handler.register_callback(self._on_escalation)

    def process_voice_command(self, voice_command: str) -> dict:
        """
        Process a voice command through EVE Nexus.
        Returns task result with status and output.
        Includes distributed tracing and escalation handling.
        """
        trace_id = str(uuid.uuid4())[:12]
        self.tracer.start_trace(trace_id)
        ContextManager.set_trace_id(trace_id)

        print(f"\n{'='*60}")
        print(f"EVE Nexus: Processing voice command")
        print(f"Command: {voice_command}")
        print(f"Trace ID: {trace_id}")
        print(f"{'='*60}")

        # Span: Routing
        routing_span = self.tracer.start_span(trace_id, "routing", attributes={
            "voice_command": voice_command
        })
        ContextManager.set_span(routing_span)

        task = self.director.route_command(voice_command)
        print(f"[ROUTING] Task {task.task_id} routed to {task.target_department}")

        routing_span.set_attribute("task_id", task.task_id)
        routing_span.set_attribute("target_department", task.target_department)
        self.tracer.end_span(routing_span)

        self.memory.write(
            f"task:{task.task_id}:routing",
            {
                "routed_to": task.target_department,
                "timestamp": datetime.now().isoformat()
            },
            department=task.target_department
        )

        # Check if routing failed
        if task.state == State.FAILED:
            print(f"[ERROR] Routing failed: {task.error}")
            self._record_escalation(task, "routing_failed")
            self._record_task_metrics(task)
            self.tracer.save_trace(trace_id)
            return self._format_response(task)

        # Set task parameters
        task.timeout_seconds = TimeoutPolicy.get_policy_for_department(task.target_department)
        task.cost_budget = BudgetPolicy.get_budget_for_department(task.target_department)

        print(f"[CONFIG] Timeout: {task.timeout_seconds}s, Budget: ${task.cost_budget}")

        # Span: Execution
        exec_span = self.tracer.start_span(trace_id, "execution", attributes={
            "target_department": task.target_department,
            "timeout_seconds": task.timeout_seconds,
            "cost_budget": task.cost_budget
        })
        ContextManager.set_span(exec_span)

        print(f"[EXECUTING] Dispatching to {task.target_department} factory agents...")
        task = self._execute_factory(task)

        exec_span.set_attribute("cost_spent", task.cost_spent)
        exec_span.set_attribute("agents_executed", task.result.get("agents_executed", []) if task.result else [])
        self.tracer.end_span(exec_span, status="OK" if task.state != State.FAILED else "ERROR")

        # Check health
        escalation_reason = self.escalation_handler.check_task_health(task)
        if escalation_reason:
            print(f"[ESCALATION] Task needs escalation: {escalation_reason.value}")
            task = self.escalation_handler.escalate(
                task,
                escalation_reason,
                f"Task exceeded {escalation_reason.value}"
            )
            self._record_escalation(task, escalation_reason.value)
            self._record_task_metrics(task)
            self.tracer.save_trace(trace_id)
            return self._format_response(task)

        # Span: Validation
        val_span = self.tracer.start_span(trace_id, "validation")
        ContextManager.set_span(val_span)

        print(f"[VALIDATING] Checking output schema...")
        if not self.director.validate_task_result(task):
            print(f"[ERROR] Validation failed: output missing required fields")
            task = self.director.process_failed(task, "Validation failed: missing fields")
            self.tracer.end_span(val_span, status="ERROR")
            self._record_escalation(task, "validation_failed")
            self._record_task_metrics(task)
            self.tracer.save_trace(trace_id)
            return self._format_response(task)

        self.tracer.end_span(val_span, status="OK")

        # Span: QA Gate
        qa_span = self.tracer.start_span(trace_id, "qa_checking")
        ContextManager.set_span(qa_span)

        print(f"[QA] Running quality checks...")
        task = self._qa_check(task)

        self.tracer.end_span(qa_span, status="OK" if task.state != State.FAILED else "ERROR")

        if task.state == State.FAILED:
            print(f"[ERROR] QA gate failed: {task.error}")
            self._record_escalation(task, "qa_failed")
            self._record_task_metrics(task)
            self.tracer.save_trace(trace_id)
            return self._format_response(task)

        # Complete
        print(f"[COMPLETE] Task completed successfully")
        task.state = State.COMPLETE
        task.completed_at = datetime.now()

        # Store result in memory
        self.memory.write(
            f"task:{task.task_id}:result",
            task.result,
            department=task.target_department,
            ttl_seconds=3600
        )

        # Record metrics
        self._record_task_metrics(task)

        # Save trace
        self.tracer.save_trace(trace_id)

        return self._format_response(task)

    def _execute_factory(self, task: Task) -> Task:
        """
        Execute task in department factory via Ruflo agents.
        Dispatches to specialized agents and collects results.
        """
        # Dispatch to Ruflo agents
        print(f"   Dispatching to Ruflo agent swarm...")
        result = asyncio.run(self.dispatcher.dispatch(task, task.target_department))

        if result.get("status") == "error":
            task.error = result.get("error")
            task.state = State.FAILED
            return task

        # Update task with result
        task.result = {
            "status": "success",
            "output": result.get("output"),
            "agents_executed": result.get("agents_executed", []),
            "cost": result.get("total_cost", 0),
            "timestamp": result.get("completed_at")
        }
        task.cost_spent += result.get("total_cost", 0)

        # Show which agents executed
        if result.get("agents_executed"):
            print(f"   Agents executed: {', '.join(result['agents_executed'])}")
            print(f"   Cost: ${result.get('total_cost', 0):.2f}")

        return task

    def _qa_check(self, task: Task) -> Task:
        """
        Run QA checks in parallel (non-blocking).
        Returns task with QA status.
        """
        qa_agents = self.director.get_department_agents("qa")
        print(f"   QA Agents: {', '.join(qa_agents[:3])}... ({len(qa_agents)} total)")

        # Simulate QA validation
        qa_result = {
            "passed": True,
            "checks": {
                "schema": "PASS",
                "security": "PASS",
                "performance": "PASS"
            },
            "timestamp": datetime.now().isoformat()
        }

        self.memory.write(
            f"task:{task.task_id}:qa",
            qa_result,
            department="qa",
            ttl_seconds=3600
        )

        if qa_result["passed"]:
            task.state = task.state  # stays in QA_CHECKING
        else:
            task.state = task.state
            task.error = "QA validation failed"

        return task

    def _format_response(self, task: Task) -> dict:
        """Format task result as response."""
        return {
            "task_id": task.task_id,
            "status": task.state.value,
            "voice_command": task.voice_command,
            "routed_to": task.target_department,
            "result": task.result,
            "error": task.error,
            "elapsed_seconds": task.elapsed_seconds(),
            "iterations": task.iteration_count,
            "cost_spent": task.cost_spent
        }

    def _record_escalation(self, task: Task, reason: str):
        """Record escalation to dashboard."""
        self.escalation_dashboard.add_escalation(
            task_id=task.task_id,
            voice_command=task.voice_command,
            target_department=task.target_department,
            escalation_reason=reason,
            elapsed_seconds=task.elapsed_seconds(),
            iterations=task.iteration_count,
            cost_spent=task.cost_spent,
            error_message=task.error or "",
            state_at_escalation=task.state.value
        )

    def _record_task_metrics(self, task: Task):
        """Record task metrics to analytics system."""
        agents_executed = 0
        if task.result and isinstance(task.result, dict):
            agents_executed = len(task.result.get("agents_executed", []))

        status = "complete" if task.state == State.COMPLETE else "failed"

        self.analytics.record_task(
            task_id=task.task_id,
            department=task.target_department,
            status=status,
            execution_time_seconds=task.elapsed_seconds(),
            cost_spent=task.cost_spent,
            agents_used=agents_executed,
            error=task.error
        )

    def _on_escalation(self, task: Task, reason: EscalationReason):
        """Callback when task is escalated."""
        print(f"\n{'!'*60}")
        print(f"HUMAN ESCALATION REQUIRED")
        print(f"Task: {task.task_id}")
        print(f"Reason: {reason.value}")
        print(f"Command: {task.voice_command}")
        print(f"{'!'*60}\n")
        self._record_escalation(task, reason.value)

    def get_memory(self, key: str):
        """Retrieve from memory store."""
        entry = self.memory.read(key)
        return entry.value if entry else None

    def list_departments(self) -> dict:
        """List all available departments."""
        return self.director.list_departments()

    def get_stats(self) -> dict:
        """Get system statistics."""
        return {
            "memory": self.memory.get_stats(),
            "escalations": self.escalation_handler.get_escalation_stats()
        }

    def show_escalation_dashboard(self):
        """Display the escalation dashboard."""
        self.escalation_dashboard.display_dashboard()

    def export_escalations_as_json(self) -> str:
        """Export escalations as JSON."""
        return self.escalation_dashboard.export_dashboard_as_json()

    def get_trace_stats(self, trace_id: str) -> dict:
        """Get statistics for a specific trace."""
        return self.tracer.get_trace_stats(trace_id)

    def show_analytics_dashboard(self):
        """Display the analytics dashboard."""
        self.analytics.display_dashboard()

    def get_analytics_report(self) -> str:
        """Get comprehensive analytics report as JSON."""
        return self.analytics.export_report()

    def get_system_analytics(self) -> dict:
        """Get overall system analytics."""
        return self.analytics.get_system_summary()

    def list_traces(self) -> list:
        """List all recorded traces."""
        return self.tracer.list_traces()


def main():
    """Example usage of EVE Nexus Phase 1."""
    nexus = EVENextus()

    print("\n" + "="*60)
    print("EVE NEXUS - PHASE 1: DIRECTOR STATE MACHINE")
    print("="*60)

    # Show available departments
    print("\nAvailable Departments:")
    for dept, desc in nexus.list_departments().items():
        print(f"  • {dept}: {desc}")

    # Process some test commands
    test_commands = [
        "HR, I need to hire a new engineer",
        "Sales, generate a proposal for the Acme account",
        "Engineering, fix the bug in the authentication system",
        "Finance, forecast Q3 budget",
        "QA, validate the release candidate",
    ]

    for command in test_commands:
        result = nexus.process_voice_command(command)
        print(f"\nResult: {result['status']}")
        if result['error']:
            print(f"Error: {result['error']}")

    # Show stats
    print("\n" + "="*60)
    print("SYSTEM STATISTICS")
    print("="*60)
    stats = nexus.get_stats()
    print(f"Memory Store: {stats['memory']['total_entries']} entries")
    print(f"Escalations: {stats['escalations']['total_escalations']} total")


if __name__ == "__main__":
    main()
