"""ESPN NCAAF MCP tools."""

from .scoreboard import espn_ncaaf_scoreboard, get_scoreboard_tool
from .summary import espn_ncaaf_summary, get_summary_tool
from .team import espn_ncaaf_team, get_team_tool
from .standings import espn_ncaaf_standings, get_standings_tool
from .rankings import espn_ncaaf_rankings, get_rankings_tool
from .news import espn_ncaaf_news, get_news_tool
from .schedule import espn_ncaaf_schedule, get_schedule_tool
from .weather import espn_ncaaf_weather, get_weather_tool
from .roster import espn_ncaaf_roster, get_roster_tool
from .event_odds import espn_ncaaf_event_odds, get_event_odds_tool
from .boxscore import espn_ncaaf_boxscore, get_boxscore_tool
from .play_by_play import espn_ncaaf_play_by_play, get_play_by_play_tool
from .game_summary import espn_ncaaf_game_summary, get_game_summary_tool
from .injuries import espn_ncaaf_injuries, get_injuries_tool
from .highlights import espn_ncaaf_highlights, get_highlights_tool

__all__ = [
    "espn_ncaaf_scoreboard",
    "get_scoreboard_tool",
    "espn_ncaaf_summary",
    "get_summary_tool",
    "espn_ncaaf_team",
    "get_team_tool",
    "espn_ncaaf_standings",
    "get_standings_tool",
    "espn_ncaaf_rankings",
    "get_rankings_tool",
    "espn_ncaaf_news",
    "get_news_tool",
    "espn_ncaaf_schedule",
    "get_schedule_tool",
    "espn_ncaaf_weather",
    "get_weather_tool",
    "espn_ncaaf_roster",
    "get_roster_tool",
    "espn_ncaaf_event_odds",
    "get_event_odds_tool",
    "espn_ncaaf_boxscore",
    "get_boxscore_tool",
    "espn_ncaaf_play_by_play",
    "get_play_by_play_tool",
    "espn_ncaaf_game_summary",
    "get_game_summary_tool",
    "espn_ncaaf_injuries",
    "get_injuries_tool",
    "espn_ncaaf_highlights",
    "get_highlights_tool",
]
