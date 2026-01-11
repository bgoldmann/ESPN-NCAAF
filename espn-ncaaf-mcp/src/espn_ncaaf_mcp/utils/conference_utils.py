"""Conference utility functions."""

from typing import Optional


# Conference ID mappings
CONFERENCE_IDS: dict[str, int] = {
    "fbs": 80,
    "sec": 1,
    "big ten": 5,
    "bigten": 5,
    "acc": 2,
    "big 12": 4,
    "big12": 4,
    "pac-12": 9,
    "pac12": 9,
    "aac": 151,
    "mountain west": 17,
    "mountainwest": 17,
    "mac": 15,
    "sun belt": 37,
    "sunbelt": 37,
    "conference usa": 12,
    "cusa": 12,
    "independent": 18,
    "ind": 18,
}

CONFERENCE_NAMES: dict[int, str] = {
    80: "FBS",
    1: "SEC",
    5: "Big Ten",
    2: "ACC",
    4: "Big 12",
    9: "Pac-12",
    151: "AAC",
    17: "Mountain West",
    15: "MAC",
    37: "Sun Belt",
    12: "Conference USA",
    18: "Independent",
}


def get_conference_id(conference_identifier: str | int) -> Optional[int]:
    """Get conference ID from various identifier formats.

    Args:
        conference_identifier: Conference ID (int), name, or abbreviation

    Returns:
        Conference ID as integer or None if not found
    """
    if isinstance(conference_identifier, int):
        return conference_identifier

    if isinstance(conference_identifier, str):
        conf_lower = conference_identifier.lower().strip()
        if conf_lower in CONFERENCE_IDS:
            return CONFERENCE_IDS[conf_lower]

        # Try numeric string
        try:
            return int(conference_identifier)
        except ValueError:
            pass

    return None


def get_conference_name(conference_id: int) -> Optional[str]:
    """Get conference name from conference ID.

    Args:
        conference_id: Conference ID

    Returns:
        Conference name or None if not found
    """
    return CONFERENCE_NAMES.get(conference_id)

