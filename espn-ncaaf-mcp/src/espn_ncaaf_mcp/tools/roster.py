"""ESPN NCAAF Roster tool."""

import structlog
from mcp.types import Tool

from ..api import ESPNClient, build_team_url
from ..cache import CacheManager
from ..errors import ValidationError
from ..utils.validators import validate_team_id

logger = structlog.get_logger(__name__)


def get_roster_tool() -> Tool:
    """Get roster tool definition.

    Returns:
        MCP Tool definition
    """
    return Tool(
        name="espn_ncaaf_roster",
        description="Get NCAAF team player roster. Returns complete roster with player names, positions, jersey numbers, and basic player information.",
        inputSchema={
            "type": "object",
            "properties": {
                "team_id": {
                    "type": ["string", "integer"],
                    "description": "Team ID (required)",
                },
            },
            "required": ["team_id"],
        },
    )


async def espn_ncaaf_roster(
    client: ESPNClient,
    cache: CacheManager,
    team_id: str | int,
) -> dict:
    """Get NCAAF team roster data.

    Args:
        client: ESPN API client
        cache: Cache manager
        team_id: Team ID

    Returns:
        Roster data as dictionary

    Raises:
        ValidationError: If input validation fails
    """
    # Validate team ID
    try:
        normalized_team_id = validate_team_id(team_id)
        if normalized_team_id is None:
            raise ValidationError(f"Invalid team_id: {team_id}")
    except ValidationError as e:
        raise ValidationError(f"Invalid team_id: {e}") from e

    # Build cache key
    cache_key = cache.get_cache_key("roster", team_id=normalized_team_id)

    # Check cache
    cached_data = cache.get(cache_key, cache_type="static_data")
    if cached_data:
        logger.debug("Cache hit", cache_key=cache_key)
        return cached_data

    # Build URL (roster is part of team endpoint)
    url = build_team_url(team_id=normalized_team_id)

    logger.info("Fetching roster", team_id=normalized_team_id, url=url)

    try:
        # Make API request
        response = await client.get(url)

        # Extract roster from response
        roster_data = _extract_roster_from_response(response, normalized_team_id)

        # Cache result
        cache.set(cache_key, roster_data, cache_type="static_data")

        return roster_data

    except Exception as e:
        logger.error(
            "Error fetching roster", error=str(e), team_id=normalized_team_id, url=url
        )
        raise


def _extract_roster_from_response(response: dict, team_id: int) -> dict:
    """Extract roster data from team response.

    Args:
        response: Raw API response
        team_id: Team ID

    Returns:
        Roster data dictionary
    """
    team = response.get("team", response)

    # Extract team info
    team_name = team.get("displayName", "")
    abbreviation = team.get("abbreviation", "")
    conference = (
        team.get("groups", {}).get("name", "") if team.get("groups") else None
    )

    # Extract roster - may be in different locations
    roster = []
    athletes = team.get("athletes", [])

    if not athletes:
        # Try alternative structure
        roster_data = response.get("roster", {})
        athletes = roster_data.get("athletes", [])

    for athlete_data in athletes:
        athlete = athlete_data.get("athlete", athlete_data)
        position = athlete.get("position", {})

        player = {
            "athlete_id": athlete.get("id"),
            "name": athlete.get("fullName", athlete.get("displayName", "")),
            "position": position.get("abbreviation", "") if position else None,
            "jersey": athlete.get("jersey", ""),
            "status": athlete.get("status", {}).get("name", "Active")
            if athlete.get("status")
            else "Active",
        }

        # Extract additional info if available
        if athlete.get("height"):
            player["height"] = athlete.get("height", {}).get("displayValue", "")
        if athlete.get("weight"):
            player["weight"] = athlete.get("weight", {}).get("value")
        if athlete.get("age"):
            player["age"] = athlete.get("age")
        if athlete.get("birthPlace"):
            player["hometown"] = athlete.get("birthPlace", {}).get("displayText", "")

        roster.append(player)

    # Sort roster by position, then jersey number
    roster.sort(
        key=lambda p: (
            p.get("position", "ZZZ"),
            int(p.get("jersey", "999")) if p.get("jersey", "").isdigit() else 999,
        )
    )

    return {
        "team_id": team_id,
        "team_name": team_name,
        "abbreviation": abbreviation,
        "conference": conference,
        "roster": roster,
        "total_players": len(roster),
    }

