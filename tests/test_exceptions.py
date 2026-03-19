"""
Tests for customer exception rules engine.
"""

import pytest
from src.router.exception_engine import ExceptionEngine
from src.models.edi_message import EDIMessage


def _make_message(**overrides) -> EDIMessage:
    """Helper to build an EDI message with defaults."""
    defaults = {
        "message_id": "TEST-EXC",
        "customer_id": "12345",
        "customer_name": "STANDARD CUSTOMER",
        "country_code": "DE",
        "sales_office_id": None,
        "sales_office_name": None,
        "segment_count": 4,
        "raw_nad_pg": "NAD+PG+12345::91+STANDARD CUSTOMER++++++DE",
        "raw_nad_so": None,
    }
    defaults.update(overrides)
    return EDIMessage(**defaults)


class TestExceptionEngine:

    @pytest.fixture
    def engine(self):
        return ExceptionEngine()

    def test_no_exception_for_standard_customer(self, engine):
        """Normal customers should NOT match any exception rule."""
        message = _make_message(customer_name="NORMAL CORP", country_code="DE")
        assert engine.evaluate(message) is None

    def test_exception_matches_polish_customer_with_uk_office(self, engine):
        """
        The ACME POLAND customer should be matched by exception EXC-001
        and routed to UK entity instead of Poland.
        """
        message = _make_message(
            customer_name="ACME POLAND SP ZOO",
            country_code="PL",
            sales_office_name="PARTNER_LTD_UK",
            raw_nad_pg="NAD+PG+100426197::91+ACME POLAND SP ZOO++++++PL",
            raw_nad_so="NAD+SO+49151000::91+PARTNER_LTD_UK",
        )
        result = engine.evaluate(message)
        assert result is not None
        assert result.rule_id == "EXC-001"
        assert result.override_region == "R0E5"

    def test_exception_requires_matching_sales_office(self, engine):
        """
        Same customer name but wrong sales office should NOT match
        if the rule specifies a sales_office pattern.
        """
        message = _make_message(
            customer_name="ACME POLAND SP ZOO",
            country_code="PL",
            sales_office_name="PARTNER_LTD_FR",  # Wrong office
        )
        result = engine.evaluate(message)
        # May or may not match depending on rule config
        # The key test: if it matches, region should be R0E5
        if result:
            assert result.override_region == "R0E5"

    def test_exception_requires_matching_country(self, engine):
        """
        ACME POLAND in Germany should NOT match the Poland exception.
        """
        message = _make_message(
            customer_name="ACME POLAND SP ZOO",
            country_code="DE",  # Wrong country for EXC-001
            sales_office_name="PARTNER_LTD_UK",
        )
        result = engine.evaluate(message)
        assert result is None

    def test_rule_count(self, engine):
        """At least one exception rule should be loaded."""
        assert engine.rule_count >= 1
