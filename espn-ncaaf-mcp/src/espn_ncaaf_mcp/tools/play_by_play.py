"""ESPN NCAAF Play-by-Play tool."""

import structlog
from mcp.types import Tool

from ..api import ESPNClient, build_summary_url
from ..cache import CacheManager
from ..errors import ValidationError
from ..utils.validators import validate_event_id

logger = structlog.get_logger(__name__)


def get_play_by_play_tool() -> Tool:
    """Get play-by-play tool definition.

    Returns:
        MCP Tool definition
    """
    return Tool(
        name="espn_ncaaf_play_by_play",
        description="Get NCAAF play-by-play data for a game. Returns chronological sequence of plays including drives, scoring plays, timeouts, penalties, and turnovers.",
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


async def espn_ncaaf_play_by_play(
    client: ESPNClient,
    cache: CacheManager,
    event_id: str,
) -> dict:
    """Get NCAAF play-by-play data.

    Args:
        client: ESPN API client
        cache: Cache manager
        event_id: Event/game ID

    Returns:
        Play-by-play data as dictionary

    Raises:
        ValidationError: If input validation fails
    """
    # Validate event ID
    try:
        event_id = validate_event_id(event_id)
    except ValidationError as e:
        raise ValidationError(f"Invalid event_id: {e}") from e

    # Build cache key
    cache_key = cache.get_cache_key("play_by_play", event_id=event_id)

    # Check cache
    cached_data = cache.get(cache_key, cache_type="completed_games")
    if cached_data:
        logger.debug("Cache hit", cache_key=cache_key)
        return cached_data

    # Build URL
    url = build_summary_url(event_id)

    logger.info("Fetching play-by-play", event_id=event_id, url=url)

    try:
        # Make API request
        response = await client.get(url)

        # Extract play-by-play from response
        pbp_data = _extract_play_by_play_from_response(response, event_id)

        # Cache result
        cache.set(cache_key, pbp_data, cache_type="completed_games")

        return pbp_data

    except Exception as e:
        logger.error("Error fetching play-by-play", error=str(e), event_id=event_id, url=url)
        raise


def _extract_play_by_play_from_response(response: dict, event_id: str) -> dict:
    """Extract play-by-play data from summary response.

    Args:
        response: Raw API response
        event_id: Event ID

    Returns:
        Play-by-play data dictionary
    """
    plays = response.get("plays", [])
    header = response.get("header", {})
    competition = (
        header.get("competitions", [{}])[0] if header.get("competitions") else {}
    )

    # Extract drives
    drives_data = response.get("drives", {}).get("previous", [])
    drives = []

    for drive_data in drives_data:
        drive = {
            "drive_id": drive_data.get("id"),
            "team_id": drive_data.get("team", {}).get("id"),
            "team_name": drive_data.get("team", {}).get("displayName", ""),
            "period": drive_data.get("period", {}).get("number"),
            "start_time": drive_data.get("clock", {}).get("displayValue", ""),
            "start_field": drive_data.get("start", {}).get("text", ""),
            "end_field": drive_data.get("end", {}).get("text", ""),
            "plays": drive_data.get("plays", {}).get("count", 0),
            "yards": drive_data.get("yards", 0),
            "time_of_possession": drive_data.get("duration", {}).get("displayValue", ""),
            "result": drive_data.get("result", ""),
            "is_scoring_drive": drive_data.get("isScore", False),
        }
        drives.append(drive)

    # Extract plays
    play_sequence = []
    for play_data in plays:
        play = {
            "play_id": play_data.get("id"),
            "period": play_data.get("period", {}).get("number"),
            "clock": play_data.get("clock", {}).get("displayValue", ""),
            "team_id": play_data.get("team", {}).get("id"),
            "team_name": play_data.get("team", {}).get("displayName", ""),
            "type": play_data.get("type", {}).get("text", ""),
            "text": play_data.get("text", ""),
            "short_text": play_data.get("shortText", ""),
            "scoring_play": play_data.get("scoringPlay", False),
            "scoring_type": play_data.get("scoringType", {}).get("name", "")
            if play_data.get("scoringType")
            else None,
            "points": play_data.get("points", 0),
        }

        # Extract play details
        if play_data.get("statistics"):
            stats = play_data.get("statistics", [{}])[0]
            play["yards_gained"] = stats.get("yards", 0)
            play["down"] = stats.get("down", 0)
            play["distance"] = stats.get("distance", 0)

        play_sequence.append(play)

    return {
        "event_id": event_id,
        "drives": drives,
        "total_drives": len(drives),
        "plays": play_sequence,
        "total_plays": len(play_sequence),
        "scoring_plays": [p for p in play_sequence if p.get("scoring_play")],
    }

