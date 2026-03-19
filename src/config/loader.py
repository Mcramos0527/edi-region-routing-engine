"""
YAML configuration loader for business rules.
"""

import os
from typing import Dict, Any, List
from functools import lru_cache

import yaml


class ConfigLoader:
    """Loads externalized YAML configuration files."""

    def __init__(self, config_dir: str = None):
        self.config_dir = config_dir or os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            "config",
        )

    @lru_cache(maxsize=None)
    def _load_yaml(self, filename: str) -> Dict[str, Any]:
        filepath = os.path.join(self.config_dir, filename)
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
        except FileNotFoundError:
            return self._get_defaults(filename)

    def _get_defaults(self, filename: str) -> Dict[str, Any]:
        defaults = {
            "country_region_map.yaml": {
                "mappings": {
                    "FR": {"region": "R043", "entity": "France Entity"},
                    "CA": {"region": "R043", "entity": "France Entity"},
                    "AT": {"region": "R010", "entity": "Austria Entity"},
                    "DE": {"region": "R033", "entity": "Germany Entity"},
                    "GB": {"region": "R0E5", "entity": "UK & Ireland Entity"},
                    "IE": {"region": "R0E5", "entity": "UK & Ireland Entity"},
                    "CZ": {"region": "R044", "entity": "Czech Entity"},
                    "SE": {"region": "R022", "entity": "Sweden Entity"},
                    "DK": {"region": "R023", "entity": "Denmark Entity"},
                    "FI": {"region": "R019", "entity": "Finland Entity"},
                    "NO": {"region": "R024", "entity": "Norway Entity"},
                    "ES": {"region": "R040", "entity": "Spain Entity"},
                    "PT": {"region": "R041", "entity": "Portugal Entity"},
                    "BE": {"region": "R012", "entity": "Belgium Entity"},
                    "NL": {"region": "R018", "entity": "Netherlands Entity"},
                    "LU": {"region": "R012", "entity": "Belgium Entity"},
                    "CH": {"region": "R011", "entity": "Switzerland Entity"},
                    "IT": {"region": "R042", "entity": "Italy Entity"},
                }
            },
            "exception_rules.yaml": {
                "exceptions": [
                    {
                        "rule_id": "EXC-001",
                        "customer_name_pattern": "ACME POLAND*",
                        "source_country": "PL",
                        "override_region": "R0E5",
                        "override_entity": "UK & Ireland Entity",
                        "sales_office": "*_UK*",
                        "priority": 1,
                        "reason": "Contractual assignment to UK entity",
                        "active": True,
                    }
                ]
            },
            "settings.yaml": {
                "default_region": "R999",
                "default_entity": "Unassigned — Manual Review Required",
                "log_level": "INFO",
            },
        }
        return defaults.get(filename, {})

    def get_country_region_map(self) -> Dict[str, Dict[str, str]]:
        config = self._load_yaml("country_region_map.yaml")
        return config.get("mappings", {})

    def get_exception_rules(self) -> List[Dict[str, Any]]:
        config = self._load_yaml("exception_rules.yaml")
        return config.get("exceptions", [])

    def get_settings(self) -> Dict[str, Any]:
        return self._load_yaml("settings.yaml")
