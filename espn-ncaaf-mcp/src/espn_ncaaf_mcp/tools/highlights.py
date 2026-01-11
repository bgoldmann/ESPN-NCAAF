"""ESPN NCAAF Highlights tool (Experimental)."""

import structlog
from mcp.types import Tool

from ..api import ESPNClient, build_summary_url
from ..cache import CacheManager
from ..errors import ValidationError
from ..utils.validators import validate_event_id

logger = structlog.get_logger(__name__)


def get_highlights_tool() -> Tool:
    """Get highlights tool definition.

    Returns:
        MCP Tool definition
    """
    return Tool(
        name="espn_ncaaf_highlights",
        description="Get NCAAF game video highlights (EXPERIMENTAL). Returns video clips, thumbnails, and URLs for game highlights. Note: This endpoint may be unstable and highlights may not always be available.",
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


async def espn_ncaaf_highlights(
    client: ESPNClient,
    cache: CacheManager,
    event_id: str,
) -> dict:
    """Get NCAAF game highlights data.

    Args:
        client: ESPN API client
        cache: Cache manager
        event_id: Event/game ID

    Returns:
        Highlights data as dictionary

    Raises:
        ValidationError: If input validation fails
    """
    # Validate event ID
    try:
        event_id = validate_event_id(event_id)
    except ValidationError as e:
        raise ValidationError(f"Invalid event_id: {e}") from e

    # Build cache key
    cache_key = cache.get_cache_key("highlights", event_id=event_id)

    # Check cache
    cached_data = cache.get(cache_key, cache_type="static_data")
    if cached_data:
        logger.debug("Cache hit", cache_key=cache_key)
        return cached_data

    # Build URL (highlights may be in summary or separate endpoint)
    url = build_summary_url(event_id)

    logger.info("Fetching highlights (experimental)", event_id=event_id, url=url)

    try:
        # Make API request
        response = await client.get(url)

        # Extract highlights from response
        highlights_data = _extract_highlights_from_response(response, event_id)

        # Cache result
        cache.set(cache_key, highlights_data, cache_type="static_data")

        return highlights_data

    except Exception as e:
        logger.warning(
            "Error fetching highlights (experimental endpoint)",
            error=str(e),
            event_id=event_id,
            url=url,
        )
        # Return empty result instead of raising error (graceful degradation)
        return {
            "event_id": event_id,
            "videos": [],
            "note": "Highlights not available. This endpoint is experimental and highlights may not be available for all games.",
            "error": str(e),
        }


def _extract_highlights_from_response(response: dict, event_id: str) -> dict:
    """Extract highlights data from response.

    Args:
        response: Raw API response
        event_id: Event ID

    Returns:
        Highlights data dictionary
    """
    videos = []

    # Try multiple locations for video/highlight data
    # ESPN API structure for videos may vary
    videos_data = response.get("videos", [])
    if not videos_data:
        videos_data = response.get("highlights", [])
    if not videos_data:
        # Try in header or competition
        header = response.get("header", {})
        competition = (
            header.get("competitions", [{}])[0] if header.get("competitions") else {}
        )
        videos_data = competition.get("videos", [])

    for video_data in videos_data:
        video = {
            "video_id": video_data.get("id"),
            "title": video_data.get("headline", ""),
            "description": video_data.get("description", ""),
            "duration": video_data.get("duration", {}).get("seconds", 0)
            if video_data.get("duration")
            else None,
            "thumbnail": video_data.get("thumbnail", {}).get("href", "")
            if video_data.get("thumbnail")
            else None,
            "url": video_data.get("links", {}).get("web", {}).get("href", "")
            if video_data.get("links", {}).get("web")
            else video_data.get("url", ""),
            "published_date": video_data.get("published"),
        }
        videos.append(video)

    return {
        "event_id": event_id,
        "videos": videos,
        "total_videos": len(videos),
        "note": "This endpoint is experimental. Highlights may not be available for all games or may be incomplete.",
    }

