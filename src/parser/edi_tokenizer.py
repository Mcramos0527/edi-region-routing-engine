"""
EDI message tokenizer.

Splits raw EDIFACT messages into individual segments
using the standard segment terminator (').
"""

from typing import List


class EDITokenizer:
    """
    Tokenizes raw EDIFACT messages into segments.

    EDIFACT segments are delimited by the apostrophe (') character.
    Each segment contains elements separated by '+' and
    sub-elements separated by ':'.

    Example input:
        UNH+1+INVOIC:D:96A:UN'NAD+PG+12345::91+CUSTOMER++++++FR'

    Example output:
        ["UNH+1+INVOIC:D:96A:UN", "NAD+PG+12345::91+CUSTOMER++++++FR"]
    """

    SEGMENT_TERMINATOR = "'"
    ELEMENT_SEPARATOR = "+"
    SUB_ELEMENT_SEPARATOR = ":"

    @classmethod
    def tokenize(cls, raw_message: str) -> List[str]:
        """
        Split a raw EDI message into individual segments.

        Args:
            raw_message: Raw EDIFACT message string.

        Returns:
            List of segment strings with terminators removed.
        """
        if not raw_message or not raw_message.strip():
            return []

        # Split by segment terminator and clean up
        segments = raw_message.split(cls.SEGMENT_TERMINATOR)

        # Remove empty segments and strip whitespace/newlines
        cleaned = [
            seg.strip()
            for seg in segments
            if seg.strip()
        ]

        return cleaned

    @classmethod
    def split_elements(cls, segment: str) -> List[str]:
        """
        Split a segment into its component elements.

        Args:
            segment: A single EDI segment string.

        Returns:
            List of element strings.
        """
        return segment.split(cls.ELEMENT_SEPARATOR)

    @classmethod
    def split_sub_elements(cls, element: str) -> List[str]:
        """
        Split an element into sub-elements.

        Args:
            element: A single element string.

        Returns:
            List of sub-element strings.
        """
        return element.split(cls.SUB_ELEMENT_SEPARATOR)
