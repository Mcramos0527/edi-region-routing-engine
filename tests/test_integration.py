"""
End-to-end integration tests for the full routing pipeline.
"""

import pytest
from src.services.routing_service import RoutingService


def _edi_message(customer_name: str, country: str, sales_office: str = None) -> str:
    """Build a minimal EDI message string."""
    parts = ["UNH+1+INVOIC:D:96A:UN'"]
    if sales_office:
        parts.append(f"NAD+SO+49151000::91+{sales_office}'")
    parts.append(f"NAD+PG+12345::91+{customer_name}++++++{country}'")
    parts.append("UNT+3+1'")
    return "\n".join(parts)


class TestFullPipeline:

    @pytest.fixture
    def service(self):
        return RoutingService()

    @pytest.mark.parametrize(
        "country,expected_region,expected_entity",
        [
            ("FR", "R043", "France Entity"),
            ("DE", "R033", "Germany Entity"),
            ("GB", "R0E5", "UK & Ireland Entity"),
            ("IE", "R0E5", "UK & Ireland Entity"),
            ("IT", "R042", "Italy Entity"),
            ("ES", "R040", "Spain Entity"),
            ("SE", "R022", "Sweden Entity"),
            ("AT", "R010", "Austria Entity"),
            ("BE", "R012", "Belgium Entity"),
            ("NL", "R018", "Netherlands Entity"),
            ("LU", "R012", "Belgium Entity"),
            ("CH", "R011", "Switzerland Entity"),
            ("NO", "R024", "Norway Entity"),
            ("DK", "R023", "Denmark Entity"),
            ("FI", "R019", "Finland Entity"),
            ("PT", "R041", "Portugal Entity"),
            ("CZ", "R044", "Czech Entity"),
            ("CA", "R043", "France Entity"),
        ],
    )
    def test_standard_routing_all_countries(
        self, service, country, expected_region, expected_entity
    ):
        """Every mapped country should route to the correct region."""
        raw = _edi_message(f"CUSTOMER {country}", country)
        result = service.route_message(raw, f"INT-{country}")

        assert result is not None
        assert result.region_code == expected_region
        assert result.entity_name == expected_entity
        assert result.routing_method == "standard"

    def test_exception_routing_poland_to_uk(self, service):
        """Polish customer with UK sales office should route to UK."""
        raw = _edi_message(
            "ACME POLAND SP ZOO", "PL", sales_office="PARTNER_LTD_UK"
        )
        result = service.route_message(raw, "INT-EXC-001")

        assert result is not None
        assert result.region_code == "R0E5"
        assert result.routing_method == "exception"
        assert result.exception_rule_id == "EXC-001"

    def test_fallback_for_unknown_country(self, service):
        """Unknown country code should trigger fallback."""
        raw = _edi_message("MYSTERY CUSTOMER", "XX")
        result = service.route_message(raw, "INT-FALLBACK")

        assert result is not None
        assert result.region_code == "R999"
        assert result.routing_method == "fallback"

    def test_shared_entities(self, service):
        """GB and IE should both route to the same UK & Ireland entity."""
        gb = service.route_message(_edi_message("UK CORP", "GB"), "INT-GB")
        ie = service.route_message(_edi_message("IRISH CORP", "IE"), "INT-IE")

        assert gb.region_code == ie.region_code == "R0E5"
        assert gb.entity_name == ie.entity_name

    def test_shared_entities_belgium_luxembourg(self, service):
        """BE and LU should both route to the Belgium entity."""
        be = service.route_message(_edi_message("BELG CORP", "BE"), "INT-BE")
        lu = service.route_message(_edi_message("LUX CORP", "LU"), "INT-LU")

        assert be.region_code == lu.region_code == "R012"

    def test_batch_processing(self, service):
        """Batch should process multiple messages and return statistics."""
        messages = [
            _edi_message("CUST FR", "FR"),
            _edi_message("CUST DE", "DE"),
            _edi_message("CUST IT", "IT"),
            _edi_message("CUST UNKNOWN", "XX"),
        ]
        results = service.route_batch(messages)
        assert len(results) == 4

        stats = service.get_statistics()
        assert stats["total_processed"] == 4
        assert stats["standard_routing"] == 3
        assert stats["fallback_routing"] == 1

    def test_statistics_empty(self, service):
        stats = service.get_statistics()
        assert stats["total"] == 0
