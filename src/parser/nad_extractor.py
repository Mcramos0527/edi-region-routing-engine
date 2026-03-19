"""
NAD (Name and Address) segment extractor.

Parses NAD+PG (Party Going To) and NAD+SO (Sales Office) segments
from tokenized EDIFACT messages to extract customer information
and country codes.
"""

from typing import Optional, List
from dataclasses import dataclass

from src.parser.edi_tokenizer import EDITokenizer


@dataclass
class NADPartyInfo:
    """Extracted data from a NAD segment."""

    qualifier: str          # PG = Party Going To, SO = Sales Office
    party_id: str           # Party identifier (e.g., customer number)
    party_id_scheme: str    # ID scheme (e.g., "91" = assigned by seller)
    party_name: str         # Party name
    country_code: str       # ISO 3166-1 alpha-2 country code
    raw_segment: str        # Original raw segment for audit


class NADExtractor:
    """
    Extracts and parses NAD segments from EDIFACT messages.

    Focuses on two NAD qualifiers:
    - NAD+PG: Party Going To (end customer) — contains the country code
      used for routing.
    - NAD+SO: Sales Office — identifies the selling entity, used for
      exception rule matching.

    EDIFACT NAD+PG format:
        NAD+PG+<party_id>::<scheme>+<name>++++++<country>'

    The country code is the LAST non-empty element before the
    segment terminator.
    """

    @classmethod
    def extract_nad_pg(cls, segments: List[str]) -> Optional[NADPartyInfo]:
        """
        Extract the NAD+PG (Party Going To) segment.

        This is the primary segment for country-based routing.

        Args:
            segments: List of tokenized EDI segments.

        Returns:
            NADPartyInfo with customer data and country code, or None.
        """
        for segment in segments:
            if segment.startswith("NAD+PG"):
                return cls._parse_nad_segment(segment, "PG")
        return None

    @classmethod
    def extract_nad_so(cls, segments: List[str]) -> Optional[NADPartyInfo]:
        """
        Extract the NAD+SO (Sales Office) segment.

        Used for exception rule matching when a customer must be
        routed to a specific entity regardless of country.

        Args:
            segments: List of tokenized EDI segments.

        Returns:
            NADPartyInfo with sales office data, or None.
        """
        for segment in segments:
            if segment.startswith("NAD+SO"):
                return cls._parse_nad_segment(segment, "SO")
        return None

    @classmethod
    def extract_all_nad(cls, segments: List[str]) -> List[NADPartyInfo]:
        """Extract all NAD segments from the message."""
        results = []
        for segment in segments:
            if segment.startswith("NAD+"):
                qualifier = segment[4:6]  # Characters after "NAD+"
                parsed = cls._parse_nad_segment(segment, qualifier)
                if parsed:
                    results.append(parsed)
        return results

    @classmethod
    def _parse_nad_segment(
        cls, segment: str, expected_qualifier: str
    ) -> Optional[NADPartyInfo]:
        """
        Parse a single NAD segment into structured data.

        NAD segment structure:
            NAD+<qualifier>+<id>::<scheme>+<name>++++++<country>

        The country code is extracted from the last non-empty
        element in the segment.
        """
        try:
            elements = EDITokenizer.split_elements(segment)

            # Element 0: "NAD"
            # Element 1: Qualifier (PG, SO, etc.)
            qualifier = elements[1] if len(elements) > 1 else ""

            # Element 2: Party ID with scheme (e.g., "90230774825::91")
            party_id = ""
            party_id_scheme = ""
            if len(elements) > 2:
                id_parts = EDITokenizer.split_sub_elements(elements[2])
                party_id = id_parts[0] if len(id_parts) > 0 else ""
                party_id_scheme = id_parts[2] if len(id_parts) > 2 else ""

            # Element 3: Party name
            party_name = elements[3] if len(elements) > 3 else ""

            # Country code: last non-empty element
            # In NAD+PG format, country is typically the last element
            # NAD+PG+id::91+NAME++++++CC
            country_code = cls._extract_country_code(elements)

            return NADPartyInfo(
                qualifier=qualifier,
                party_id=party_id,
                party_id_scheme=party_id_scheme,
                party_name=party_name,
                country_code=country_code,
                raw_segment=segment,
            )

        except (IndexError, ValueError) as e:
            return None

    @classmethod
    def _extract_country_code(cls, elements: List[str]) -> str:
        """
        Extract the country code from NAD segment elements.

        The country code is the LAST non-empty element in the
        segment. In standard EDIFACT NAD+PG format, this is
        typically position 9 (index 9), but we search backwards
        to handle variable-length segments robustly.
        """
        # Search from the end for the first non-empty element
        for element in reversed(elements):
            stripped = element.strip()
            if stripped and len(stripped) == 2 and stripped.isalpha():
                return stripped.upper()

        return ""
