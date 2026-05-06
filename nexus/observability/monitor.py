"""
Real-time monitoring CLI for EVE Nexus.
Displays escalations, traces, and system health.
"""

import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional

from .tracer import Tracer
from .escalation_dashboard import EscalationDashboard


class NEXUSMonitor:
    """
    Real-time monitor for EVE Nexus observability.
    Displays escalations, traces, and system metrics.
    """

    def __init__(self, traces_dir: str = "./traces", escalations_dir: str = "./escalations"):
        self.tracer = Tracer(trace_dir=traces_dir)
        self.dashboard = EscalationDashboard(dashboard_dir=escalations_dir)

    def display_dashboard(self):
        """Display main dashboard."""
        print("\n" + "="*80)
        print("EVE NEXUS - OBSERVABILITY DASHBOARD")
        print("="*80)

        dashboard_summary = self.dashboard.get_dashboard_summary()

        print("\n[ESCALATIONS]")
        print(f"  Total Escalations: {dashboard_summary['total_escalations']}")
        print(f"  Pending: {dashboard_summary['pending_count']}")
        print(f"  Resolved: {dashboard_summary['resolved_count']}")
        print(f"  Total Cost: ${dashboard_summary['total_cost_of_escalations']:.2f}")

        if dashboard_summary['pending_by_reason']:
            print("\n  By Reason:")
            for reason, count in dashboard_summary['pending_by_reason'].items():
                print(f"    - {reason}: {count}")

        if dashboard_summary['pending_by_department']:
            print("\n  By Department:")
            for dept, count in dashboard_summary['pending_by_department'].items():
                print(f"    - {dept}: {count}")

        print("\n[TRACES]")
        traces = self.tracer.list_traces()
        print(f"  Total Traces: {len(traces)}")

        if traces:
            print("  Recent Traces:")
            for trace_id in traces[-5:]:
                stats = self.tracer.get_trace_stats(trace_id)
                print(f"    - {trace_id}: {stats.get('span_count', 0)} spans, " + \
                      f"Duration: {stats.get('total_duration_ms', 0):.0f}ms, " + \
                      f"Status: {stats.get('status', 'UNKNOWN')}")

    def show_pending_escalations(self):
        """Display all pending escalations."""
        print("\n" + "="*80)
        print("EVE NEXUS - PENDING ESCALATIONS")
        print("="*80)

        pending = self.dashboard.get_pending_escalations()

        if not pending:
            print("\n[OK] No pending escalations")
            return

        print(f"\n[PENDING] {len(pending)} escalations require attention:\n")

        for i, task in enumerate(pending, 1):
            print(f"{i}. Task {task.task_id}")
            print(f"   Command: {task.voice_command}")
            print(f"   Department: {task.target_department}")
            print(f"   Reason: {task.escalation_reason}")
            print(f"   Time Elapsed: {task.elapsed_seconds:.1f}s")
            print(f"   Cost: ${task.cost_spent:.2f}")
            print(f"   Error: {task.error_message}")
            print(f"   Recommended Action: {task.recommended_action}")
            print()

    def show_escalations_by_department(self, department: str):
        """Display escalations for a specific department."""
        print("\n" + "="*80)
        print(f"EVE NEXUS - {department.upper()} ESCALATIONS")
        print("="*80)

        escalations = self.dashboard.get_escalations_by_department(department)

        if not escalations:
            print(f"\n[OK] No escalations for {department}")
            return

        print(f"\n[TOTAL] {len(escalations)} escalations:\n")

        for task in escalations:
            status = "RESOLVED" if task.resolution else "PENDING"
            print(f"  [{status}] {task.task_id} - {task.escalation_reason}")
            if task.resolution:
                print(f"    Resolution: {task.resolution}")
                print(f"    Assigned to: {task.human_assigned_to}")

    def show_trace(self, trace_id: str):
        """Display details of a specific trace."""
        print("\n" + "="*80)
        print(f"EVE NEXUS - TRACE {trace_id}")
        print("="*80)

        stats = self.tracer.get_trace_stats(trace_id)

        if not stats:
            print(f"\nTrace {trace_id} not found")
            return

        print(f"\nTrace ID: {stats['trace_id']}")
        print(f"Spans: {stats['span_count']}")
        print(f"Duration: {stats['total_duration_ms']:.1f}ms")
        print(f"Errors: {stats['error_count']}")
        print(f"Status: {stats['status']}")
        print(f"Operations: {', '.join(stats['operations'])}")

    def resolve_escalation(self, task_id: str, resolution: str, assigned_to: str = None):
        """Mark an escalation as resolved."""
        result = self.dashboard.resolve_escalation(task_id, resolution, assigned_to)

        if result:
            print(f"\n[OK] Escalation {task_id} marked as resolved")
            print(f"  Resolution: {resolution}")
            if assigned_to:
                print(f"  Assigned to: {assigned_to}")
        else:
            print(f"\n[ERROR] Escalation {task_id} not found")

    def export_report(self, output_file: str = "nexus_report.json"):
        """Export a complete observability report."""
        report = {
            "generated_at": datetime.now().isoformat(),
            "escalations": json.loads(self.dashboard.export_dashboard_as_json()),
            "traces": {
                "total": len(self.tracer.list_traces()),
                "traces": [
                    self.tracer.get_trace_stats(t) for t in self.tracer.list_traces()
                ]
            }
        }

        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)

        print(f"\n[OK] Report exported to {output_file}")
        return output_file


def main():
    """Main entry point for monitor CLI."""
    import argparse

    parser = argparse.ArgumentParser(description="EVE Nexus Observability Monitor")
    parser.add_argument(
        "--mode",
        choices=["dashboard", "pending", "department", "trace", "resolve", "export"],
        default="dashboard",
        help="Monitor mode (default: dashboard)"
    )
    parser.add_argument(
        "--department",
        type=str,
        help="Department filter (for department mode)"
    )
    parser.add_argument(
        "--trace-id",
        type=str,
        help="Trace ID (for trace mode)"
    )
    parser.add_argument(
        "--task-id",
        type=str,
        help="Task ID (for resolve mode)"
    )
    parser.add_argument(
        "--resolution",
        type=str,
        help="Resolution text (for resolve mode)"
    )
    parser.add_argument(
        "--assigned-to",
        type=str,
        help="Human assigned to (for resolve mode)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="nexus_report.json",
        help="Output file (for export mode)"
    )

    args = parser.parse_args()

    monitor = NEXUSMonitor()

    if args.mode == "dashboard":
        monitor.display_dashboard()
    elif args.mode == "pending":
        monitor.show_pending_escalations()
    elif args.mode == "department":
        if not args.department:
            print("Error: --department required for department mode")
            sys.exit(1)
        monitor.show_escalations_by_department(args.department)
    elif args.mode == "trace":
        if not args.trace_id:
            print("Error: --trace-id required for trace mode")
            sys.exit(1)
        monitor.show_trace(args.trace_id)
    elif args.mode == "resolve":
        if not args.task_id or not args.resolution:
            print("Error: --task-id and --resolution required for resolve mode")
            sys.exit(1)
        monitor.resolve_escalation(args.task_id, args.resolution, args.assigned_to)
    elif args.mode == "export":
        monitor.export_report(args.output)


if __name__ == "__main__":
    main()
