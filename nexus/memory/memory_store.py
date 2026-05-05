"""
Centralized memory store for EVE Nexus with TTL and timestamp locking.
Prevents stale data issues in distributed agent systems.
"""

import json
from datetime import datetime, timedelta
from typing import Dict, Optional, Any
from dataclasses import dataclass, asdict
import threading


@dataclass
class MemoryEntry:
    """A single entry in the memory store."""
    key: str
    value: Any
    created_at: datetime
    updated_at: datetime
    ttl_seconds: int
    department: str
    accessed_count: int = 0

    def is_expired(self) -> bool:
        """Check if entry has exceeded TTL."""
        if self.ttl_seconds == -1:  # -1 means never expire
            return False
        elapsed = (datetime.now() - self.updated_at).total_seconds()
        return elapsed > self.ttl_seconds

    def is_stale(self, since_timestamp: datetime) -> bool:
        """Check if entry has been modified since a given timestamp."""
        return self.updated_at > since_timestamp


class MemoryStore:
    """
    Centralized memory store with timestamp-based locking.
    All agents read/write from this single source of truth.
    """

    def __init__(self):
        self.store: Dict[str, MemoryEntry] = {}
        self.locks: Dict[str, threading.RLock] = {}
        self.read_history: Dict[str, list[Dict[str, Any]]] = {}

    def _ensure_lock(self, key: str):
        """Ensure a lock exists for this key."""
        if key not in self.locks:
            self.locks[key] = threading.RLock()

    def write(
        self,
        key: str,
        value: Any,
        department: str,
        ttl_seconds: int = 3600
    ) -> MemoryEntry:
        """
        Write a value to memory with TTL.
        Thread-safe with locking.
        """
        self._ensure_lock(key)

        with self.locks[key]:
            now = datetime.now()
            entry = MemoryEntry(
                key=key,
                value=value,
                created_at=self.store[key].created_at if key in self.store else now,
                updated_at=now,
                ttl_seconds=ttl_seconds,
                department=department
            )
            self.store[key] = entry
            return entry

    def read(
        self,
        key: str,
        timestamp_lock: Optional[datetime] = None
    ) -> Optional[MemoryEntry]:
        """
        Read a value from memory.
        If timestamp_lock is provided, validates that value hasn't changed since that time.
        Thread-safe with locking.
        """
        self._ensure_lock(key)

        with self.locks[key]:
            if key not in self.store:
                return None

            entry = self.store[key]

            # Check if expired
            if entry.is_expired():
                del self.store[key]
                return None

            # Check timestamp lock (stale data detection)
            if timestamp_lock and entry.is_stale(timestamp_lock):
                # Data has been modified since we last checked
                return entry  # Return but caller should be aware it's stale

            entry.accessed_count += 1

            # Log read for observability
            if key not in self.read_history:
                self.read_history[key] = []
            self.read_history[key].append({
                "timestamp": datetime.now().isoformat(),
                "action": "read",
                "accessed_count": entry.accessed_count
            })

            return entry

    def delete(self, key: str):
        """Delete an entry from memory."""
        self._ensure_lock(key)
        with self.locks[key]:
            if key in self.store:
                del self.store[key]

    def get_by_department(self, department: str) -> Dict[str, Any]:
        """Retrieve all memory entries for a specific department."""
        result = {}
        for key, entry in self.store.items():
            if entry.department == department and not entry.is_expired():
                result[key] = entry.value
        return result

    def cleanup_expired(self) -> int:
        """Remove all expired entries. Returns count of removed entries."""
        expired_keys = [
            key for key, entry in self.store.items()
            if entry.is_expired()
        ]
        for key in expired_keys:
            self.delete(key)
        return len(expired_keys)

    def export_as_json(self) -> str:
        """Export memory store state as JSON for logging/backup."""
        data = {}
        for key, entry in self.store.items():
            if not entry.is_expired():
                data[key] = {
                    "value": entry.value if isinstance(entry.value, (str, int, float, bool, list, dict)) else str(entry.value),
                    "department": entry.department,
                    "updated_at": entry.updated_at.isoformat(),
                    "ttl_seconds": entry.ttl_seconds,
                    "accessed_count": entry.accessed_count
                }
        return json.dumps(data, indent=2)

    def get_stats(self) -> Dict[str, Any]:
        """Get memory store statistics."""
        return {
            "total_entries": len(self.store),
            "entries_by_department": self._count_by_department(),
            "most_accessed": self._get_most_accessed(),
            "average_access_count": self._avg_access_count()
        }

    def _count_by_department(self) -> Dict[str, int]:
        """Count entries by department."""
        counts = {}
        for entry in self.store.values():
            if not entry.is_expired():
                counts[entry.department] = counts.get(entry.department, 0) + 1
        return counts

    def _get_most_accessed(self, limit: int = 5) -> list[Dict[str, Any]]:
        """Get most accessed entries."""
        entries = [
            {"key": e.key, "access_count": e.accessed_count}
            for e in sorted(
                self.store.values(),
                key=lambda e: e.accessed_count,
                reverse=True
            )[:limit]
        ]
        return entries

    def _avg_access_count(self) -> float:
        """Calculate average access count."""
        if not self.store:
            return 0.0
        total = sum(e.accessed_count for e in self.store.values())
        return total / len(self.store)
