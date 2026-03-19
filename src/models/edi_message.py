"""
Parsed EDI message model.
"""

from pydantic import BaseModel, Field
from typing import Optional


class EDIMessage(BaseModel):
    """
    Structured representation of a parsed EDIFACT message.

    Contains the extracted fields needed for region routing.
    """

    message_id: str = Field(description="Unique message identifier")
    customer_id: str = Field(description="Customer party ID from NAD+PG")
    customer_name: str = Field(description="Customer name from NAD+PG")
    country_code: str = Field(
        description="ISO 3166-1 alpha-2 country code from NAD+PG",
        min_length=2,
        max_length=2,
    )
    sales_office_id: Optional[str] = Field(
        default=None, description="Sales office ID from NAD+SO"
    )
    sales_office_name: Optional[str] = Field(
        default=None, description="Sales office name from NAD+SO"
    )
    segment_count: int = Field(description="Total segments in the message")
    raw_nad_pg: str = Field(description="Original NAD+PG segment for audit")
    raw_nad_so: Optional[str] = Field(
        default=None, description="Original NAD+SO segment for audit"
    )
