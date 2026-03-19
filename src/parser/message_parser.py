"""
High-level EDI message parser.

Orchestrates tokenization and segment extraction to produce
a structured EDI message model.
"""

from typing import Optional

from src.parser.edi_tokenizer import EDITokenizer
from src.parser.nad_extractor import NADExtractor, NADPartyInfo
from src.models.edi_message import EDIMessage
from src.services.audit_logger import audit_logger


class MessageParser:
    """
    Parses raw EDIFACT messages into structured EDIMessage objects.

    Pipeline:
    1. Tokenize raw message into segments
    2. Extract NAD+PG (customer + country)
    3. Extract NAD+SO (sales office) if present
    4. Build structured EDIMessage
    """

    @classmethod
    def parse(cls, raw_message: str, message_id: str = "") -> Optional[EDIMessage]:
        """
        Parse a raw EDIFACT message into a structured model.

        Args:
            raw_message: Raw EDIFACT message string.
            message_id: Optional identifier for logging.

        Returns:
            Structured EDIMessage or None if parsing fails.
        """
        if not raw_message or not raw_message.strip():
            audit_logger.warning(f"[{message_id}] Empty message received")
            return None

        # Step 1: Tokenize
        segments = EDITokenizer.tokenize(raw_message)
        if not segments:
            audit_logger.warning(f"[{message_id}] No segments found in message")
            return None

        audit_logger.info(f"[{message_id}] Tokenized: {len(segments)} segments")

        # Step 2: Extract NAD+PG (required)
        nad_pg = NADExtractor.extract_nad_pg(segments)
        if not nad_pg:
            audit_logger.warning(f"[{message_id}] No NAD+PG segment found")
            return None

        if not nad_pg.country_code:
            audit_logger.warning(
                f"[{message_id}] NAD+PG found but no country code extracted"
            )
            return None

        # Step 3: Extract NAD+SO (optional — used for exception rules)
        nad_so = NADExtractor.extract_nad_so(segments)

        # Step 4: Build message model
        message = EDIMessage(
            message_id=message_id,
            customer_id=nad_pg.party_id,
            customer_name=nad_pg.party_name,
            country_code=nad_pg.country_code,
            sales_office_id=nad_so.party_id if nad_so else None,
            sales_office_name=nad_so.party_name if nad_so else None,
            segment_count=len(segments),
            raw_nad_pg=nad_pg.raw_segment,
            raw_nad_so=nad_so.raw_segment if nad_so else None,
        )

        audit_logger.info(
            f"[{message_id}] Parsed: customer='{nad_pg.party_name}' "
            f"country={nad_pg.country_code} "
            f"sales_office={nad_so.party_name if nad_so else 'N/A'}"
        )

        return message
