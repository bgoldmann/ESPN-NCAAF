"""ESPN NCAAF Boxscore tool."""

import structlog
from mcp.types import Tool

from ..api import ESPNClient, build_summary_url
from ..cache import CacheManager
from ..errors import ValidationError
from ..utils.validators import validate_event_id

logger = structlog.get_logger(__name__)


def get_boxscore_tool() -> Tool:
    """Get boxscore tool definition.

    Returns:
        MCP Tool definition
    """
    return Tool(
        name="espn_ncaaf_boxscore",
        description="Get detailed NCAAF player and team statistics from a game. Returns comprehensive boxscore with individual player stats (passing, rushing, receiving, defense) and team statistics.",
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


async def espn_ncaaf_boxscore(
    client: ESPNClient,
    cache: CacheManager,
    event_id: str,
) -> dict:
    """Get NCAAF boxscore data.

    Args:
        client: ESPN API client
        cache: Cache manager
        event_id: Event/game ID

    Returns:
        Boxscore data as dictionary

    Raises:
        ValidationError: If input validation fails
    """
    # Validate event ID
    try:
        event_id = validate_event_id(event_id)
    except ValidationError as e:
        raise ValidationError(f"Invalid event_id: {e}") from e

    # Build cache key
    cache_key = cache.get_cache_key("boxscore", event_id=event_id)

    # Check cache
    cached_data = cache.get(cache_key, cache_type="completed_games")
    if cached_data:
        logger.debug("Cache hit", cache_key=cache_key)
        return cached_data

    # Build URL
    url = build_summary_url(event_id)

    logger.info("Fetching boxscore", event_id=event_id, url=url)

    try:
        # Make API request
        response = await client.get(url)

        # Extract boxscore from response
        boxscore_data = _extract_boxscore_from_response(response, event_id)

        # Cache result
        cache.set(cache_key, boxscore_data, cache_type="completed_games")

        return boxscore_data

    except Exception as e:
        logger.error("Error fetching boxscore", error=str(e), event_id=event_id, url=url)
        raise


def _extract_boxscore_from_response(response: dict, event_id: str) -> dict:
    """Extract boxscore data from summary response.

    Args:
        response: Raw API response
        event_id: Event ID

    Returns:
        Boxscore data dictionary
    """
    boxscore = response.get("boxscore", {})
    header = response.get("header", {})
    competition = (
        header.get("competitions", [{}])[0] if header.get("competitions") else {}
    )
    competitors = competition.get("competitors", [])

    # Create team mapping
    team_mapping = {}
    for comp in competitors:
        team_id = comp.get("id")
        home_away = comp.get("homeAway", "")
        team_data = comp.get("team", {})
        team_mapping[team_id] = {
            "home_away": home_away,
            "name": team_data.get("displayName", ""),
            "abbreviation": team_data.get("abbreviation", ""),
        }

    teams_data = boxscore.get("teams", [])
    teams = []

    for team_data in teams_data:
        team = team_data.get("team", {})
        team_id = team.get("id")
        team_info = team_mapping.get(team_id, {})

        # Extract team statistics
        stats = team_data.get("statistics", [])
        team_stats = {}
        for stat in stats:
            stat_name = stat.get("name", "")
            stat_value = stat.get("value", 0)
            stat_display = stat.get("displayValue", "")

            # Map common stats
            if stat_name == "totalYards":
                team_stats["total_yds"] = stat_value
            elif stat_name == "rushingYards":
                team_stats["rushing_yds"] = stat_value
            elif stat_name == "passingYards":
                team_stats["passing_yds"] = stat_value
            elif stat_name == "firstDowns":
                team_stats["first_downs"] = stat_value
            elif stat_name == "turnovers":
                team_stats["turnovers"] = stat_value
            elif stat_name == "fumblesLost":
                team_stats["fumbles_lost"] = stat_value
            elif stat_name == "interceptions":
                team_stats["interceptions"] = stat_value
            elif stat_name == "penalties":
                team_stats["penalties"] = stat_value
            elif stat_name == "penaltyYards":
                team_stats["penalty_yds"] = stat_value
            elif stat_name == "timeOfPossession":
                team_stats["time_of_possession"] = stat_display
            elif stat_name == "thirdDownEff":
                team_stats["third_down_efficiency"] = stat_display
            elif stat_name == "fourthDownEff":
                team_stats["fourth_down_efficiency"] = stat_display
            elif stat_name == "redZoneEff":
                team_stats["red_zone_efficiency"] = stat_display

        # Extract player statistics
        players_data = boxscore.get("players", [])
        players = []

        for player_group in players_data:
            if player_group.get("team", {}).get("id") != team_id:
                continue

            player_entries = player_group.get("statistics", [])
            for player_entry in player_entries:
                athlete = player_entry.get("athlete", {})
                player_stats = player_entry.get("stats", [])

                # Extract stats by category
                stats_dict = {}
                for stat in player_stats:
                    stat_name = stat.get("name", "")
                    stat_value = stat.get("value", 0)

                    # Passing stats
                    if stat_name == "passingAttempts":
                        stats_dict["pass_att"] = stat_value
                    elif stat_name == "passingCompletions":
                        stats_dict["pass_comp"] = stat_value
                    elif stat_name == "passingYards":
                        stats_dict["pass_yds"] = stat_value
                    elif stat_name == "passingTouchdowns":
                        stats_dict["pass_tds"] = stat_value
                    elif stat_name == "interceptions":
                        stats_dict["pass_int"] = stat_value
                    elif stat_name == "passerRating":
                        stats_dict["pass_rating"] = stat_value

                    # Rushing stats
                    elif stat_name == "rushingAttempts":
                        stats_dict["rush_att"] = stat_value
                    elif stat_name == "rushingYards":
                        stats_dict["rush_yds"] = stat_value
                    elif stat_name == "rushingTouchdowns":
                        stats_dict["rush_tds"] = stat_value
                    elif stat_name == "fumbles":
                        stats_dict["fumbles"] = stat_value

                    # Receiving stats
                    elif stat_name == "receptions":
                        stats_dict["rec"] = stat_value
                    elif stat_name == "receivingYards":
                        stats_dict["rec_yds"] = stat_value
                    elif stat_name == "receivingTouchdowns":
                        stats_dict["rec_tds"] = stat_value

                    # Defense stats
                    elif stat_name == "tackles":
                        stats_dict["tackles"] = stat_value
                    elif stat_name == "sacks":
                        stats_dict["sacks"] = stat_value
                    elif stat_name == "interceptions":
                        stats_dict["def_int"] = stat_value

                if stats_dict:
                    player = {
                        "athlete_id": athlete.get("id"),
                        "name": athlete.get("fullName", athlete.get("displayName", "")),
                        "position": athlete.get("position", {}).get("abbreviation", "")
                        if athlete.get("position")
                        else None,
                        "jersey": athlete.get("jersey", ""),
                        "stats": stats_dict,
                    }
                    players.append(player)

        teams.append(
            {
                "team_id": team_id,
                "team_name": team_info.get("name", ""),
                "abbreviation": team_info.get("abbreviation", ""),
                "home_away": team_info.get("home_away", ""),
                "team_stats": team_stats,
                "players": players,
            }
        )

    return {
        "event_id": event_id,
        "teams": teams,
    }

