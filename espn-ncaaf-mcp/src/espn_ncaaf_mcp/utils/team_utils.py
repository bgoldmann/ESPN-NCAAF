"""Team utility functions."""

from typing import Optional


# Common FBS team ID mappings
TEAM_IDS: dict[str, int] = {
    "alabama": 2,
    "ala": 2,
    "auburn": 130,
    "aub": 130,
    "georgia": 61,
    "uga": 61,
    "ohio state": 194,
    "ohio st": 194,
    "michigan": 130,
    "mich": 130,
    "texas": 251,
    "tex": 251,
    "oklahoma": 201,
    "okla": 201,
    "clemson": 228,
    "clem": 228,
    "notre dame": 87,
    "nd": 87,
    "lsu": 99,
    "florida": 57,
    "fla": 57,
    "tennessee": 263,
    "tenn": 263,
}

TEAM_NAMES: dict[int, str] = {
    2: "Alabama Crimson Tide",
    130: "Auburn Tigers",
    61: "Georgia Bulldogs",
    194: "Ohio State Buckeyes",
    251: "Texas Longhorns",
    201: "Oklahoma Sooners",
    228: "Clemson Tigers",
    87: "Notre Dame Fighting Irish",
    99: "LSU Tigers",
    57: "Florida Gators",
    263: "Tennessee Volunteers",
}


def get_team_id(team_identifier: str | int) -> Optional[int]:
    """Get team ID from various identifier formats.

    Args:
        team_identifier: Team ID (int), team name, or abbreviation

    Returns:
        Team ID as integer or None if not found
    """
    if isinstance(team_identifier, int):
        return team_identifier

    if isinstance(team_identifier, str):
        # Try direct lookup
        team_lower = team_identifier.lower().strip()
        if team_lower in TEAM_IDS:
            return TEAM_IDS[team_lower]

        # Try numeric string
        try:
            return int(team_identifier)
        except ValueError:
            pass

    return None


def get_team_name(team_id: int) -> Optional[str]:
    """Get team name from team ID.

    Args:
        team_id: Team ID

    Returns:
        Team name or None if not found
    """
    return TEAM_NAMES.get(team_id)


def normalize_team_id(team_identifier: str | int | None) -> Optional[int]:
    """Normalize team identifier to team ID.

    Args:
        team_identifier: Team ID, name, or abbreviation

    Returns:
        Normalized team ID or None
    """
    if team_identifier is None:
        return None

    return get_team_id(team_identifier)

