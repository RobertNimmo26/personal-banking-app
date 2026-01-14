"""DateTime utility module for consistent timestamp handling.

This module provides centralized functions for ISO 8601 datetime formatting
to ensure consistency across the application.
"""

from datetime import datetime, timezone
from typing import Optional


def now_iso() -> str:
    """Get the current timestamp in ISO 8601 format with UTC timezone.

    Returns:
        str: Current timestamp in format 'YYYY-MM-DDTHH:MM:SS.ffffffZ'

    Example:
        >>> now_iso()
        '2024-01-15T10:30:45.123456Z'
    """
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def parse_iso(iso_string: str) -> Optional[datetime]:
    """Parse an ISO 8601 formatted string into a datetime object.

    Args:
        iso_string: ISO 8601 formatted datetime string

    Returns:
        datetime object or None if parsing fails

    Example:
        >>> parse_iso('2024-01-15T10:30:45.123456Z')
        datetime(2024, 1, 15, 10, 30, 45, 123456, tzinfo=timezone.utc)
    """
    try:
        # Handle both with and without 'Z' suffix
        if iso_string.endswith("Z"):
            iso_string = iso_string[:-1] + "+00:00"
        return datetime.fromisoformat(iso_string)
    except (ValueError, AttributeError):
        return None
