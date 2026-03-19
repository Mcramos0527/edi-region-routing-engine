"""
Tests for EDI parsing — tokenizer and NAD extractor.
"""

import pytest
from src.parser.edi_tokenizer import EDITokenizer
from src.parser.nad_extractor import NADExtractor
from src.parser.message_parser import MessageParser


class TestEDITokenizer:

    def test_basic_tokenization(self):
        raw = "UNH+1+INVOIC:D:96A:UN'NAD+PG+12345::91+CUSTOMER++++++FR'"
        segments = EDITokenizer.tokenize(raw)
        assert len(segments) == 2
        assert segments[0] == "UNH+1+INVOIC:D:96A:UN"
        assert segments[1] == "NAD+PG+12345::91+CUSTOMER++++++FR"

    def test_multiline_message(self):
        raw = (
            "UNH+1+INVOIC:D:96A:UN'\n"
            "BGM+380+INV-001+9'\n"
            "NAD+PG+12345::91+CUSTOMER++++++DE'\n"
            "UNT+3+1'"
        )
        segments = EDITokenizer.tokenize(raw)
        assert len(segments) == 4

    def test_empty_message(self):
        assert EDITokenizer.tokenize("") == []
        assert EDITokenizer.tokenize("  ") == []

    def test_split_elements(self):
        elements = EDITokenizer.split_elements("NAD+PG+12345::91+CUSTOMER++++++FR")
        assert elements[0] == "NAD"
        assert elements[1] == "PG"

    def test_split_sub_elements(self):
        subs = EDITokenizer.split_sub_elements("12345::91")
        assert subs[0] == "12345"
        assert subs[2] == "91"


class TestNADExtractor:

    def test_extract_nad_pg_country_code(self):
        segments = [
            "UNH+1+INVOIC:D:96A:UN",
            "NAD+PG+90230774825::91+CLOUD SERVICES INC++++++FR",
        ]
        nad = NADExtractor.extract_nad_pg(segments)
        assert nad is not None
        assert nad.country_code == "FR"
        assert nad.qualifier == "PG"
        assert nad.party_name == "CLOUD SERVICES INC"

    def test_extract_nad_pg_germany(self):
        segments = ["NAD+PG+80123456::91+TECHNIK GMBH++++++DE"]
        nad = NADExtractor.extract_nad_pg(segments)
        assert nad.country_code == "DE"

    def test_extract_nad_so(self):
        segments = [
            "NAD+SO+49151000::91+PARTNER_LTD_UK",
            "NAD+PG+100426197::91+ACME POLAND SP ZOO++++++PL",
        ]
        nad_so = NADExtractor.extract_nad_so(segments)
        assert nad_so is not None
        assert nad_so.party_name == "PARTNER_LTD_UK"

    def test_no_nad_pg_returns_none(self):
        segments = ["UNH+1+INVOIC:D:96A:UN", "UNT+1+1"]
        assert NADExtractor.extract_nad_pg(segments) is None

    @pytest.mark.parametrize(
        "country_suffix,expected",
        [
            ("FR", "FR"), ("DE", "DE"), ("GB", "GB"), ("IE", "IE"),
            ("IT", "IT"), ("ES", "ES"), ("AT", "AT"), ("SE", "SE"),
            ("NO", "NO"), ("CH", "CH"), ("BE", "BE"), ("NL", "NL"),
            ("LU", "LU"), ("PT", "PT"), ("DK", "DK"), ("FI", "FI"),
            ("CZ", "CZ"), ("CA", "CA"),
        ],
    )
    def test_all_18_country_codes(self, country_suffix, expected):
        segments = [f"NAD+PG+12345::91+CUSTOMER++++++{country_suffix}"]
        nad = NADExtractor.extract_nad_pg(segments)
        assert nad.country_code == expected


class TestMessageParser:

    def test_parse_full_message(self):
        raw = (
            "UNH+1+INVOIC:D:96A:UN'\n"
            "BGM+380+INV-001+9'\n"
            "NAD+SO+49151000::91+PARTNER_FR'\n"
            "NAD+PG+90230774825::91+CLOUD SERVICES INC++++++FR'\n"
            "UNT+4+1'"
        )
        message = MessageParser.parse(raw, "TEST-001")
        assert message is not None
        assert message.country_code == "FR"
        assert message.customer_name == "CLOUD SERVICES INC"
        assert message.sales_office_name == "PARTNER_FR"

    def test_parse_without_sales_office(self):
        raw = "NAD+PG+12345::91+CUSTOMER DE GMBH++++++DE'"
        message = MessageParser.parse(raw, "TEST-002")
        assert message is not None
        assert message.country_code == "DE"
        assert message.sales_office_name is None

    def test_parse_empty_returns_none(self):
        assert MessageParser.parse("", "TEST-003") is None
