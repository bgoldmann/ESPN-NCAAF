"""ESPN NCAAF Rankings tool."""

from typing import Optional

import structlog
from mcp.types import Tool

from ..api import ESPNClient, build_rankings_url
from ..cache import CacheManager

logger = structlog.get_logger(__name__)


def get_rankings_tool() -> Tool:
    """Get rankings tool definition.

    Returns:
        MCP Tool definition
    """
    return Tool(
        name="espn_ncaaf_rankings",
        description="Get NCAAF team rankings including AP Top 25, Coaches Poll, and College Football Playoff (CFP) Rankings. Returns rankings with team positions, points, and previous rankings.",
        inputSchema={
            "type": "object",
            "properties": {
                "poll_type": {
                    "type": "string",
                    "enum": ["ap", "coaches", "cfp", "all"],
                    "description": "Poll type to retrieve: 'ap' (AP Top 25), 'coaches' (Coaches Poll), 'cfp' (CFP Rankings), or 'all' (default: all)",
                },
            },
        },
    )


async def espn_ncaaf_rankings(
    client: ESPNClient,
    cache: CacheManager,
    poll_type: Optional[str] = None,
) -> dict:
    """Get NCAAF rankings data.

    Args:
        client: ESPN API client
        cache: Cache manager
        poll_type: Poll type filter (ap, coaches, cfp, all)

    Returns:
        Rankings data as dictionary
    """
    # Normalize poll type
    poll_type = (poll_type or "all").lower()

    # Build cache key
    cache_key = cache.get_cache_key("rankings", poll_type=poll_type)

    # Check cache
    cached_data = cache.get(cache_key, cache_type="rankings")
    if cached_data:
        logger.debug("Cache hit", cache_key=cache_key)
        return cached_data

    # Build URL
    url = build_rankings_url()

    logger.info("Fetching rankings", poll_type=poll_type, url=url)

    try:
        # Make API request
        response = await client.get(url)

        # Normalize response
        normalized_data = _normalize_rankings_response(response, poll_type)

        # Cache result
        cache.set(cache_key, normalized_data, cache_type="rankings")

        return normalized_data

    except Exception as e:
        logger.error("Error fetching rankings", error=str(e), poll_type=poll_type, url=url)
        raise


def _normalize_rankings_response(response: dict, poll_type: str) -> dict:
    """Normalize ESPN API rankings response.

    Args:
        response: Raw API response
        poll_type: Poll type filter

    Returns:
        Normalized rankings data
    """
    polls_data = response.get("polls", [])
    polls = []

    poll_type_map = {
        "ap": ["AP Top 25", "AP"],
        "coaches": ["Coaches Poll", "Coaches"],
        "cfp": ["College Football Playoff", "CFP"],
    }

    for poll_data in polls_data:
        poll_name = poll_data.get("name", "")
        poll_id = poll_data.get("id")

        # Filter by poll type if specified
        if poll_type != "all":
            poll_types = poll_type_map.get(poll_type, [])
            if not any(pt in poll_name for pt in poll_types):
                continue

        # Extract rankings
        rankings_data = poll_data.get("ranks", [])
        rankings = []

        for rank_data in rankings_data:
            team = rank_data.get("team", {})
            current_rank = rank_data.get("current")
            previous_rank = rank_data.get("previous")
            points = rank_data.get("points")
            first_place_votes = rank_data.get("firstPlaceVotes")

            ranking = {
                "rank": current_rank,
                "team_id": team.get("id"),
                "team_name": team.get("displayName", ""),
                "abbreviation": team.get("abbreviation", ""),
                "points": points,
                "first_place_votes": first_place_votes,
                "previous_rank": previous_rank,
            }

            # Calculate rank change
            if previous_rank is not None and current_rank is not None:
                rank_change = previous_rank - current_rank
                ranking["rank_change"] = rank_change
                if rank_change > 0:
                    ranking["trend"] = "up"
                elif rank_change < 0:
                    ranking["trend"] = "down"
                else:
                    ranking["trend"] = "same"
            elif current_rank is not None and previous_rank is None:
                ranking["trend"] = "new"

            rankings.append(ranking)

        # Sort by rank
        rankings.sort(key=lambda r: r.get("rank", 999))

        poll_info = {
            "poll_id": poll_id,
            "poll_type": poll_name,
            "poll_abbreviation": _get_poll_abbreviation(poll_name),
            "rankings": rankings,
            "total_ranked_teams": len(rankings),
        }

        polls.append(poll_info)

    return {
        "polls": polls,
        "total_polls": len(polls),
    }


def _get_poll_abbreviation(poll_name: str) -> str:
    """Get poll abbreviation from poll name.

    Args:
        poll_name: Full poll name

    Returns:
        Poll abbreviation
    """
    poll_name_lower = poll_name.lower()
    if "ap" in poll_name_lower or "associated press" in poll_name_lower:
        return "AP"
    elif "coaches" in poll_name_lower:
        return "Coaches"
    elif "cfp" in poll_name_lower or "college football playoff" in poll_name_lower:
        return "CFP"
    else:
        return poll_name

