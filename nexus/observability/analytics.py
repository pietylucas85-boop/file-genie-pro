"""
Analytics and metrics system for EVE Nexus.
Provides real-time insights into task execution, costs, performance, and system health.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from collections import defaultdict
from pathlib import Path
import json


@dataclass
class TaskMetrics:
    """Metrics for a single task."""
    task_id: str
    department: str
    status: str
    execution_time_seconds: float
    cost_spent: float
    agents_used: int
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "task_id": self.task_id,
            "department": self.department,
            "status": self.status,
            "execution_time_seconds": self.execution_time_seconds,
            "cost_spent": self.cost_spent,
            "agents_used": self.agents_used,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "error": self.error
        }


class Analytics:
    """Real-time analytics engine for EVE Nexus."""

    def __init__(self, analytics_dir: str = "./analytics"):
        self.analytics_dir = Path(analytics_dir)
        self.analytics_dir.mkdir(exist_ok=True)

        # In-memory metrics
        self.task_metrics: Dict[str, TaskMetrics] = {}
        self.department_metrics: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            "total_tasks": 0,
            "completed_tasks": 0,
            "failed_tasks": 0,
            "total_cost": 0.0,
            "total_time": 0.0,
            "avg_execution_time": 0.0
        })

        self._load_metrics_from_disk()

    def record_task(
        self,
        task_id: str,
        department: str,
        status: str,
        execution_time_seconds: float,
        cost_spent: float,
        agents_used: int,
        error: Optional[str] = None
    ) -> TaskMetrics:
        """Record a task execution."""
        metric = TaskMetrics(
            task_id=task_id,
            department=department,
            status=status,
            execution_time_seconds=execution_time_seconds,
            cost_spent=cost_spent,
            agents_used=agents_used,
            created_at=datetime.now().isoformat(),
            error=error
        )

        self.task_metrics[task_id] = metric
        self._update_department_metrics(department, metric)
        self._save_metrics_to_disk()

        return metric

    def _update_department_metrics(self, department: str, metric: TaskMetrics):
        """Update department-level metrics."""
        dept = self.department_metrics[department]
        dept["total_tasks"] += 1

        if metric.status == "complete":
            dept["completed_tasks"] += 1
            dept["total_time"] += metric.execution_time_seconds
            dept["avg_execution_time"] = dept["total_time"] / dept["completed_tasks"]

        elif metric.status == "failed":
            dept["failed_tasks"] += 1

        dept["total_cost"] += metric.cost_spent

    def get_task_metrics(self, task_id: str) -> Optional[TaskMetrics]:
        """Get metrics for a specific task."""
        return self.task_metrics.get(task_id)

    def get_department_summary(self, department: str) -> Dict[str, Any]:
        """Get summary metrics for a department."""
        metrics = self.department_metrics[department]
        return {
            "department": department,
            "total_tasks": metrics["total_tasks"],
            "completed_tasks": metrics["completed_tasks"],
            "failed_tasks": metrics["failed_tasks"],
            "success_rate": (
                metrics["completed_tasks"] / metrics["total_tasks"] * 100
                if metrics["total_tasks"] > 0 else 0
            ),
            "total_cost": metrics["total_cost"],
            "avg_execution_time": metrics["avg_execution_time"]
        }

    def get_system_summary(self) -> Dict[str, Any]:
        """Get overall system metrics."""
        total_tasks = len(self.task_metrics)
        completed = sum(1 for t in self.task_metrics.values() if t.status == "complete")
        failed = sum(1 for t in self.task_metrics.values() if t.status == "failed")
        total_cost = sum(t.cost_spent for t in self.task_metrics.values())
        total_time = sum(t.execution_time_seconds for t in self.task_metrics.values())

        return {
            "total_tasks": total_tasks,
            "completed_tasks": completed,
            "failed_tasks": failed,
            "pending_tasks": total_tasks - completed - failed,
            "success_rate": (completed / total_tasks * 100) if total_tasks > 0 else 0,
            "total_cost": total_cost,
            "total_execution_time": total_time,
            "avg_task_cost": (total_cost / total_tasks) if total_tasks > 0 else 0,
            "avg_task_time": (total_time / completed) if completed > 0 else 0
        }

    def get_department_rankings(self) -> List[Dict[str, Any]]:
        """Rank departments by metrics."""
        rankings = []
        for dept, metrics in self.department_metrics.items():
            rankings.append({
                "department": dept,
                "tasks_completed": metrics["completed_tasks"],
                "total_cost": metrics["total_cost"],
                "avg_time": metrics["avg_execution_time"],
                "success_rate": (
                    metrics["completed_tasks"] / metrics["total_tasks"] * 100
                    if metrics["total_tasks"] > 0 else 0
                )
            })

        # Sort by tasks completed descending
        rankings.sort(key=lambda x: x["tasks_completed"], reverse=True)
        return rankings

    def get_cost_analysis(self) -> Dict[str, Any]:
        """Get cost analysis by department."""
        analysis = {
            "total_cost": 0.0,
            "by_department": {},
            "most_expensive_departments": []
        }

        for department, metrics in self.department_metrics.items():
            cost = metrics["total_cost"]
            analysis["total_cost"] += cost
            analysis["by_department"][department] = {
                "total_cost": cost,
                "task_count": metrics["total_tasks"],
                "cost_per_task": cost / metrics["total_tasks"] if metrics["total_tasks"] > 0 else 0
            }

        # Sort by total cost
        analysis["most_expensive_departments"] = sorted(
            analysis["by_department"].items(),
            key=lambda x: x[1]["total_cost"],
            reverse=True
        )

        return analysis

    def get_performance_analysis(self) -> Dict[str, Any]:
        """Get performance analysis by department."""
        analysis = {
            "fastest_departments": [],
            "slowest_departments": []
        }

        perf_data = []
        for department, metrics in self.department_metrics.items():
            if metrics["completed_tasks"] > 0:
                perf_data.append({
                    "department": department,
                    "avg_time": metrics["avg_execution_time"],
                    "total_time": metrics["total_time"],
                    "completed_tasks": metrics["completed_tasks"]
                })

        # Sort by average time
        perf_data.sort(key=lambda x: x["avg_time"])
        analysis["fastest_departments"] = perf_data[:3]
        analysis["slowest_departments"] = perf_data[-3:]

        return analysis

    def get_reliability_analysis(self) -> Dict[str, Any]:
        """Get reliability/success rate analysis."""
        analysis = {
            "most_reliable": [],
            "least_reliable": []
        }

        reliability_data = []
        for department, metrics in self.department_metrics.items():
            if metrics["total_tasks"] > 0:
                success_rate = metrics["completed_tasks"] / metrics["total_tasks"] * 100
                reliability_data.append({
                    "department": department,
                    "success_rate": success_rate,
                    "completed": metrics["completed_tasks"],
                    "failed": metrics["failed_tasks"],
                    "total": metrics["total_tasks"]
                })

        # Sort by success rate
        reliability_data.sort(key=lambda x: x["success_rate"], reverse=True)
        analysis["most_reliable"] = reliability_data[:3]
        analysis["least_reliable"] = reliability_data[-3:]

        return analysis

    def get_time_series_metrics(self, department: Optional[str] = None, hours: int = 24) -> List[Dict[str, Any]]:
        """Get time-series metrics for the last N hours."""
        cutoff_time = datetime.now() - timedelta(hours=hours)

        data = []
        for metric in self.task_metrics.values():
            if department and metric.department != department:
                continue

            created = datetime.fromisoformat(metric.created_at)
            if created > cutoff_time:
                data.append({
                    "timestamp": metric.created_at,
                    "department": metric.department,
                    "cost": metric.cost_spent,
                    "time": metric.execution_time_seconds,
                    "status": metric.status
                })

        # Sort by timestamp
        data.sort(key=lambda x: x["timestamp"])
        return data

    def export_report(self) -> str:
        """Export comprehensive analytics report."""
        report = {
            "generated_at": datetime.now().isoformat(),
            "system_summary": self.get_system_summary(),
            "department_summaries": {
                dept: self.get_department_summary(dept)
                for dept in self.department_metrics.keys()
            },
            "department_rankings": self.get_department_rankings(),
            "cost_analysis": self.get_cost_analysis(),
            "performance_analysis": self.get_performance_analysis(),
            "reliability_analysis": self.get_reliability_analysis()
        }

        return json.dumps(report, indent=2)

    def display_dashboard(self):
        """Display analytics dashboard."""
        summary = self.get_system_summary()

        print("\n" + "="*80)
        print("EVE NEXUS - ANALYTICS DASHBOARD")
        print("="*80)

        print(f"\n[SYSTEM SUMMARY]")
        print(f"  Total Tasks: {summary['total_tasks']}")
        print(f"  Completed: {summary['completed_tasks']}")
        print(f"  Failed: {summary['failed_tasks']}")
        print(f"  Pending: {summary['pending_tasks']}")
        print(f"  Success Rate: {summary['success_rate']:.1f}%")

        print(f"\n[COSTS]")
        print(f"  Total Cost: ${summary['total_cost']:.2f}")
        print(f"  Avg Cost per Task: ${summary['avg_task_cost']:.2f}")

        print(f"\n[PERFORMANCE]")
        print(f"  Total Execution Time: {summary['total_execution_time']:.1f}s")
        print(f"  Avg Task Time: {summary['avg_task_time']:.1f}s")

        print(f"\n[DEPARTMENT RANKINGS]")
        rankings = self.get_department_rankings()
        for i, dept in enumerate(rankings[:5], 1):
            print(f"  {i}. {dept['department']}: " + \
                  f"{dept['tasks_completed']} tasks, " + \
                  f"${dept['total_cost']:.2f}, " + \
                  f"{dept['success_rate']:.1f}% success")

        print(f"\n[COST ANALYSIS]")
        cost_analysis = self.get_cost_analysis()
        for dept, data in cost_analysis["most_expensive_departments"][:3]:
            print(f"  {dept}: ${data['total_cost']:.2f} ({data['task_count']} tasks)")

        print(f"\n[RELIABILITY]")
        reliability = self.get_reliability_analysis()
        print(f"  Most Reliable:")
        for dept in reliability["most_reliable"][:2]:
            print(f"    {dept['department']}: {dept['success_rate']:.1f}%")

        print()

    def _save_metrics_to_disk(self):
        """Save metrics to disk."""
        metrics_file = self.analytics_dir / "metrics.json"
        with open(metrics_file, 'w') as f:
            data = {
                "timestamp": datetime.now().isoformat(),
                "task_metrics": {
                    task_id: metric.to_dict()
                    for task_id, metric in self.task_metrics.items()
                },
                "summary": self.get_system_summary()
            }
            json.dump(data, f, indent=2)

    def _load_metrics_from_disk(self):
        """Load metrics from disk."""
        metrics_file = self.analytics_dir / "metrics.json"
        if metrics_file.exists():
            try:
                with open(metrics_file, 'r') as f:
                    data = json.load(f)
                    for task_id, metric_data in data.get("task_metrics", {}).items():
                        metric = TaskMetrics(
                            task_id=metric_data["task_id"],
                            department=metric_data["department"],
                            status=metric_data["status"],
                            execution_time_seconds=metric_data["execution_time_seconds"],
                            cost_spent=metric_data["cost_spent"],
                            agents_used=metric_data["agents_used"],
                            created_at=metric_data["created_at"],
                            started_at=metric_data.get("started_at"),
                            completed_at=metric_data.get("completed_at"),
                            error=metric_data.get("error")
                        )
                        self.task_metrics[task_id] = metric
                        self._update_department_metrics(metric.department, metric)
            except Exception as e:
                pass
