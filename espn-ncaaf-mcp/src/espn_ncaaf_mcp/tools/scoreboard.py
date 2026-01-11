"""ESPN NCAAF Scoreboard tool."""

from typing import Optional

import structlog
from mcp.types import Tool

from ..api import ESPNClient, build_scoreboard_url
from ..cache import CacheManager
from ..errors import ValidationError
from ..utils.date_utils import parse_date
from ..utils.validators import validate_date

logger = structlog.get_logger(__name__)


def get_scoreboard_tool() -> Tool:
    """Get scoreboard tool definition.

    Returns:
        MCP Tool definition
    """
    return Tool(
        name="espn_ncaaf_scoreboard",
        description="Get NCAAF games with scores and statuses for a specific date or week. Returns game information including teams, scores, status, venue, weather, and basic odds.",
        inputSchema={
            "type": "object",
            "properties": {
                "date": {
                    "type": "string",
                    "description": "Date in YYYY-MM-DD format or 'today' (default: today)",
                },
                "week": {
                    "type": "integer",
                    "description": "Week number (1-15+)",
                },
                "season_type": {
                    "type": "string",
                    "enum": ["preseason", "regular", "postseason"],
                    "description": "Season type (default: regular)",
                },
                "conference_id": {
                    "type": "integer",
                    "description": "Conference/group ID to filter by",
                },
            },
        },
    )


async def espn_ncaaf_scoreboard(
    client: ESPNClient,
    cache: CacheManager,
    date: Optional[str] = None,
    week: Optional[int] = None,
    season_type: Optional[str] = None,
    conference_id: Optional[int] = None,
) -> dict:
    """Get NCAAF scoreboard data.

    Args:
        client: ESPN API client
        cache: Cache manager
        date: Date in YYYY-MM-DD format or 'today'
        week: Week number
        season_type: Season type (preseason, regular, postseason)
        conference_id: Conference/group ID

    Returns:
        Scoreboard data as dictionary

    Raises:
        ValidationError: If input validation fails
    """
    # Validate inputs
    if date:
        try:
            date = validate_date(date)
        except ValidationError as e:
            raise ValidationError(f"Invalid date: {e}") from e

    # Determine cache type based on date
    cache_type = "live_games" if (not date or date == "today") else "completed_games"

    # Build cache key
    cache_key = cache.get_cache_key(
        "scoreboard", date=date, week=week, season_type=season_type, conference_id=conference_id
    )

    # Check cache
    cached_data = cache.get(cache_key, cache_type=cache_type)
    if cached_data:
        logger.debug("Cache hit", cache_key=cache_key)
        return cached_data

    # Build URL
    season_type_map = {"preseason": 1, "regular": 2, "postseason": 3}
    season_type_int = season_type_map.get(season_type or "regular", 2)

    url = build_scoreboard_url(
        date=date,
        week=week,
        season_type=season_type_int,
        conference_id=conference_id,
    )

    logger.info("Fetching scoreboard", url=url)

    try:
        # Make API request
        response = await client.get(url)

        # Normalize response
        normalized_data = _normalize_scoreboard_response(response)

        # Cache result
        cache.set(cache_key, normalized_data, cache_type=cache_type)

        return normalized_data

    except Exception as e:
        logger.error("Error fetching scoreboard", error=str(e), url=url)
        raise


def _normalize_scoreboard_response(response: dict) -> dict:
    """Normalize ESPN API scoreboard response.

    Args:
        response: Raw API response

    Returns:
        Normalized scoreboard data
    """
    events = response.get("events", [])
    season = response.get("season", {})
    day = response.get("day", {})

    games = []
    for event in events:
        competition = event.get("competitions", [{}])[0] if event.get("competitions") else {}
        competitors = competition.get("competitors", [])

        # Extract teams
        home_team = None
        away_team = None
        for comp in competitors:
            if comp.get("homeAway") == "home":
                home_team = {
                    "team_id": comp.get("id"),
                    "name": comp.get("team", {}).get("displayName", ""),
                    "abbreviation": comp.get("team", {}).get("abbreviation", ""),
                    "score": comp.get("score"),
                }
            elif comp.get("homeAway") == "away":
                away_team = {
                    "team_id": comp.get("id"),
                    "name": comp.get("team", {}).get("displayName", ""),
                    "abbreviation": comp.get("team", {}).get("abbreviation", ""),
                    "score": comp.get("score"),
                }

        # Extract status
        status = competition.get("status", {})
        status_type = status.get("type", {})
        game_status = {
            "type": status_type.get("name", ""),
            "detail": status_type.get("detail", ""),
            "short_detail": status_type.get("shortDetail", ""),
            "completed": status_type.get("completed", False),
            "period": status.get("period"),
            "clock": status.get("displayClock"),
        }

        # Extract venue
        venue_data = competition.get("venue", {})
        venue = None
        if venue_data:
            venue = {
                "venue_id": venue_data.get("id"),
                "name": venue_data.get("fullName", ""),
                "city": venue_data.get("address", {}).get("city"),
                "state": venue_data.get("address", {}).get("state"),
            }

        # Extract weather
        weather_data = event.get("weather", {})
        weather = None
        if weather_data:
            weather = {
                "display_name": weather_data.get("displayName", ""),
                "temperature": weather_data.get("temperature"),
                "high_temperature": weather_data.get("highTemperature"),
                "low_temperature": weather_data.get("lowTemperature"),
                "wind_speed": weather_data.get("windSpeed"),
                "wind_direction": weather_data.get("windDirection"),
                "condition_id": weather_data.get("conditionId"),
            }

        # Extract basic odds
        odds_data = competition.get("odds", [{}])[0] if competition.get("odds") else {}
        odds = None
        if odds_data:
            odds = {
                "provider": odds_data.get("provider", {}).get("name", "ESPN BET"),
                "spread": odds_data.get("spread"),
                "over_under": odds_data.get("overUnder"),
            }

        game = {
            "event_id": event.get("id"),
            "name": event.get("name", ""),
            "date": event.get("date"),
            "status": game_status,
            "home_team": home_team,
            "away_team": away_team,
            "venue": venue,
            "weather": weather,
            "odds": odds,
            "conference_game": competition.get("conferenceCompetition", False),
            "attendance": competition.get("attendance"),
        }

        # Add week and season info if available
        if season:
            game["season"] = {
                "year": season.get("year"),
                "type": season.get("type"),
            }

        games.append(game)

    return {
        "date": day.get("date") if day else None,
        "season": season,
        "games": games,
        "total_games": len(games),
    }

