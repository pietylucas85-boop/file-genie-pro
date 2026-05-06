"""
EVE Nexus Observability Module.
Provides distributed tracing, human escalation dashboard, and analytics.
"""

from .tracer import Tracer, TraceSpan, ContextManager
from .escalation_dashboard import EscalationDashboard, EscalatedTask
from .analytics import Analytics, TaskMetrics

__all__ = [
    "Tracer",
    "TraceSpan",
    "ContextManager",
    "EscalationDashboard",
    "EscalatedTask",
    "Analytics",
    "TaskMetrics",
]
