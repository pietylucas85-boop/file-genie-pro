"""
CLI for workflow and task queue management.
"""

import sys
import argparse
from typing import Optional
from .workflow import WorkflowOrchestrator, WorkflowTask, Workflow
from .task_queue import TaskQueue, QueuePriority


def create_workflow_cmd(args):
    """Create a new workflow."""
    orchestrator = WorkflowOrchestrator()
    workflow = orchestrator.create_workflow(
        workflow_id=args.workflow_id,
        name=args.name,
        description=args.description or ""
    )
    orchestrator.save_workflow(args.workflow_id)
    print(f"[OK] Workflow '{args.workflow_id}' created")


def add_task_cmd(args):
    """Add a task to a workflow."""
    orchestrator = WorkflowOrchestrator()
    workflow = orchestrator.get_workflow(args.workflow_id)

    if not workflow:
        print(f"[ERROR] Workflow '{args.workflow_id}' not found")
        return

    depends_on = args.depends_on.split(",") if args.depends_on else []
    task = WorkflowTask(
        task_id=args.task_id,
        command=args.command,
        department=args.department,
        depends_on=depends_on,
        timeout_seconds=args.timeout or 120,
        cost_budget=args.cost or 1.0,
        max_retries=args.retries or 3
    )

    orchestrator.add_task_to_workflow(args.workflow_id, task)
    orchestrator.save_workflow(args.workflow_id)
    print(f"[OK] Task '{args.task_id}' added to workflow")


def validate_workflow_cmd(args):
    """Validate a workflow."""
    orchestrator = WorkflowOrchestrator()
    valid, errors = orchestrator.validate_workflow(args.workflow_id)

    if valid:
        print(f"[OK] Workflow '{args.workflow_id}' is valid")
    else:
        print(f"[ERROR] Workflow has errors:")
        for error in errors:
            print(f"  - {error}")


def show_workflow_cmd(args):
    """Display a workflow."""
    orchestrator = WorkflowOrchestrator()
    workflow = orchestrator.get_workflow(args.workflow_id)

    if not workflow:
        print(f"[ERROR] Workflow '{args.workflow_id}' not found")
        return

    print(f"\n{'='*80}")
    print(f"WORKFLOW: {workflow.name}")
    print(f"{'='*80}")
    print(f"ID: {workflow.workflow_id}")
    print(f"Description: {workflow.description}")
    print(f"Status: {workflow.status}")
    print(f"Created: {workflow.created_at}")

    print(f"\nTasks ({len(workflow.tasks)}):")
    for task_id, task in workflow.tasks.items():
        deps_str = f" <- {', '.join(task.depends_on)}" if task.depends_on else ""
        print(f"  [{task.status.value}] {task_id}: {task.command}{deps_str}")

    # Show execution plan
    execution_order = orchestrator.get_execution_plan(args.workflow_id)
    if execution_order:
        print(f"\nExecution Plan (parallel layers):")
        for i, layer in enumerate(execution_order, 1):
            print(f"  Layer {i}: {', '.join(layer)}")


def enqueue_task_cmd(args):
    """Enqueue a task for a user."""
    queue = TaskQueue()
    priority = QueuePriority[args.priority.upper()] if args.priority else QueuePriority.NORMAL

    task = queue.enqueue_task(
        user_id=args.user_id,
        voice_command=args.command,
        workflow_id=args.workflow_id,
        priority=priority
    )

    print(f"[OK] Task '{task.task_id}' enqueued for user '{args.user_id}'")
    print(f"  Position: {len(queue.get_user_queue(args.user_id))}")


def show_queue_cmd(args):
    """Show a user's task queue."""
    queue = TaskQueue()
    tasks = queue.get_user_queue(args.user_id)

    print(f"\n{'='*80}")
    print(f"TASK QUEUE FOR USER: {args.user_id}")
    print(f"{'='*80}")

    if not tasks:
        print("[OK] Queue is empty")
        return

    print(f"\nQueued Tasks ({len([t for t in tasks if t.status == 'queued'])} queued):\n")
    for i, task in enumerate(tasks, 1):
        print(f"{i}. [{task.status}] {task.task_id}")
        print(f"   Command: {task.voice_command}")
        if task.workflow_id:
            print(f"   Workflow: {task.workflow_id}")
        print(f"   Priority: {task.priority.name}")
        print()


def show_history_cmd(args):
    """Show a user's task history."""
    queue = TaskQueue()
    history = queue.get_user_history(args.user_id)

    print(f"\n{'='*80}")
    print(f"TASK HISTORY FOR USER: {args.user_id}")
    print(f"{'='*80}")

    if not history:
        print("[OK] No history")
        return

    print(f"\nTotal Tasks: {len(history)}\n")

    for task in reversed(history[-10:]):  # Show last 10
        print(f"[{task.status}] {task.task_id}")
        print(f"   Command: {task.voice_command}")
        if task.status == "complete":
            print(f"   Time: {task.execution_time_seconds:.1f}s")
        if task.error:
            print(f"   Error: {task.error}")
        print()


def queue_stats_cmd(args):
    """Show queue statistics."""
    queue = TaskQueue()

    if args.user_id:
        stats = queue.get_queue_stats(args.user_id)
        print(f"\n{'='*80}")
        print(f"QUEUE STATS: {args.user_id}")
        print(f"{'='*80}")
        print(f"  Queued: {stats['queued_count']}")
        print(f"  Executing: {stats['executing_count']}")
        print(f"  Completed: {stats['completed_count']}")
        print(f"  Failed: {stats['failed_count']}")
        print(f"  Total Time: {stats['total_execution_time']:.1f}s")
    else:
        all_stats = queue.get_all_queues_stats()
        print(f"\n{'='*80}")
        print(f"ALL QUEUE STATS")
        print(f"{'='*80}")

        for user_id, stats in all_stats.items():
            print(f"\n{user_id}:")
            print(f"  Queued: {stats['queued_count']}")
            print(f"  Executing: {stats['executing_count']}")
            print(f"  Completed: {stats['completed_count']}")
            print(f"  Failed: {stats['failed_count']}")
            print(f"  Total Time: {stats['total_execution_time']:.1f}s")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="EVE Nexus Workflow & Queue Manager")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Workflow commands
    create_wf = subparsers.add_parser("create-workflow", help="Create a new workflow")
    create_wf.add_argument("workflow_id", help="Workflow ID")
    create_wf.add_argument("--name", required=True, help="Workflow name")
    create_wf.add_argument("--description", help="Workflow description")
    create_wf.set_defaults(func=create_workflow_cmd)

    add_task = subparsers.add_parser("add-task", help="Add task to workflow")
    add_task.add_argument("workflow_id", help="Workflow ID")
    add_task.add_argument("task_id", help="Task ID")
    add_task.add_argument("--command", required=True, help="Voice command")
    add_task.add_argument("--department", required=True, help="Target department")
    add_task.add_argument("--depends-on", help="Comma-separated list of task IDs this depends on")
    add_task.add_argument("--timeout", type=int, help="Task timeout in seconds")
    add_task.add_argument("--cost", type=float, help="Cost budget")
    add_task.add_argument("--retries", type=int, help="Max retries")
    add_task.set_defaults(func=add_task_cmd)

    validate_wf = subparsers.add_parser("validate", help="Validate a workflow")
    validate_wf.add_argument("workflow_id", help="Workflow ID")
    validate_wf.set_defaults(func=validate_workflow_cmd)

    show_wf = subparsers.add_parser("show-workflow", help="Display a workflow")
    show_wf.add_argument("workflow_id", help="Workflow ID")
    show_wf.set_defaults(func=show_workflow_cmd)

    # Queue commands
    enqueue = subparsers.add_parser("enqueue", help="Enqueue a task for a user")
    enqueue.add_argument("user_id", help="User ID")
    enqueue.add_argument("--command", required=True, help="Voice command")
    enqueue.add_argument("--workflow", help="Workflow ID")
    enqueue.add_argument("--priority", choices=["low", "normal", "high", "urgent"], help="Task priority")
    enqueue.set_defaults(func=enqueue_task_cmd)

    show_q = subparsers.add_parser("show-queue", help="Show user's task queue")
    show_q.add_argument("user_id", help="User ID")
    show_q.set_defaults(func=show_queue_cmd)

    history = subparsers.add_parser("history", help="Show user's task history")
    history.add_argument("user_id", help="User ID")
    history.set_defaults(func=show_history_cmd)

    stats = subparsers.add_parser("queue-stats", help="Show queue statistics")
    stats.add_argument("--user", dest="user_id", help="Specific user (if not provided, shows all)")
    stats.set_defaults(func=queue_stats_cmd)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    if hasattr(args, 'func'):
        args.func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
