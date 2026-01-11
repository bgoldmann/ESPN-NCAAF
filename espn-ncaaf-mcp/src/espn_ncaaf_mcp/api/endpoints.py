"""ESPN API endpoint URL builders."""

from typing import Optional

# Base URLs
BASE_URL_SITE = "https://site.api.espn.com"
BASE_URL_CORE = "https://sports.core.api.espn.com"
BASE_URL_WEB = "https://site.web.api.espn.com"

# NCAAF paths
NCAAF_PATH = "/apis/site/v2/sports/football/college-football"


def build_scoreboard_url(
    date: Optional[str] = None,
    week: Optional[int] = None,
    season_type: Optional[int] = None,
    conference_id: Optional[int] = None,
    limit: Optional[int] = None,
) -> str:
    """Build scoreboard endpoint URL.

    Args:
        date: Date in YYYYMMDD format
        week: Week number
        season_type: Season type (1=preseason, 2=regular, 3=postseason)
        conference_id: Conference/group ID
        limit: Limit number of results

    Returns:
        Complete scoreboard URL
    """
    url = f"{BASE_URL_SITE}{NCAAF_PATH}/scoreboard"

    params = []
    if date:
        params.append(f"dates={date}")
    if week:
        params.append(f"week={week}")
    if season_type:
        params.append(f"seasonType={season_type}")
    if conference_id:
        params.append(f"groups={conference_id}")
    if limit:
        params.append(f"limit={limit}")

    if params:
        url += "?" + "&".join(params)

    return url


def build_summary_url(event_id: str) -> str:
    """Build game summary endpoint URL.

    Args:
        event_id: Event/game ID

    Returns:
        Complete summary URL
    """
    return f"{BASE_URL_SITE}{NCAAF_PATH}/summary?event={event_id}"


def build_team_url(team_id: Optional[int] = None) -> str:
    """Build team endpoint URL.

    Args:
        team_id: Team ID (optional, returns all teams if not provided)

    Returns:
        Complete team URL
    """
    url = f"{BASE_URL_SITE}{NCAAF_PATH}/teams"
    if team_id:
        url += f"/{team_id}"
    return url


def build_standings_url(
    season: Optional[int] = None,
    season_type: Optional[int] = None,
    conference_id: Optional[int] = None,
) -> str:
    """Build standings endpoint URL.

    Args:
        season: Season year
        season_type: Season type
        conference_id: Conference/group ID

    Returns:
        Complete standings URL
    """
    url = f"{BASE_URL_SITE}{NCAAF_PATH}/standings"

    params = []
    if season:
        params.append(f"season={season}")
    if season_type:
        params.append(f"seasonType={season_type}")
    if conference_id:
        params.append(f"group={conference_id}")

    if params:
        url += "?" + "&".join(params)

    return url


def build_schedule_url(
    team_id: int,
    season: Optional[int] = None,
    season_type: Optional[int] = None,
) -> str:
    """Build team schedule endpoint URL.

    Args:
        team_id: Team ID
        season: Season year
        season_type: Season type

    Returns:
        Complete schedule URL
    """
    url = f"{BASE_URL_SITE}{NCAAF_PATH}/teams/{team_id}/schedule"

    params = []
    if season:
        params.append(f"season={season}")
    if season_type:
        params.append(f"seasonType={season_type}")

    if params:
        url += "?" + "&".join(params)

    return url


def build_rankings_url() -> str:
    """Build rankings endpoint URL.

    Returns:
        Complete rankings URL
    """
    return f"{BASE_URL_SITE}{NCAAF_PATH}/rankings"


def build_news_url(limit: Optional[int] = None) -> str:
    """Build news endpoint URL.

    Args:
        limit: Number of articles to return

    Returns:
        Complete news URL
    """
    url = f"{BASE_URL_SITE}{NCAAF_PATH}/news"
    if limit:
        url += f"?limit={limit}"
    return url

