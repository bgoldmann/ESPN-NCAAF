"""ESPN NCAAF Event Odds tool."""

import structlog
from mcp.types import Tool

from ..api import ESPNClient, build_summary_url
from ..cache import CacheManager
from ..errors import ValidationError
from ..utils.validators import validate_event_id

logger = structlog.get_logger(__name__)


def get_event_odds_tool() -> Tool:
    """Get event odds tool definition.

    Returns:
        MCP Tool definition
    """
    return Tool(
        name="espn_ncaaf_event_odds",
        description="Get NCAAF betting odds for a game including moneyline, spread, and over/under. Returns odds from ESPN BET (primary provider). Note: Odds may not be available for all games.",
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


async def espn_ncaaf_event_odds(
    client: ESPNClient,
    cache: CacheManager,
    event_id: str,
) -> dict:
    """Get NCAAF game odds data.

    Args:
        client: ESPN API client
        cache: Cache manager
        event_id: Event/game ID

    Returns:
        Odds data as dictionary

    Raises:
        ValidationError: If input validation fails
    """
    # Validate event ID
    try:
        event_id = validate_event_id(event_id)
    except ValidationError as e:
        raise ValidationError(f"Invalid event_id: {e}") from e

    # Build cache key
    cache_key = cache.get_cache_key("event_odds", event_id=event_id)

    # Check cache
    cached_data = cache.get(cache_key, cache_type="odds")
    if cached_data:
        logger.debug("Cache hit", cache_key=cache_key)
        return cached_data

    # Build URL (odds are in summary endpoint)
    url = build_summary_url(event_id)

    logger.info("Fetching event odds", event_id=event_id, url=url)

    try:
        # Make API request
        response = await client.get(url)

        # Extract odds from response
        odds_data = _extract_odds_from_response(response, event_id)

        # Cache result
        cache.set(cache_key, odds_data, cache_type="odds")

        return odds_data

    except Exception as e:
        logger.error("Error fetching event odds", error=str(e), event_id=event_id, url=url)
        raise


def _extract_odds_from_response(response: dict, event_id: str) -> dict:
    """Extract odds data from summary response.

    Args:
        response: Raw API response
        event_id: Event ID

    Returns:
        Odds data dictionary
    """
    # Try pickcenter first (more detailed odds)
    pickcenter = response.get("pickcenter", [])
    
    # Fallback to odds in competition
    if not pickcenter:
        header = response.get("header", {})
        competition = (
            header.get("competitions", [{}])[0] if header.get("competitions") else {}
        )
        pickcenter = competition.get("odds", [])

    if not pickcenter:
        return {
            "event_id": event_id,
            "bookmakers": [],
            "note": "Odds not available for this game. ESPN BET odds may not be available for all games.",
        }

    bookmakers = []
    for odds_data in pickcenter:
        provider = odds_data.get("provider", {})
        away_odds = odds_data.get("awayTeamOdds", {})
        home_odds = odds_data.get("homeTeamOdds", {})

        bookmaker = {
            "provider": provider.get("name", "ESPN BET"),
            "provider_id": provider.get("id"),
            "spread": odds_data.get("spread"),
            "over_under": odds_data.get("overUnder"),
            "away_team": {
                "moneyline": away_odds.get("moneyLine"),
                "favorite": away_odds.get("favorite", False),
                "underdog": away_odds.get("underdog", False),
            },
            "home_team": {
                "moneyline": home_odds.get("moneyLine"),
                "favorite": home_odds.get("favorite", False),
                "underdog": home_odds.get("underdog", False),
            },
        }

        # Add spread odds if available
        if odds_data.get("details"):
            bookmaker["spread_details"] = odds_data.get("details")

        bookmakers.append(bookmaker)

    return {
        "event_id": event_id,
        "bookmakers": bookmakers,
        "total_providers": len(bookmakers),
        "note": "Odds primarily from ESPN BET. For comprehensive odds from multiple sportsbooks, integrate with The Odds API.",
    }

