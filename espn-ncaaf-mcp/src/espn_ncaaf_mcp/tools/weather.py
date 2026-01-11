"""ESPN NCAAF Weather tool."""

import structlog
from mcp.types import Tool

from ..api import ESPNClient, build_summary_url
from ..cache import CacheManager
from ..errors import ValidationError
from ..utils.validators import validate_event_id

logger = structlog.get_logger(__name__)


def get_weather_tool() -> Tool:
    """Get weather tool definition.

    Returns:
        MCP Tool definition
    """
    return Tool(
        name="espn_ncaaf_weather",
        description="Get weather conditions for a NCAAF game. Returns temperature, wind speed/direction, and conditions. Note: Weather data is primarily available for outdoor games.",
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


async def espn_ncaaf_weather(
    client: ESPNClient,
    cache: CacheManager,
    event_id: str,
) -> dict:
    """Get NCAAF game weather data.

    Args:
        client: ESPN API client
        cache: Cache manager
        event_id: Event/game ID

    Returns:
        Weather data as dictionary

    Raises:
        ValidationError: If input validation fails
    """
    # Validate event ID
    try:
        event_id = validate_event_id(event_id)
    except ValidationError as e:
        raise ValidationError(f"Invalid event_id: {e}") from e

    # Build cache key
    cache_key = cache.get_cache_key("weather", event_id=event_id)

    # Check cache (use completed games cache since weather doesn't change during game)
    cached_data = cache.get(cache_key, cache_type="completed_games")
    if cached_data:
        logger.debug("Cache hit", cache_key=cache_key)
        return cached_data

    # Build URL (use summary endpoint which contains weather)
    url = build_summary_url(event_id)

    logger.info("Fetching weather data", event_id=event_id, url=url)

    try:
        # Make API request
        response = await client.get(url)

        # Extract weather from response
        weather_data = _extract_weather_from_response(response, event_id)

        # Cache result
        cache.set(cache_key, weather_data, cache_type="completed_games")

        return weather_data

    except Exception as e:
        logger.error("Error fetching weather", error=str(e), event_id=event_id, url=url)
        raise


def _extract_weather_from_response(response: dict, event_id: str) -> dict:
    """Extract weather data from summary response.

    Args:
        response: Raw API response
        event_id: Event ID

    Returns:
        Weather data dictionary
    """
    # Try multiple locations for weather data
    weather_data = response.get("weather")
    if not weather_data:
        weather_data = (
            response.get("header", {})
            .get("competitions", [{}])[0]
            .get("weather", {})
            if response.get("header", {}).get("competitions")
            else {}
        )

    # Extract venue info
    header = response.get("header", {})
    competition = (
        header.get("competitions", [{}])[0] if header.get("competitions") else {}
    )
    venue_data = competition.get("venue", {})

    if not weather_data:
        # No weather data available (likely indoor/dome game)
        return {
            "event_id": event_id,
            "venue": venue_data.get("fullName", "") if venue_data else None,
            "weather": None,
            "note": "Weather data not available. This may be an indoor/dome game.",
        }

    weather = {
        "display_name": weather_data.get("displayName", ""),
        "temperature": weather_data.get("temperature"),
        "high_temperature": weather_data.get("highTemperature"),
        "low_temperature": weather_data.get("lowTemperature"),
        "wind_speed": weather_data.get("windSpeed"),
        "wind_direction": weather_data.get("windDirection"),
        "condition_id": weather_data.get("conditionId"),
    }

    return {
        "event_id": event_id,
        "venue": venue_data.get("fullName", "") if venue_data else None,
        "weather": weather,
        "note": "Weather data primarily available for outdoor games.",
    }

