"""ESPN NCAAF Summary tool."""

import structlog
from mcp.types import Tool

from ..api import ESPNClient, build_summary_url
from ..cache import CacheManager
from ..errors import ValidationError
from ..utils.validators import validate_event_id

logger = structlog.get_logger(__name__)


def get_summary_tool() -> Tool:
    """Get summary tool definition.

    Returns:
        MCP Tool definition
    """
    return Tool(
        name="espn_ncaaf_summary",
        description="Get detailed NCAAF game summary including team stats, player leaders, weather, odds, and game information. Returns comprehensive game data for analysis.",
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


async def espn_ncaaf_summary(
    client: ESPNClient,
    cache: CacheManager,
    event_id: str,
) -> dict:
    """Get NCAAF game summary data.

    Args:
        client: ESPN API client
        cache: Cache manager
        event_id: Event/game ID

    Returns:
        Summary data as dictionary

    Raises:
        ValidationError: If input validation fails
    """
    # Validate event ID
    try:
        event_id = validate_event_id(event_id)
    except ValidationError as e:
        raise ValidationError(f"Invalid event_id: {e}") from e

    # Determine cache type (check if game is completed)
    # For now, use completed_games cache (we can enhance this later)
    cache_type = "completed_games"

    # Build cache key
    cache_key = cache.get_cache_key("summary", event_id=event_id)

    # Check cache
    cached_data = cache.get(cache_key, cache_type=cache_type)
    if cached_data:
        logger.debug("Cache hit", cache_key=cache_key)
        return cached_data

    # Build URL
    url = build_summary_url(event_id)

    logger.info("Fetching game summary", event_id=event_id, url=url)

    try:
        # Make API request
        response = await client.get(url)

        # Normalize response
        normalized_data = _normalize_summary_response(response)

        # Cache result
        cache.set(cache_key, normalized_data, cache_type=cache_type)

        return normalized_data

    except Exception as e:
        logger.error("Error fetching summary", error=str(e), event_id=event_id, url=url)
        raise


def _normalize_summary_response(response: dict) -> dict:
    """Normalize ESPN API summary response.

    Args:
        response: Raw API response

    Returns:
        Normalized summary data
    """
    header = response.get("header", {})
    competition = (
        header.get("competitions", [{}])[0] if header.get("competitions") else {}
    )
    competitors = competition.get("competitors", [])

    # Extract teams and scores
    home_team = None
    away_team = None
    home_score = None
    away_score = None

    for comp in competitors:
        team_data = comp.get("team", {})
        score = comp.get("score")
        home_away = comp.get("homeAway", "")

        team_info = {
            "team_id": comp.get("id"),
            "name": team_data.get("displayName", ""),
            "abbreviation": team_data.get("abbreviation", ""),
            "location": team_data.get("location", ""),
            "score": score,
        }

        if home_away == "home":
            home_team = team_info
            home_score = score
        elif home_away == "away":
            away_team = team_info
            away_score = score

    # Build final score string
    final_score = None
    if home_score is not None and away_score is not None:
        final_score = f"{away_score}-{home_score}"  # Away-Home format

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

    # Extract game note
    game_note = header.get("gameNote")

    # Extract leaders
    leaders_data = competition.get("leaders", [])
    leaders = _extract_leaders(leaders_data, competitors)

    # Extract team stats from boxscore
    boxscore = response.get("boxscore", {})
    team_stats = _extract_team_stats(boxscore, competitors)

    # Extract venue
    venue_data = competition.get("venue", {})
    venue = None
    if venue_data:
        address = venue_data.get("address", {})
        venue = {
            "venue_id": venue_data.get("id"),
            "name": venue_data.get("fullName", ""),
            "city": address.get("city"),
            "state": address.get("state"),
            "capacity": venue_data.get("capacity"),
        }

    # Extract weather
    weather_data = response.get("weather") or competition.get("weather")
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

    # Extract odds
    pickcenter = response.get("pickcenter", [])
    odds = None
    if pickcenter:
        odds_data = pickcenter[0]
        away_odds = odds_data.get("awayTeamOdds", {})
        home_odds = odds_data.get("homeTeamOdds", {})
        odds = {
            "provider": odds_data.get("provider", {}).get("name", "ESPN BET"),
            "spread": odds_data.get("spread"),
            "over_under": odds_data.get("overUnder"),
            "away_team": {
                "moneyline": away_odds.get("moneyLine"),
                "favorite": away_odds.get("favorite", False),
            },
            "home_team": {
                "moneyline": home_odds.get("moneyLine"),
                "favorite": home_odds.get("favorite", False),
            },
        }

    # Extract season info
    season = header.get("season", {})
    season_info = None
    if season:
        season_info = {
            "year": season.get("year"),
            "type": season.get("type"),
            "type_name": _get_season_type_name(season.get("type")),
        }

    return {
        "event_id": header.get("id"),
        "name": header.get("name") or competition.get("name", ""),
        "date": competition.get("date") or header.get("date"),
        "final_score": final_score,
        "game_note": game_note,
        "status": game_status,
        "home_team": home_team,
        "away_team": away_team,
        "leaders": leaders,
        "team_stats": team_stats,
        "venue": venue,
        "weather": weather,
        "odds": odds,
        "season": season_info,
        "conference_game": competition.get("conferenceCompetition", False),
        "attendance": competition.get("attendance"),
        "neutral_site": competition.get("neutralSite", False),
    }


def _extract_leaders(leaders_data: list, competitors: list) -> dict:
    """Extract game leaders from API response.

    Args:
        leaders_data: Leaders array from API
        competitors: Competitors array for team mapping

    Returns:
        Normalized leaders data
    """
    leaders = {
        "passing": {"home": None, "away": None},
        "rushing": {"home": None, "away": None},
        "receiving": {"home": None, "away": None},
    }

    # Create team ID to home/away mapping
    team_mapping = {}
    for comp in competitors:
        team_id = comp.get("id")
        home_away = comp.get("homeAway", "")
        team_mapping[team_id] = home_away

    for leader_group in leaders_data:
        leader_type = leader_group.get("name", "").lower()
        leader_list = leader_group.get("leaders", [])

        if not leader_list:
            continue

        # Get first leader (top performer)
        top_leader = leader_list[0]
        athlete = top_leader.get("athlete", {})
        team_id = top_leader.get("team", {}).get("id")
        home_away = team_mapping.get(team_id, "")

        # Parse display value to extract stats
        display_value = top_leader.get("displayValue", "")
        value = top_leader.get("value", 0)

        leader_info = {
            "name": athlete.get("fullName", athlete.get("displayName", "")),
            "athlete_id": athlete.get("id"),
            "position": athlete.get("position", {}).get("abbreviation", ""),
            "jersey": athlete.get("jersey", ""),
            "display_value": display_value,
            "value": value,
        }

        # Categorize by type
        if "passing" in leader_type or "pass" in leader_type:
            leaders["passing"][home_away] = leader_info
        elif "rushing" in leader_type or "rush" in leader_type:
            leaders["rushing"][home_away] = leader_info
        elif "receiving" in leader_type or "receive" in leader_type:
            leaders["receiving"][home_away] = leader_info

    return leaders


def _extract_team_stats(boxscore: dict, competitors: list) -> dict:
    """Extract team statistics from boxscore.

    Args:
        boxscore: Boxscore data from API
        competitors: Competitors array for team mapping

    Returns:
        Normalized team stats
    """
    team_stats = {"home": {}, "away": {}}

    teams_data = boxscore.get("teams", [])
    if not teams_data:
        return team_stats

    # Create team ID to home/away mapping
    team_mapping = {}
    for comp in competitors:
        team_id = comp.get("id")
        home_away = comp.get("homeAway", "")
        team_mapping[team_id] = home_away

    for team_data in teams_data:
        team = team_data.get("team", {})
        team_id = team.get("id")
        home_away = team_mapping.get(team_id)

        if not home_away:
            continue

        stats = team_data.get("statistics", [])
        stats_dict = {}

        for stat in stats:
            stat_name = stat.get("name", "")
            stat_value = stat.get("value", 0)

            # Map common stat names
            if stat_name == "totalYards":
                stats_dict["total_yds"] = stat_value
            elif stat_name == "rushingYards":
                stats_dict["rushing_yds"] = stat_value
            elif stat_name == "passingYards":
                stats_dict["passing_yds"] = stat_value
            elif stat_name == "firstDowns":
                stats_dict["first_downs"] = stat_value
            elif stat_name == "turnovers":
                stats_dict["turnovers"] = stat_value
            elif stat_name == "timeOfPossession":
                stats_dict["time_of_possession"] = stat.get("displayValue", "")
            elif stat_name == "penalties":
                stats_dict["penalties"] = stat_value
            elif stat_name == "penaltyYards":
                stats_dict["penalty_yds"] = stat_value

        team_stats[home_away] = stats_dict

    return team_stats


def _get_season_type_name(season_type: int | None) -> str:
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
    return season_types.get(season_type or 2, "regular")

