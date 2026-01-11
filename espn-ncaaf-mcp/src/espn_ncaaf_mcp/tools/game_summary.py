"""ESPN NCAAF Game Summary aggregator tool."""

import structlog
from mcp.types import Tool

from ..api import ESPNClient, build_summary_url
from ..cache import CacheManager
from ..errors import ValidationError
from ..utils.validators import validate_event_id
from .summary import _normalize_summary_response
from .event_odds import _extract_odds_from_response
from .weather import _extract_weather_from_response

logger = structlog.get_logger(__name__)


def get_game_summary_tool() -> Tool:
    """Get game summary aggregator tool definition.

    Returns:
        MCP Tool definition
    """
    return Tool(
        name="espn_ncaaf_game_summary",
        description="Get unified comprehensive NCAAF game summary combining multiple data sources. Returns aggregated data including score, top performers, weather, odds, and game context. This is an AI-ready comprehensive view of a game.",
        inputSchema={
            "type": "object",
            "properties": {
                "event_id": {
                    "type": "string",
                    "description": "ESPN event/game ID (required)",
                },
            },
            "required": ["event_id"],
        },
    )


async def espn_ncaaf_game_summary(
    client: ESPNClient,
    cache: CacheManager,
    event_id: str,
) -> dict:
    """Get comprehensive game summary aggregating multiple data sources.

    Args:
        client: ESPN API client
        cache: Cache manager
        event_id: Event/game ID

    Returns:
        Comprehensive game summary as dictionary

    Raises:
        ValidationError: If input validation fails
    """
    # Validate event ID
    try:
        event_id = validate_event_id(event_id)
    except ValidationError as e:
        raise ValidationError(f"Invalid event_id: {e}") from e

    # Build cache key
    cache_key = cache.get_cache_key("game_summary", event_id=event_id)

    # Check cache
    cached_data = cache.get(cache_key, cache_type="completed_games")
    if cached_data:
        logger.debug("Cache hit", cache_key=cache_key)
        return cached_data

    # Build URL
    url = build_summary_url(event_id)

    logger.info("Fetching comprehensive game summary", event_id=event_id, url=url)

    try:
        # Make single API request (summary endpoint contains all needed data)
        response = await client.get(url)

        # Aggregate data from multiple sources
        summary_data = _normalize_summary_response(response)
        odds_data = _extract_odds_from_response(response, event_id)
        weather_data = _extract_weather_from_response(response, event_id)

        # Build comprehensive summary
        comprehensive_summary = _build_comprehensive_summary(
            summary_data, odds_data, weather_data
        )

        # Cache result
        cache.set(cache_key, comprehensive_summary, cache_type="completed_games")

        return comprehensive_summary

    except Exception as e:
        logger.error(
            "Error fetching game summary", error=str(e), event_id=event_id, url=url
        )
        raise


def _build_comprehensive_summary(
    summary_data: dict, odds_data: dict, weather_data: dict
) -> dict:
    """Build comprehensive game summary from aggregated data.

    Args:
        summary_data: Normalized summary data
        odds_data: Odds data
        weather_data: Weather data

    Returns:
        Comprehensive summary dictionary
    """
    # Extract top performers
    leaders = summary_data.get("leaders", {})
    top_performers = []

    # Passing leader
    passing_home = leaders.get("passing", {}).get("home")
    passing_away = leaders.get("passing", {}).get("away")
    if passing_home:
        top_performers.append(
            {
                "name": passing_home.get("name", ""),
                "stat": passing_home.get("display_value", ""),
                "category": "passing",
                "team": "home",
            }
        )
    if passing_away:
        top_performers.append(
            {
                "name": passing_away.get("name", ""),
                "stat": passing_away.get("display_value", ""),
                "category": "passing",
                "team": "away",
            }
        )

    # Rushing leader
    rushing_home = leaders.get("rushing", {}).get("home")
    rushing_away = leaders.get("rushing", {}).get("away")
    if rushing_home:
        top_performers.append(
            {
                "name": rushing_home.get("name", ""),
                "stat": rushing_home.get("display_value", ""),
                "category": "rushing",
                "team": "home",
            }
        )
    if rushing_away:
        top_performers.append(
            {
                "name": rushing_away.get("name", ""),
                "stat": rushing_away.get("display_value", ""),
                "category": "rushing",
                "team": "away",
            }
        )

    # Determine winner
    home_team = summary_data.get("home_team", {})
    away_team = summary_data.get("away_team", {})
    home_score = home_team.get("score")
    away_score = away_team.get("score")
    winner = None
    if home_score is not None and away_score is not None:
        if home_score > away_score:
            winner = home_team.get("name", "")
        elif away_score > home_score:
            winner = away_team.get("name", "")

    # Extract odds summary
    odds_summary = None
    if odds_data.get("bookmakers"):
        bookmaker = odds_data.get("bookmakers", [{}])[0]
        odds_summary = {
            "spread": bookmaker.get("spread"),
            "over_under": bookmaker.get("over_under"),
            "home_moneyline": bookmaker.get("home_team", {}).get("moneyline"),
            "away_moneyline": bookmaker.get("away_team", {}).get("moneyline"),
        }

    # Extract weather summary
    weather_summary = None
    if weather_data.get("weather"):
        weather = weather_data.get("weather", {})
        weather_summary = {
            "condition": weather.get("display_name", ""),
            "temperature": weather.get("temperature"),
            "wind_speed": weather.get("wind_speed"),
            "wind_direction": weather.get("wind_direction"),
        }

    return {
        "event_id": summary_data.get("event_id"),
        "sport": "football",
        "league": "college-football",
        "name": summary_data.get("name", ""),
        "date": summary_data.get("date"),
        "week": summary_data.get("season", {}).get("week") if summary_data.get("season") else None,
        "season_type": summary_data.get("season", {}).get("type_name", "")
        if summary_data.get("season")
        else None,
        "game_note": summary_data.get("game_note"),
        "summary": {
            "winner": winner,
            "final_score": summary_data.get("final_score"),
            "home_team": home_team.get("name", ""),
            "away_team": away_team.get("name", ""),
            "top_performers": top_performers,
            "weather": weather_summary,
            "odds": odds_summary,
            "conference_game": summary_data.get("conference_game", False),
            "attendance": summary_data.get("attendance"),
            "venue": summary_data.get("venue", {}).get("name", "")
            if summary_data.get("venue")
            else None,
        },
    }

