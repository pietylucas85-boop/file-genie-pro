"""
OpenTelemetry-style distributed tracing for EVE Nexus.
Records full execution traces for debugging and monitoring.
"""

import json
import time
from datetime import datetime
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
from pathlib import Path
import threading


@dataclass
class TraceSpan:
    """Represents a single span in an execution trace."""
    span_id: str
    trace_id: str
    parent_span_id: Optional[str]
    operation_name: str
    start_time: float
    end_time: Optional[float] = None
    duration_ms: Optional[float] = None
    attributes: Dict[str, Any] = None
    events: List[Dict[str, Any]] = None
    status: str = "UNSET"  # UNSET, OK, ERROR

    def __post_init__(self):
        if self.attributes is None:
            self.attributes = {}
        if self.events is None:
            self.events = []

    def finish(self, status: str = "OK"):
        """Mark span as finished."""
        self.end_time = time.time()
        self.duration_ms = (self.end_time - self.start_time) * 1000
        self.status = status

    def add_event(self, event_name: str, attributes: Dict[str, Any] = None):
        """Add an event to the span."""
        self.events.append({
            "name": event_name,
            "timestamp": time.time(),
            "attributes": attributes or {}
        })

    def set_attribute(self, key: str, value: Any):
        """Set an attribute on the span."""
        self.attributes[key] = value

    def to_dict(self) -> Dict[str, Any]:
        """Convert span to dictionary."""
        return {
            "span_id": self.span_id,
            "trace_id": self.trace_id,
            "parent_span_id": self.parent_span_id,
            "operation_name": self.operation_name,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration_ms": self.duration_ms,
            "attributes": self.attributes,
            "events": self.events,
            "status": self.status
        }


class Tracer:
    """
    Distributed tracer for EVE Nexus.
    Records execution traces for observability.
    """

    def __init__(self, trace_dir: str = "./traces"):
        self.trace_dir = Path(trace_dir)
        self.trace_dir.mkdir(exist_ok=True)
        self.traces: Dict[str, List[TraceSpan]] = {}
        self.current_span_stack: List[TraceSpan] = []
        self.lock = threading.RLock()
        self._load_traces_from_disk()

    def start_trace(self, trace_id: str) -> str:
        """Start a new trace."""
        with self.lock:
            if trace_id not in self.traces:
                self.traces[trace_id] = []
            self.current_span_stack = []
        return trace_id

    def start_span(
        self,
        trace_id: str,
        operation_name: str,
        span_id: str = None,
        attributes: Dict[str, Any] = None
    ) -> TraceSpan:
        """Start a new span within a trace."""
        if span_id is None:
            import uuid
            span_id = str(uuid.uuid4())[:8]

        parent_span_id = None
        if self.current_span_stack:
            parent_span_id = self.current_span_stack[-1].span_id

        span = TraceSpan(
            span_id=span_id,
            trace_id=trace_id,
            parent_span_id=parent_span_id,
            operation_name=operation_name,
            start_time=time.time(),
            attributes=attributes or {}
        )

        with self.lock:
            if trace_id not in self.traces:
                self.traces[trace_id] = []
            self.traces[trace_id].append(span)
            self.current_span_stack.append(span)

        return span

    def end_span(self, span: TraceSpan, status: str = "OK"):
        """End a span."""
        span.finish(status)
        with self.lock:
            if self.current_span_stack and self.current_span_stack[-1] == span:
                self.current_span_stack.pop()

    def export_trace(self, trace_id: str) -> str:
        """Export a trace as JSON."""
        with self.lock:
            spans = self.traces.get(trace_id, [])
            trace_data = {
                "trace_id": trace_id,
                "spans": [span.to_dict() for span in spans],
                "created_at": datetime.now().isoformat()
            }
        return json.dumps(trace_data, indent=2)

    def save_trace(self, trace_id: str):
        """Save a trace to disk."""
        trace_json = self.export_trace(trace_id)
        trace_file = self.trace_dir / f"{trace_id}.json"
        with open(trace_file, 'w') as f:
            f.write(trace_json)

    def get_trace_stats(self, trace_id: str) -> Dict[str, Any]:
        """Get statistics about a trace."""
        with self.lock:
            spans = self.traces.get(trace_id, [])

        if not spans:
            return {}

        total_duration = sum(s.duration_ms or 0 for s in spans if s.status != "ERROR")
        error_spans = [s for s in spans if s.status == "ERROR"]

        return {
            "trace_id": trace_id,
            "span_count": len(spans),
            "total_duration_ms": total_duration,
            "error_count": len(error_spans),
            "operations": list(set(s.operation_name for s in spans)),
            "status": "ERROR" if error_spans else "OK"
        }

    def list_traces(self) -> List[str]:
        """List all traces."""
        with self.lock:
            return list(self.traces.keys())

    def _load_traces_from_disk(self):
        """Load existing traces from disk."""
        with self.lock:
            for trace_file in self.trace_dir.glob("*.json"):
                try:
                    with open(trace_file, 'r') as f:
                        trace_data = json.load(f)
                        trace_id = trace_data.get("trace_id")
                        if trace_id:
                            spans = []
                            for span_data in trace_data.get("spans", []):
                                span = TraceSpan(
                                    span_id=span_data["span_id"],
                                    trace_id=span_data["trace_id"],
                                    parent_span_id=span_data.get("parent_span_id"),
                                    operation_name=span_data["operation_name"],
                                    start_time=span_data["start_time"],
                                    end_time=span_data.get("end_time"),
                                    duration_ms=span_data.get("duration_ms"),
                                    attributes=span_data.get("attributes", {}),
                                    events=span_data.get("events", []),
                                    status=span_data.get("status", "UNSET")
                                )
                                spans.append(span)
                            self.traces[trace_id] = spans
                except Exception as e:
                    pass


class ContextManager:
    """
    Thread-local context for managing current trace and span.
    """

    _context = threading.local()

    @classmethod
    def set_trace_id(cls, trace_id: str):
        """Set the current trace ID."""
        cls._context.trace_id = trace_id

    @classmethod
    def get_trace_id(cls) -> Optional[str]:
        """Get the current trace ID."""
        return getattr(cls._context, 'trace_id', None)

    @classmethod
    def set_span(cls, span: TraceSpan):
        """Set the current span."""
        cls._context.span = span

    @classmethod
    def get_span(cls) -> Optional[TraceSpan]:
        """Get the current span."""
        return getattr(cls._context, 'span', None)
