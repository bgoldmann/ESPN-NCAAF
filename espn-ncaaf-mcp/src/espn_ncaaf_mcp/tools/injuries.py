"""ESPN NCAAF Injuries tool (Experimental)."""

from typing import Optional

import structlog
from mcp.types import Tool

from ..api import ESPNClient, build_team_url
from ..cache import CacheManager
from ..errors import ValidationError
from ..utils.validators import validate_team_id

logger = structlog.get_logger(__name__)


def get_injuries_tool() -> Tool:
    """Get injuries tool definition.

    Returns:
        MCP Tool definition
    """
    return Tool(
        name="espn_ncaaf_injuries",
        description="Get NCAAF injury reports for teams/players (EXPERIMENTAL). Returns player injuries with status and dates. Note: This endpoint may be unstable and data may not always be available.",
        inputSchema={
            "type": "object",
            "properties": {
                "team_id": {
                    "type": ["string", "integer"],
                    "description": "Team ID (optional - returns all teams if not provided)",
                },
            },
        },
    )


async def espn_ncaaf_injuries(
    client: ESPNClient,
    cache: CacheManager,
    team_id: Optional[str | int] = None,
) -> dict:
    """Get NCAAF injuries data.

    Args:
        client: ESPN API client
        cache: Cache manager
        team_id: Team ID (optional)

    Returns:
        Injuries data as dictionary

    Raises:
        ValidationError: If input validation fails
    """
    # Normalize team ID if provided
    normalized_team_id = None
    if team_id is not None:
        try:
            normalized_team_id = validate_team_id(team_id)
        except ValidationError as e:
            raise ValidationError(f"Invalid team_id: {e}") from e

    # Build cache key
    cache_key = cache.get_cache_key("injuries", team_id=normalized_team_id or "all")

    # Check cache
    cached_data = cache.get(cache_key, cache_type="static_data")
    if cached_data:
        logger.debug("Cache hit", cache_key=cache_key)
        return cached_data

    # Try to get injuries from team endpoint
    # Note: ESPN may not have a dedicated injuries endpoint for NCAAF
    # This is experimental and may need to be extracted from other endpoints
    url = build_team_url(team_id=normalized_team_id)

    logger.info("Fetching injuries (experimental)", team_id=normalized_team_id, url=url)

    try:
        # Make API request
        response = await client.get(url)

        # Try to extract injuries (may not be available)
        injuries_data = _extract_injuries_from_response(response, normalized_team_id)

        # Cache result
        cache.set(cache_key, injuries_data, cache_type="static_data")

        return injuries_data

    except Exception as e:
        logger.warning(
            "Error fetching injuries (experimental endpoint)",
            error=str(e),
            team_id=normalized_team_id,
            url=url,
        )
        # Return empty result instead of raising error (graceful degradation)
        return {
            "team_id": normalized_team_id,
            "injuries": [],
            "note": "Injury data not available. This endpoint is experimental and may not be available for all teams or games.",
            "error": str(e),
        }


def _extract_injuries_from_response(
    response: dict, team_id: Optional[int]
) -> dict:
    """Extract injuries data from response.

    Args:
        response: Raw API response
        team_id: Team ID

    Returns:
        Injuries data dictionary
    """
    # ESPN API structure for injuries may vary
    # This is a placeholder implementation
    # In practice, injuries may be in team endpoint, news, or separate endpoint

    injuries = []

    # Try to find injuries in various locations
    team = response.get("team", response)

    # Check for injury-related data
    # This is experimental - actual structure may differ
    if team.get("injuries"):
        for injury_data in team.get("injuries", []):
            athlete = injury_data.get("athlete", {})
            injury = {
                "player_name": athlete.get("fullName", athlete.get("displayName", "")),
                "player_id": athlete.get("id"),
                "position": athlete.get("position", {}).get("abbreviation", "")
                if athlete.get("position")
                else None,
                "injury": injury_data.get("injury", {}).get("description", ""),
                "status": injury_data.get("status", {}).get("name", ""),
                "date": injury_data.get("date"),
            }
            injuries.append(injury)

    team_name = team.get("displayName", "") if team_id else None

    return {
        "team_id": team_id,
        "team_name": team_name,
        "injuries": injuries,
        "total_injuries": len(injuries),
        "note": "This endpoint is experimental. Injury data may not be available for all teams or may be incomplete.",
    }

