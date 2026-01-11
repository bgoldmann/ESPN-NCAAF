"""Date utility functions."""

from datetime import datetime, date
from typing import Optional


def parse_date(date_str: Optional[str]) -> Optional[str]:
    """Parse date string to YYYYMMDD format for ESPN API.

    Args:
        date_str: Date string in various formats or "today"

    Returns:
        Date string in YYYYMMDD format or None
    """
    if not date_str or date_str.lower() == "today":
        return get_today_date()

    # Try parsing various date formats
    formats = [
        "%Y-%m-%d",  # 2025-11-22
        "%Y%m%d",  # 20251122
        "%m/%d/%Y",  # 11/22/2025
        "%m-%d-%Y",  # 11-22-2025
    ]

    for fmt in formats:
        try:
            parsed_date = datetime.strptime(date_str, fmt).date()
            return parsed_date.strftime("%Y%m%d")
        except ValueError:
            continue

    raise ValueError(f"Invalid date format: {date_str}")


def format_date(date_obj: date | datetime) -> str:
    """Format date object to YYYYMMDD format.

    Args:
        date_obj: Date or datetime object

    Returns:
        Date string in YYYYMMDD format
    """
    if isinstance(date_obj, datetime):
        date_obj = date_obj.date()
    return date_obj.strftime("%Y%m%d")


def get_today_date() -> str:
    """Get today's date in YYYYMMDD format.

    Returns:
        Today's date in YYYYMMDD format
    """
    return datetime.now().date().strftime("%Y%m%d")

