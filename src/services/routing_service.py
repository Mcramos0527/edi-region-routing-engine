"""
Routing service — orchestrates the full EDI routing pipeline.

Coordinates parsing, exception evaluation, region lookup,
and fallback handling into a single cohesive flow.
"""

from typing import Optional, List

from src.parser.message_parser import MessageParser
from src.router.region_router import RegionRouter
from src.router.exception_engine import ExceptionEngine
from src.router.fallback_handler import FallbackHandler
from src.models.edi_message import EDIMessage
from src.models.routing_result import RoutingResult
from src.services.audit_logger import audit_logger


class RoutingService:
    """
    Orchestrates the complete EDI routing pipeline.

    Pipeline:
    1. Parse raw EDI message → extract customer + country
    2. Check exception rules → customer-level overrides
    3. Standard country lookup → region mapping
    4. Fallback → default region if nothing matches
    5. Log the routing decision
    """

    def __init__(self):
        self.parser = MessageParser()
        self.region_router = RegionRouter()
        self.exception_engine = ExceptionEngine()
        self.fallback_handler = FallbackHandler()
        self._results: List[RoutingResult] = []

    def route_message(self, raw_message: str, message_id: str = "") -> Optional[RoutingResult]:
        """
        Process a raw EDI message through the full routing pipeline.

        Args:
            raw_message: Raw EDIFACT message string.
            message_id: Optional identifier for tracking.

        Returns:
            RoutingResult with the final routing decision, or None on parse failure.
        """
        audit_logger.info(f"[{message_id}] === Starting routing pipeline ===")

        # Step 1: Parse the EDI message
        message = MessageParser.parse(raw_message, message_id)
        if not message:
            audit_logger.error(f"[{message_id}] Pipeline aborted: parsing failed")
            return None

        # Step 2: Check exception rules first
        exception = self.exception_engine.evaluate(message)
        if exception:
            result = RoutingResult(
                message_id=message_id,
                country_code=message.country_code,
                region_code=exception.override_region,
                entity_name=exception.override_entity,
                routing_method="exception",
                exception_rule_id=exception.rule_id,
                exception_reason=exception.reason,
                customer_name=message.customer_name,
            )
            self._results.append(result)
            self._log_result(result)
            return result

        # Step 3: Standard country-to-region lookup
        lookup = self.region_router.lookup(message.country_code)
        if lookup:
            region_code, entity_name = lookup
            result = RoutingResult(
                message_id=message_id,
                country_code=message.country_code,
                region_code=region_code,
                entity_name=entity_name,
                routing_method="standard",
                customer_name=message.customer_name,
            )
            self._results.append(result)
            self._log_result(result)
            return result

        # Step 4: Fallback for unmapped countries
        region_code, entity_name = self.fallback_handler.handle(
            message.country_code, message_id
        )
        result = RoutingResult(
            message_id=message_id,
            country_code=message.country_code,
            region_code=region_code,
            entity_name=entity_name,
            routing_method="fallback",
            customer_name=message.customer_name,
        )
        self._results.append(result)
        self._log_result(result)
        return result

    def route_batch(self, messages: List[str]) -> List[RoutingResult]:
        """Process a batch of EDI messages."""
        results = []
        for i, raw_msg in enumerate(messages):
            msg_id = f"BATCH-{i+1:04d}"
            result = self.route_message(raw_msg, msg_id)
            if result:
                results.append(result)
        return results

    def get_statistics(self) -> dict:
        """Return routing statistics for processed messages."""
        total = len(self._results)
        if total == 0:
            return {"total": 0}

        standard = sum(1 for r in self._results if r.routing_method == "standard")
        exception = sum(1 for r in self._results if r.routing_method == "exception")
        fallback = sum(1 for r in self._results if r.routing_method == "fallback")

        return {
            "total_processed": total,
            "standard_routing": standard,
            "exception_routing": exception,
            "fallback_routing": fallback,
            "standard_pct": round(standard / total * 100, 1),
            "exception_pct": round(exception / total * 100, 1),
            "fallback_pct": round(fallback / total * 100, 1),
        }

    def _log_result(self, result: RoutingResult):
        """Log the routing decision."""
        method_label = result.routing_method.upper()
        extra = ""
        if result.was_exception:
            extra = f" (rule: {result.exception_rule_id} — {result.exception_reason})"

        audit_logger.info(
            f"[{result.message_id}] ROUTED: {result.country_code} → "
            f"{result.region_code} ({result.entity_name}) "
            f"[{method_label}]{extra}"
        )
