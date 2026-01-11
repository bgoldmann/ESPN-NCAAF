"""Input validation functions."""

import re
from typing import Optional

from ..errors import ValidationError


def validate_event_id(event_id: str | int) -> str:
    """Validate and normalize event ID.

    Args:
        event_id: Event/game ID

    Returns:
        Normalized event ID as string

    Raises:
        ValidationError: If event ID is invalid
    """
    if isinstance(event_id, int):
        event_id = str(event_id)

    if not isinstance(event_id, str) or not event_id.strip():
        raise ValidationError("Event ID cannot be empty")

    # Event IDs are typically numeric strings
    if not re.match(r"^\d+$", event_id):
        raise ValidationError(f"Invalid event ID format: {event_id}")

    return event_id.strip()


def validate_team_id(team_id: str | int | None) -> Optional[int]:
    """Validate and normalize team ID.

    Args:
        team_id: Team ID

    Returns:
        Normalized team ID as integer or None

    Raises:
        ValidationError: If team ID is invalid
    """
    if team_id is None:
        return None

    if isinstance(team_id, str):
        try:
            team_id = int(team_id)
        except ValueError:
            raise ValidationError(f"Invalid team ID format: {team_id}")

    if not isinstance(team_id, int) or team_id < 1:
        raise ValidationError(f"Team ID must be a positive integer: {team_id}")

    return team_id


def validate_date(date_str: Optional[str]) -> str:
    """Validate date string format.

    Args:
        date_str: Date string

    Returns:
        Validated date string

    Raises:
        ValidationError: If date format is invalid
    """
    if not date_str:
        raise ValidationError("Date cannot be empty")

    # Allow "today" as a special case
    if date_str.lower() == "today":
        return date_str.lower()

    # Validate YYYYMMDD format
    if re.match(r"^\d{8}$", date_str):
        try:
            from datetime import datetime

            datetime.strptime(date_str, "%Y%m%d")
            return date_str
        except ValueError:
            raise ValidationError(f"Invalid date: {date_str}")

    # Try other formats
    from .date_utils import parse_date

    try:
        return parse_date(date_str)
    except ValueError as e:
        raise ValidationError(f"Invalid date format: {date_str}") from e

