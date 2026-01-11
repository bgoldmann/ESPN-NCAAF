"""ESPN NCAAF Schedule tool."""

from typing import Optional

import structlog
from mcp.types import Tool

from ..api import ESPNClient, build_schedule_url
from ..cache import CacheManager
from ..errors import ValidationError
from ..utils.validators import validate_team_id

logger = structlog.get_logger(__name__)


def get_schedule_tool() -> Tool:
    """Get schedule tool definition.

    Returns:
        MCP Tool definition
    """
    return Tool(
        name="espn_ncaaf_schedule",
        description="Get NCAAF team schedule for a season. Returns complete schedule with opponent information, game dates, venues, results (if completed), and conference game flags.",
        inputSchema={
            "type": "object",
            "properties": {
                "team_id": {
                    "type": ["string", "integer"],
                    "description": "Team ID (required)",
                },
                "season": {
                    "type": "integer",
                    "description": "Season year (default: current season)",
                },
                "season_type": {
                    "type": "string",
                    "enum": ["preseason", "regular", "postseason"],
                    "description": "Season type (default: regular)",
                },
            },
            "required": ["team_id"],
        },
    )


async def espn_ncaaf_schedule(
    client: ESPNClient,
    cache: CacheManager,
    team_id: str | int,
    season: Optional[int] = None,
    season_type: Optional[str] = None,
) -> dict:
    """Get NCAAF team schedule data.

    Args:
        client: ESPN API client
        cache: Cache manager
        team_id: Team ID
        season: Season year
        season_type: Season type

    Returns:
        Schedule data as dictionary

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

    # Map season type
    season_type_map = {"preseason": 1, "regular": 2, "postseason": 3}
    season_type_int = season_type_map.get(season_type or "regular", 2)

    # Build cache key
    cache_key = cache.get_cache_key(
        "schedule",
        team_id=normalized_team_id,
        season=season,
        season_type=season_type_int,
    )

    # Check cache
    cached_data = cache.get(cache_key, cache_type="static_data")
    if cached_data:
        logger.debug("Cache hit", cache_key=cache_key)
        return cached_data

    # Build URL
    url = build_schedule_url(
        team_id=normalized_team_id,
        season=season,
        season_type=season_type_int,
    )

    logger.info(
        "Fetching schedule",
        team_id=normalized_team_id,
        season=season,
        season_type=season_type,
        url=url,
    )

    try:
        # Make API request
        response = await client.get(url)

        # Normalize response
        normalized_data = _normalize_schedule_response(
            response, normalized_team_id, season, season_type_int
        )

        # Cache result
        cache.set(cache_key, normalized_data, cache_type="static_data")

        return normalized_data

    except Exception as e:
        logger.error(
            "Error fetching schedule",
            error=str(e),
            team_id=normalized_team_id,
            url=url,
        )
        raise


def _normalize_schedule_response(
    response: dict, team_id: int, season: Optional[int], season_type: int
) -> dict:
    """Normalize ESPN API schedule response.

    Args:
        response: Raw API response
        team_id: Team ID
        season: Season year
        season_type: Season type ID

    Returns:
        Normalized schedule data
    """
    team = response.get("team", {})
    events = response.get("events", [])

    schedule = []
    for event in events:
        competition = (
            event.get("competitions", [{}])[0] if event.get("competitions") else {}
        )
        competitors = competition.get("competitors", [])

        # Find opponent
        opponent = None
        home_away = None
        team_score = None
        opponent_score = None

        for comp in competitors:
            comp_team = comp.get("team", {})
            comp_team_id = comp_team.get("id")
            comp_home_away = comp.get("homeAway", "")
            comp_score = comp.get("score")

            if str(comp_team_id) == str(team_id):
                home_away = comp_home_away
                team_score = comp_score
            else:
                opponent = {
                    "team_id": comp_team_id,
                    "name": comp_team.get("displayName", ""),
                    "abbreviation": comp_team.get("abbreviation", ""),
                }
                opponent_score = comp_score

        # Extract status
        status = competition.get("status", {})
        status_type = status.get("type", {})
        game_status = status_type.get("name", "")
        completed = status_type.get("completed", False)

        # Determine result
        result = None
        if completed and team_score is not None and opponent_score is not None:
            if team_score > opponent_score:
                result = "W"
            elif team_score < opponent_score:
                result = "L"
            else:
                result = "T"

        # Build score string
        score = None
        if team_score is not None and opponent_score is not None:
            if home_away == "home":
                score = f"{opponent_score}-{team_score}"
            else:
                score = f"{team_score}-{opponent_score}"

        # Extract venue
        venue_data = competition.get("venue", {})
        venue_name = venue_data.get("fullName", "") if venue_data else None

        game = {
            "event_id": event.get("id"),
            "date": event.get("date") or competition.get("date"),
            "week": event.get("week", {}).get("number") if event.get("week") else None,
            "opponent": opponent,
            "home_away": home_away,
            "status": game_status,
            "completed": completed,
            "result": result,
            "score": score,
            "team_score": team_score,
            "opponent_score": opponent_score,
            "conference_game": competition.get("conferenceCompetition", False),
            "venue": venue_name,
            "neutral_site": competition.get("neutralSite", False),
        }

        schedule.append(game)

    return {
        "team_id": team_id,
        "team_name": team.get("displayName", ""),
        "abbreviation": team.get("abbreviation", ""),
        "conference": team.get("groups", {}).get("name", "") if team.get("groups") else None,
        "season": season,
        "season_type": _get_season_type_name(season_type),
        "schedule": schedule,
        "total_games": len(schedule),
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

