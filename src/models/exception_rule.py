"""
Customer exception rule model.
"""

from pydantic import BaseModel, Field
from typing import Optional


class ExceptionRule(BaseModel):
    """
    Defines a customer-level routing override.

    Exception rules are evaluated BEFORE the standard country-to-region
    lookup. They allow specific customers to be routed to a different
    region than their country would normally dictate.

    Use case: A manufacturing plant in Poland that is contractually
    managed by the UK sales entity.
    """

    rule_id: str = Field(description="Unique rule identifier")
    customer_name_pattern: str = Field(
        description="Wildcard pattern to match customer name (e.g., 'ACME POLAND*')"
    )
    source_country: Optional[str] = Field(
        default=None,
        description="Expected country code (for validation, optional)",
    )
    override_region: str = Field(
        description="Region code to use instead of the standard country mapping"
    )
    override_entity: str = Field(
        description="Human-readable entity name for the override region"
    )
    sales_office: Optional[str] = Field(
        default=None,
        description="Sales office pattern to match (optional additional filter)",
    )
    priority: int = Field(
        default=100,
        description="Rule priority (lower = higher priority). Default 100.",
    )
    reason: str = Field(
        description="Business reason for this exception"
    )
    active: bool = Field(
        default=True,
        description="Whether this rule is currently active"
    )
