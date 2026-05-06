"""
EVE Nexus Observability Module.
Provides distributed tracing and human escalation dashboard.
"""

from .tracer import Tracer, TraceSpan, ContextManager
from .escalation_dashboard import EscalationDashboard, EscalatedTask

__all__ = [
    "Tracer",
    "TraceSpan",
    "ContextManager",
    "EscalationDashboard",
    "EscalatedTask",
]
