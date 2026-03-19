"""
Customer exception rules engine.

Evaluates customer-level routing overrides before the standard
country-to-region lookup runs.
"""

import fnmatch
from typing import Optional, List

from src.models.edi_message import EDIMessage
from src.models.exception_rule import ExceptionRule
from src.config.loader import ConfigLoader
from src.services.audit_logger import audit_logger


class ExceptionEngine:
    """
    Evaluates customer exception rules for routing overrides.

    Exception rules are loaded from exception_rules.yaml and
    evaluated in priority order (lower priority number = higher priority).

    A rule matches when:
    1. The customer name matches the wildcard pattern
    2. The sales office matches (if specified in the rule)
    3. The source country matches (if specified in the rule)
    4. The rule is active
    """

    def __init__(self):
        self.config = ConfigLoader()
        self._rules = self._load_rules()

    def _load_rules(self) -> List[ExceptionRule]:
        """Load and sort exception rules by priority."""
        raw_rules = self.config.get_exception_rules()
        rules = [ExceptionRule(**rule) for rule in raw_rules]

        # Sort by priority (lower = higher priority)
        rules.sort(key=lambda r: r.priority)

        # Filter to active rules only
        active_rules = [r for r in rules if r.active]

        audit_logger.info(
            f"Exception engine loaded: {len(active_rules)} active rules "
            f"(of {len(rules)} total)"
        )

        return active_rules

    def evaluate(self, message: EDIMessage) -> Optional[ExceptionRule]:
        """
        Evaluate exception rules against a parsed EDI message.

        Rules are checked in priority order. The first matching
        rule wins.

        Args:
            message: Parsed EDI message with customer and country data.

        Returns:
            The matching ExceptionRule, or None if no exception applies.
        """
        for rule in self._rules:
            if self._matches(rule, message):
                audit_logger.info(
                    f"[{message.message_id}] Exception rule matched: "
                    f"'{rule.rule_id}' — {rule.reason}"
                )
                return rule

        return None

    def _matches(self, rule: ExceptionRule, message: EDIMessage) -> bool:
        """
        Check if a single exception rule matches the message.

        All specified criteria must match (AND logic).
        """
        # Match customer name (case-insensitive wildcard)
        if not fnmatch.fnmatch(
            message.customer_name.upper(),
            rule.customer_name_pattern.upper(),
        ):
            return False

        # Match source country (if specified)
        if rule.source_country:
            if message.country_code.upper() != rule.source_country.upper():
                return False

        # Match sales office (if specified)
        if rule.sales_office and message.sales_office_name:
            if not fnmatch.fnmatch(
                message.sales_office_name.upper(),
                rule.sales_office.upper(),
            ):
                return False

        return True

    @property
    def rule_count(self) -> int:
        """Number of active exception rules."""
        return len(self._rules)
