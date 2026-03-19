"""
Tests for region routing logic.
"""

import pytest
from src.router.region_router import RegionRouter
from src.router.fallback_handler import FallbackHandler


class TestRegionRouter:

    @pytest.fixture
    def router(self):
        return RegionRouter()

    def test_france_routes_to_r043(self, router):
        result = router.lookup("FR")
        assert result == ("R043", "France Entity")

    def test_canada_routes_to_france_entity(self, router):
        """Canada routes to France entity per business rules."""
        result = router.lookup("CA")
        assert result == ("R043", "France Entity")

    def test_germany_routes_to_r033(self, router):
        result = router.lookup("DE")
        assert result == ("R033", "Germany Entity")

    def test_uk_routes_to_r0e5(self, router):
        result = router.lookup("GB")
        assert result == ("R0E5", "UK & Ireland Entity")

    def test_ireland_routes_to_uk_entity(self, router):
        """Ireland shares entity with UK."""
        result = router.lookup("IE")
        assert result == ("R0E5", "UK & Ireland Entity")

    def test_luxembourg_routes_to_belgium_entity(self, router):
        """Luxembourg shares entity with Belgium."""
        result = router.lookup("LU")
        assert result == ("R012", "Belgium Entity")

    def test_unknown_country_returns_none(self, router):
        assert router.lookup("XX") is None
        assert router.lookup("ZZ") is None

    def test_case_insensitive(self, router):
        assert router.lookup("fr") == ("R043", "France Entity")
        assert router.lookup("Fr") == ("R043", "France Entity")

    @pytest.mark.parametrize(
        "country,expected_region",
        [
            ("FR", "R043"), ("CA", "R043"), ("AT", "R010"), ("DE", "R033"),
            ("GB", "R0E5"), ("IE", "R0E5"), ("CZ", "R044"), ("SE", "R022"),
            ("DK", "R023"), ("FI", "R019"), ("NO", "R024"), ("ES", "R040"),
            ("PT", "R041"), ("BE", "R012"), ("NL", "R018"), ("LU", "R012"),
            ("CH", "R011"), ("IT", "R042"),
        ],
    )
    def test_all_18_country_mappings(self, router, country, expected_region):
        result = router.lookup(country)
        assert result is not None
        assert result[0] == expected_region

    def test_supported_countries_count(self, router):
        assert router.country_count == 18

    def test_is_valid_country(self, router):
        assert router.is_valid_country("FR") is True
        assert router.is_valid_country("XX") is False


class TestFallbackHandler:

    def test_fallback_returns_default_region(self):
        handler = FallbackHandler()
        region, entity = handler.handle("XX", "TEST-001")
        assert region == "R999"
        assert "Unassigned" in entity or "Manual" in entity
