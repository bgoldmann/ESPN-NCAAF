"""ESPN NCAAF Standings tool."""

from typing import Optional

import structlog
from mcp.types import Tool

from ..api import ESPNClient, build_standings_url
from ..cache import CacheManager
from ..errors import ValidationError
from ..utils.conference_utils import get_conference_id
from ..utils.validators import validate_team_id

logger = structlog.get_logger(__name__)


def get_standings_tool() -> Tool:
    """Get standings tool definition.

    Returns:
        MCP Tool definition
    """
    return Tool(
        name="espn_ncaaf_standings",
        description="Get NCAAF conference standings and team records. Returns standings with win-loss records, conference records, home/away records, and points for/against. Can filter by conference.",
        inputSchema={
            "type": "object",
            "properties": {
                "season": {
                    "type": "integer",
                    "description": "Season year (default: current season)",
                },
                "season_type": {
                    "type": "string",
                    "enum": ["preseason", "regular", "postseason"],
                    "description": "Season type (default: regular)",
                },
                "conference_id": {
                    "type": ["string", "integer"],
                    "description": "Conference/group ID or name to filter by (optional)",
                },
            },
        },
    )


async def espn_ncaaf_standings(
    client: ESPNClient,
    cache: CacheManager,
    season: Optional[int] = None,
    season_type: Optional[str] = None,
    conference_id: Optional[str | int] = None,
) -> dict:
    """Get NCAAF standings data.

    Args:
        client: ESPN API client
        cache: Cache manager
        season: Season year
        season_type: Season type (preseason, regular, postseason)
        conference_id: Conference/group ID or name

    Returns:
        Standings data as dictionary

    Raises:
        ValidationError: If input validation fails
    """
    # Normalize conference ID if provided
    normalized_conference_id = None
    if conference_id is not None:
        normalized_conference_id = get_conference_id(conference_id)
        if normalized_conference_id is None:
            logger.warning("Invalid conference_id, ignoring", conference_id=conference_id)

    # Map season type
    season_type_map = {"preseason": 1, "regular": 2, "postseason": 3}
    season_type_int = season_type_map.get(season_type or "regular", 2)

    # Build cache key
    cache_key = cache.get_cache_key(
        "standings",
        season=season,
        season_type=season_type_int,
        conference_id=normalized_conference_id,
    )

    # Check cache
    cached_data = cache.get(cache_key, cache_type="standings")
    if cached_data:
        logger.debug("Cache hit", cache_key=cache_key)
        return cached_data

    # Build URL
    url = build_standings_url(
        season=season,
        season_type=season_type_int,
        conference_id=normalized_conference_id,
    )

    logger.info("Fetching standings", season=season, season_type=season_type, url=url)

    try:
        # Make API request
        response = await client.get(url)

        # Normalize response
        normalized_data = _normalize_standings_response(response, season, season_type_int)

        # Cache result
        cache.set(cache_key, normalized_data, cache_type="standings")

        return normalized_data

    except Exception as e:
        logger.error("Error fetching standings", error=str(e), url=url)
        raise


def _normalize_standings_response(
    response: dict, season: Optional[int], season_type: int
) -> dict:
    """Normalize ESPN API standings response.

    Args:
        response: Raw API response
        season: Season year
        season_type: Season type ID

    Returns:
        Normalized standings data
    """
    children = response.get("children", [])
    conferences = []

    for child in children:
        # Extract conference/group info
        group = child.get("group", {})
        conference_id = group.get("id")
        conference_name = group.get("name", "")

        # Extract teams
        teams_data = child.get("standings", {}).get("entries", [])
        teams = []

        for team_entry in teams_data:
            team = team_entry.get("team", {})
            stats = team_entry.get("stats", [])

            # Extract records
            overall_record = None
            conference_record = None
            home_record = None
            away_record = None
            points_for = None
            points_against = None

            for stat in stats:
                stat_type = stat.get("type", "")
                stat_value = stat.get("value", 0)

                if stat_type == "wins" and stat.get("name") == "overall":
                    # Find corresponding losses
                    losses = next(
                        (
                            s.get("value", 0)
                            for s in stats
                            if s.get("type") == "losses" and s.get("name") == "overall"
                        ),
                        0,
                    )
                    overall_record = {"wins": stat_value, "losses": losses}
                    if stat_value + losses > 0:
                        overall_record["win_percentage"] = round(
                            stat_value / (stat_value + losses), 3
                        )

                elif stat_type == "wins" and stat.get("name") == "vs Conf":
                    losses = next(
                        (
                            s.get("value", 0)
                            for s in stats
                            if s.get("type") == "losses" and s.get("name") == "vs Conf"
                        ),
                        0,
                    )
                    conference_record = {"wins": stat_value, "losses": losses}
                    if stat_value + losses > 0:
                        conference_record["win_percentage"] = round(
                            stat_value / (stat_value + losses), 3
                        )

                elif stat_type == "wins" and stat.get("name") == "home":
                    losses = next(
                        (
                            s.get("value", 0)
                            for s in stats
                            if s.get("type") == "losses" and s.get("name") == "home"
                        ),
                        0,
                    )
                    home_record = {"wins": stat_value, "losses": losses}

                elif stat_type == "wins" and stat.get("name") == "away":
                    losses = next(
                        (
                            s.get("value", 0)
                            for s in stats
                            if s.get("type") == "losses" and s.get("name") == "away"
                        ),
                        0,
                    )
                    away_record = {"wins": stat_value, "losses": losses}

                elif stat_type == "pointsFor":
                    points_for = stat_value

                elif stat_type == "pointsAgainst":
                    points_against = stat_value

            team_info = {
                "team_id": team.get("id"),
                "team_name": team.get("displayName", ""),
                "abbreviation": team.get("abbreviation", ""),
                "overall_record": overall_record,
                "conference_record": conference_record,
                "home_record": home_record,
                "away_record": away_record,
                "points_for": points_for,
                "points_against": points_against,
            }

            # Calculate point differential
            if points_for is not None and points_against is not None:
                team_info["point_differential"] = points_for - points_against

            teams.append(team_info)

        # Sort teams by win percentage (conference record, then overall)
        teams.sort(
            key=lambda t: (
                t.get("conference_record", {}).get("win_percentage", 0)
                if t.get("conference_record")
                else 0,
                t.get("overall_record", {}).get("win_percentage", 0)
                if t.get("overall_record")
                else 0,
            ),
            reverse=True,
        )

        conferences.append(
            {
                "conference_id": conference_id,
                "conference_name": conference_name,
                "teams": teams,
                "total_teams": len(teams),
            }
        )

    return {
        "season": season,
        "season_type": _get_season_type_name(season_type),
        "conferences": conferences,
        "total_conferences": len(conferences),
    }


def _get_season_type_name(season_type: int) -> str:
    """Get season type name from ID.

    Args:
        season_type: Season type ID

    Returns:
        Season type name
    """
    season_types = {
        1: "preseason",
        2: "regular",
        3: "postseason",
    }
    return season_types.get(season_type, "regular")

