"""
ISO 3166-1 country code utilities.
"""

# European country codes commonly used in EMEA EDI processing
EMEA_COUNTRY_CODES = {
    "AT": "Austria",
    "BE": "Belgium",
    "CA": "Canada",
    "CH": "Switzerland",
    "CZ": "Czech Republic",
    "DE": "Germany",
    "DK": "Denmark",
    "ES": "Spain",
    "FI": "Finland",
    "FR": "France",
    "GB": "United Kingdom",
    "IE": "Ireland",
    "IT": "Italy",
    "LU": "Luxembourg",
    "NL": "Netherlands",
    "NO": "Norway",
    "PL": "Poland",
    "PT": "Portugal",
    "SE": "Sweden",
}


def is_valid_country_code(code: str) -> bool:
    """Check if a string is a valid 2-letter country code."""
    return (
        isinstance(code, str)
        and len(code) == 2
        and code.isalpha()
    )


def get_country_name(code: str) -> str:
    """Get the country name for a code, or 'Unknown' if not found."""
    return EMEA_COUNTRY_CODES.get(code.upper(), "Unknown")
