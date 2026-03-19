"""
Routing decision model.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class RoutingResult(BaseModel):
    """
    Represents the outcome of a routing decision.

    Contains the final region assignment plus metadata about
    how the decision was made (standard mapping vs exception rule).
    """

    message_id: str = Field(description="Source message identifier")
    country_code: str = Field(description="Extracted country code")
    region_code: str = Field(description="Assigned ERP region code")
    entity_name: str = Field(description="Human-readable entity name")
    routing_method: str = Field(
        description="How the route was determined: 'standard', 'exception', or 'fallback'"
    )
    exception_rule_id: Optional[str] = Field(
        default=None, description="Exception rule ID if applied"
    )
    exception_reason: Optional[str] = Field(
        default=None, description="Reason for the exception override"
    )
    customer_name: str = Field(description="Customer name from the EDI message")
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    @property
    def was_exception(self) -> bool:
        return self.routing_method == "exception"

    @property
    def was_fallback(self) -> bool:
        return self.routing_method == "fallback"
