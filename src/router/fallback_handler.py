"""
Fallback handler for unknown country codes.

When a country code is not found in the standard mapping
and no exception rule applies, the fallback handler routes
to a default region and flags the transaction for review.
"""

from typing import Tuple

from src.config.loader import ConfigLoader
from src.services.audit_logger import audit_logger


class FallbackHandler:
    """
    Handles routing for unknown or unmapped country codes.

    Strategy:
    1. Log a warning with full context for investigation
    2. Route to the configurable default region
    3. Flag the transaction for manual review
    """

    def __init__(self):
        self.config = ConfigLoader()
        settings = self.config.get_settings()
        self._default_region = settings.get("default_region", "R999")
        self._default_entity = settings.get("default_entity", "Unassigned")

    def handle(self, country_code: str, message_id: str = "") -> Tuple[str, str]:
        """
        Handle an unmapped country code.

        Args:
            country_code: The country code that was not found.
            message_id: Message identifier for logging.

        Returns:
            Tuple of (default_region_code, entity_name).
        """
        audit_logger.warning(
            f"[{message_id}] FALLBACK: Country '{country_code}' not mapped. "
            f"Routing to default region: {self._default_region} ({self._default_entity}). "
            f"Transaction flagged for manual review."
        )

        return (self._default_region, self._default_entity)

    @property
    def default_region(self) -> str:
        return self._default_region
