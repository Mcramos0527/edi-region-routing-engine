"""
Country-to-region routing engine.

Maps ISO country codes to ERP regional entity codes using
externalized YAML configuration.
"""

from typing import Optional, Dict, Any, Tuple

from src.config.loader import ConfigLoader
from src.services.audit_logger import audit_logger


class RegionRouter:
    """
    Maps country codes to ERP regional entity codes.

    The mapping is loaded from country_region_map.yaml and can be
    updated without code changes.
    """

    def __init__(self):
        self.config = ConfigLoader()
        self._mappings = self.config.get_country_region_map()

    def lookup(self, country_code: str) -> Optional[Tuple[str, str]]:
        """
        Look up the region for a given country code.

        Args:
            country_code: ISO 3166-1 alpha-2 country code.

        Returns:
            Tuple of (region_code, entity_name) or None if not found.
        """
        normalized = country_code.upper().strip()
        mapping = self._mappings.get(normalized)

        if mapping:
            region = mapping["region"]
            entity = mapping["entity"]
            audit_logger.info(
                f"Region lookup: {normalized} → {region} ({entity})"
            )
            return (region, entity)

        audit_logger.warning(f"Region lookup: {normalized} → NOT FOUND")
        return None

    def is_valid_country(self, country_code: str) -> bool:
        """Check if a country code exists in the mapping."""
        return country_code.upper().strip() in self._mappings

    @property
    def supported_countries(self) -> list:
        """List all supported country codes."""
        return sorted(self._mappings.keys())

    @property
    def country_count(self) -> int:
        """Number of mapped countries."""
        return len(self._mappings)
