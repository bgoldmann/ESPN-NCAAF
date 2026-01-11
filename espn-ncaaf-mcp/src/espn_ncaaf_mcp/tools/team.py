"""ESPN NCAAF Team tool."""

from typing import Optional

import structlog
from mcp.types import Tool

from ..api import ESPNClient, build_team_url
from ..cache import CacheManager
from ..errors import ValidationError
from ..utils.team_utils import normalize_team_id
from ..utils.validators import validate_team_id

logger = structlog.get_logger(__name__)


def get_team_tool() -> Tool:
    """Get team tool definition.

    Returns:
        MCP Tool definition
    """
    return Tool(
        name="espn_ncaaf_team",
        description="Get NCAAF team metadata and information. Returns team details including name, abbreviation, colors, logos, venue, and conference information. If no team_id is provided, returns all teams.",
        inputSchema={
            "type": "object",
            "properties": {
                "team_id": {
                    "type": ["string", "integer"],
                    "description": "Team ID, team name, or abbreviation (optional - returns all teams if not provided)",
                },
            },
        },
    )


async def espn_ncaaf_team(
    client: ESPNClient,
    cache: CacheManager,
    team_id: Optional[str | int] = None,
) -> dict:
    """Get NCAAF team data.

    Args:
        client: ESPN API client
        cache: Cache manager
        team_id: Team ID, name, or abbreviation (optional)

    Returns:
        Team data as dictionary

    Raises:
        ValidationError: If input validation fails
    """
    # Normalize team ID if provided
    normalized_team_id = None
    if team_id is not None:
        try:
            normalized_team_id = validate_team_id(team_id)
            if normalized_team_id is None:
                # Try to get from team utils
                normalized_team_id = normalize_team_id(team_id)
        except ValidationError as e:
            raise ValidationError(f"Invalid team_id: {e}") from e

    # Build cache key
    cache_key = cache.get_cache_key("team", team_id=normalized_team_id or "all")

    # Check cache
    cached_data = cache.get(cache_key, cache_type="static_data")
    if cached_data:
        logger.debug("Cache hit", cache_key=cache_key)
        return cached_data

    # Build URL
    url = build_team_url(team_id=normalized_team_id)

    logger.info("Fetching team data", team_id=normalized_team_id, url=url)

    try:
        # Make API request
        response = await client.get(url)

        # Normalize response
        normalized_data = _normalize_team_response(response, normalized_team_id)

        # Cache result
        cache.set(cache_key, normalized_data, cache_type="static_data")

        return normalized_data

    except Exception as e:
        logger.error("Error fetching team data", error=str(e), team_id=normalized_team_id, url=url)
        raise


def _normalize_team_response(response: dict, team_id: Optional[int] = None) -> dict:
    """Normalize ESPN API team response.

    Args:
        response: Raw API response
        team_id: Team ID if requesting specific team

    Returns:
        Normalized team data
    """
    # Handle single team response
    if team_id is not None or "id" in response:
        return _normalize_single_team(response)

    # Handle multiple teams response
    teams = response.get("sports", [{}])[0].get("leagues", [{}])[0].get("teams", [])
    if not teams:
        # Try alternative structure
        teams = response.get("teams", [])

    normalized_teams = []
    for team_data in teams:
        team = team_data.get("team", team_data)
        normalized_team = _normalize_single_team_data(team)
        if normalized_team:
            normalized_teams.append(normalized_team)

    return {
        "total_teams": len(normalized_teams),
        "teams": normalized_teams,
    }


def _normalize_single_team(response: dict) -> dict:
    """Normalize single team response.

    Args:
        response: Raw API response

    Returns:
        Normalized team data
    """
    team = response.get("team", response)
    return _normalize_single_team_data(team) or {}


def _normalize_single_team_data(team: dict) -> Optional[dict]:
    """Normalize single team data structure.

    Args:
        team: Team data dictionary

    Returns:
        Normalized team data or None if invalid
    """
    if not team:
        return None

    # Extract venue
    venue_data = team.get("venue", {})
    venue = None
    if venue_data:
        address = venue_data.get("address", {})
        venue = {
            "venue_id": venue_data.get("id"),
            "name": venue_data.get("fullName", ""),
            "city": address.get("city"),
            "state": address.get("state"),
            "capacity": venue_data.get("capacity"),
            "surface": venue_data.get("grass", {}).get("displayValue") if venue_data.get("grass") else None,
            "roof_type": venue_data.get("roofType", {}).get("displayValue") if venue_data.get("roofType") else None,
        }

    # Extract conference/group
    groups = team.get("groups", {})
    conference = None
    if groups:
        conference = {
            "conference_id": groups.get("id"),
            "conference_name": groups.get("name", ""),
            "conference_abbreviation": groups.get("abbreviation", ""),
        }

    # Extract links
    links = team.get("links", [])
    logo = None
    for link in links:
        if link.get("rel", [""])[0] == "logo":
            logo = link.get("href")
            break

    # If no logo in links, try logo field directly
    if not logo:
        logo = team.get("logo")

    return {
        "team_id": team.get("id"),
        "uid": team.get("uid", ""),
        "name": team.get("displayName", ""),
        "location": team.get("location", ""),
        "abbreviation": team.get("abbreviation", ""),
        "short_display_name": team.get("shortDisplayName", ""),
        "color": team.get("color", ""),
        "alternate_color": team.get("alternateColor", ""),
        "logo": logo,
        "venue": venue,
        "conference": conference,
        "is_active": team.get("isActive", True),
    }

