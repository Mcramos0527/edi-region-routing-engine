"""
Audit logging service for EDI routing decisions.
"""

import logging
from typing import List, Dict, Any, Optional
from collections import defaultdict
from datetime import datetime, timezone


class AuditLogger:
    """Structured audit logger for routing traceability."""

    def __init__(self, name: str = "edi-routing-engine"):
        self._logger = logging.getLogger(name)
        self._logger.setLevel(logging.DEBUG)

        if not self._logger.handlers:
            handler = logging.StreamHandler()
            handler.setLevel(logging.DEBUG)
            formatter = logging.Formatter(
                "%(asctime)s | %(levelname)-8s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
            handler.setFormatter(formatter)
            self._logger.addHandler(handler)

        self._audit_trails: Dict[str, List[Dict[str, Any]]] = defaultdict(list)

    def info(self, message: str, message_id: Optional[str] = None):
        self._logger.info(message)
        if message_id:
            self._record(message_id, "INFO", message)

    def warning(self, message: str, message_id: Optional[str] = None):
        self._logger.warning(message)
        if message_id:
            self._record(message_id, "WARNING", message)

    def error(self, message: str, message_id: Optional[str] = None):
        self._logger.error(message)
        if message_id:
            self._record(message_id, "ERROR", message)

    def debug(self, message: str, message_id: Optional[str] = None):
        self._logger.debug(message)

    def _record(self, message_id: str, level: str, message: str):
        self._audit_trails[message_id].append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": level,
            "message": message,
        })

    def get_trail(self, message_id: str) -> Optional[List[Dict[str, Any]]]:
        trail = self._audit_trails.get(message_id)
        return trail if trail else None


# Singleton
audit_logger = AuditLogger()
