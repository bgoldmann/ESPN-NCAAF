"""ESPN NCAAF MCP Server main entry point."""

import asyncio
import os
from contextlib import asynccontextmanager

import structlog
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool

from .api import ESPNClient
from .cache import CacheConfig, CacheManager
from .tools.scoreboard import espn_ncaaf_scoreboard, get_scoreboard_tool
from .tools.summary import espn_ncaaf_summary, get_summary_tool
from .tools.team import espn_ncaaf_team, get_team_tool
from .tools.standings import espn_ncaaf_standings, get_standings_tool
from .tools.rankings import espn_ncaaf_rankings, get_rankings_tool
from .tools.news import espn_ncaaf_news, get_news_tool
from .tools.schedule import espn_ncaaf_schedule, get_schedule_tool
from .tools.weather import espn_ncaaf_weather, get_weather_tool
from .tools.roster import espn_ncaaf_roster, get_roster_tool
from .tools.event_odds import espn_ncaaf_event_odds, get_event_odds_tool
from .tools.boxscore import espn_ncaaf_boxscore, get_boxscore_tool
from .tools.play_by_play import espn_ncaaf_play_by_play, get_play_by_play_tool
from .tools.game_summary import espn_ncaaf_game_summary, get_game_summary_tool
from .tools.injuries import espn_ncaaf_injuries, get_injuries_tool
from .tools.highlights import espn_ncaaf_highlights, get_highlights_tool

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.dev.ConsoleRenderer(),
    ],
    wrapper_class=structlog.make_filtering_bound_logger(log_level="INFO"),
    context_class=dict,
    logger_factory=structlog.PrintLoggerFactory(),
    cache_logger_on_first_use=False,
)

logger = structlog.get_logger(__name__)

# Initialize server
server = Server("espn-ncaaf-mcp")

# Global client and cache (initialized in lifespan)
client: ESPNClient | None = None
cache: CacheManager | None = None


@asynccontextmanager
async def lifespan():
    """Server lifespan context manager."""
    global client, cache

    logger.info("Starting ESPN NCAAF MCP Server")

    # Initialize cache
    cache_config = CacheConfig(
        max_size=int(os.getenv("CACHE_MAX_SIZE", "500")),
        ttl_live_games=int(os.getenv("CACHE_TTL_LIVE_GAMES", "30")),
        ttl_completed_games=int(os.getenv("CACHE_TTL_COMPLETED_GAMES", "300")),
        ttl_static_data=int(os.getenv("CACHE_TTL_STATIC_DATA", "3600")),
        ttl_standings=int(os.getenv("CACHE_TTL_STANDINGS", "900")),
        ttl_rankings=int(os.getenv("CACHE_TTL_RANKINGS", "3600")),
        ttl_news=int(os.getenv("CACHE_TTL_NEWS", "600")),
        ttl_odds=int(os.getenv("CACHE_TTL_ODDS", "300")),
    )
    cache = CacheManager(config=cache_config)

    # Initialize API client
    base_url = os.getenv("ESPN_API_BASE_URL", "https://site.api.espn.com")
    rate_limit = float(os.getenv("RATE_LIMIT_REQUESTS_PER_SECOND", "1.0"))
    max_retries = int(os.getenv("RATE_LIMIT_MAX_RETRIES", "3"))
    backoff_factor = float(os.getenv("RATE_LIMIT_BACKOFF_FACTOR", "2.0"))
    timeout = float(os.getenv("REQUEST_TIMEOUT", "30.0"))

    client = ESPNClient(
        base_url=base_url,
        rate_limit=rate_limit,
        max_retries=max_retries,
        backoff_factor=backoff_factor,
        timeout=timeout,
    )

    logger.info("Server initialized", base_url=base_url, rate_limit=rate_limit)

    yield

    # Cleanup
    logger.info("Shutting down ESPN NCAAF MCP Server")
    if client:
        await client.close()


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools.

    Returns:
        List of available MCP tools
    """
    tools = [
        get_scoreboard_tool(),
        get_summary_tool(),
        get_team_tool(),
        get_standings_tool(),
        get_rankings_tool(),
        get_news_tool(),
        get_schedule_tool(),
        get_weather_tool(),
        get_roster_tool(),
        get_event_odds_tool(),
        get_boxscore_tool(),
        get_play_by_play_tool(),
        get_game_summary_tool(),
        get_injuries_tool(),
        get_highlights_tool(),
    ]

    logger.debug("Listing tools", count=len(tools))
    return tools


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[dict]:
    """Handle tool calls.

    Args:
        name: Tool name
        arguments: Tool arguments

    Returns:
        Tool results
    """
    if not client or not cache:
        raise RuntimeError("Server not initialized")

    logger.info("Tool called", tool=name, arguments=arguments)

    try:
        if name == "espn_ncaaf_scoreboard":
            result = await espn_ncaaf_scoreboard(
                client=client,
                cache=cache,
                date=arguments.get("date"),
                week=arguments.get("week"),
                season_type=arguments.get("season_type"),
                conference_id=arguments.get("conference_id"),
            )
            return [
                {
                    "type": "text",
                    "text": str(result),
                }
            ]

        elif name == "espn_ncaaf_summary":
            result = await espn_ncaaf_summary(
                client=client,
                cache=cache,
                event_id=arguments.get("event_id"),
            )
            return [
                {
                    "type": "text",
                    "text": str(result),
                }
            ]

        elif name == "espn_ncaaf_team":
            result = await espn_ncaaf_team(
                client=client,
                cache=cache,
                team_id=arguments.get("team_id"),
            )
            return [
                {
                    "type": "text",
                    "text": str(result),
                }
            ]

        elif name == "espn_ncaaf_standings":
            result = await espn_ncaaf_standings(
                client=client,
                cache=cache,
                season=arguments.get("season"),
                season_type=arguments.get("season_type"),
                conference_id=arguments.get("conference_id"),
            )
            return [
                {
                    "type": "text",
                    "text": str(result),
                }
            ]

        elif name == "espn_ncaaf_rankings":
            result = await espn_ncaaf_rankings(
                client=client,
                cache=cache,
                poll_type=arguments.get("poll_type"),
            )
            return [
                {
                    "type": "text",
                    "text": str(result),
                }
            ]

        elif name == "espn_ncaaf_news":
            result = await espn_ncaaf_news(
                client=client,
                cache=cache,
                limit=arguments.get("limit"),
            )
            return [
                {
                    "type": "text",
                    "text": str(result),
                }
            ]

        elif name == "espn_ncaaf_schedule":
            result = await espn_ncaaf_schedule(
                client=client,
                cache=cache,
                team_id=arguments.get("team_id"),
                season=arguments.get("season"),
                season_type=arguments.get("season_type"),
            )
            return [
                {
                    "type": "text",
                    "text": str(result),
                }
            ]

        elif name == "espn_ncaaf_weather":
            result = await espn_ncaaf_weather(
                client=client,
                cache=cache,
                event_id=arguments.get("event_id"),
            )
            return [
                {
                    "type": "text",
                    "text": str(result),
                }
            ]

        elif name == "espn_ncaaf_roster":
            result = await espn_ncaaf_roster(
                client=client,
                cache=cache,
                team_id=arguments.get("team_id"),
            )
            return [
                {
                    "type": "text",
                    "text": str(result),
                }
            ]

        elif name == "espn_ncaaf_event_odds":
            result = await espn_ncaaf_event_odds(
                client=client,
                cache=cache,
                event_id=arguments.get("event_id"),
            )
            return [
                {
                    "type": "text",
                    "text": str(result),
                }
            ]

        elif name == "espn_ncaaf_boxscore":
            result = await espn_ncaaf_boxscore(
                client=client,
                cache=cache,
                event_id=arguments.get("event_id"),
            )
            return [
                {
                    "type": "text",
                    "text": str(result),
                }
            ]

        elif name == "espn_ncaaf_play_by_play":
            result = await espn_ncaaf_play_by_play(
                client=client,
                cache=cache,
                event_id=arguments.get("event_id"),
            )
            return [
                {
                    "type": "text",
                    "text": str(result),
                }
            ]

        elif name == "espn_ncaaf_game_summary":
            result = await espn_ncaaf_game_summary(
                client=client,
                cache=cache,
                event_id=arguments.get("event_id"),
            )
            return [
                {
                    "type": "text",
                    "text": str(result),
                }
            ]

        elif name == "espn_ncaaf_injuries":
            result = await espn_ncaaf_injuries(
                client=client,
                cache=cache,
                team_id=arguments.get("team_id"),
            )
            return [
                {
                    "type": "text",
                    "text": str(result),
                }
            ]

        elif name == "espn_ncaaf_highlights":
            result = await espn_ncaaf_highlights(
                client=client,
                cache=cache,
                event_id=arguments.get("event_id"),
            )
            return [
                {
                    "type": "text",
                    "text": str(result),
                }
            ]

        else:
            raise ValueError(f"Unknown tool: {name}")

    except Exception as e:
        logger.error("Tool error", tool=name, error=str(e))
        raise


async def main():
    """Main entry point."""
    async with lifespan():
        async with stdio_server() as (read_stream, write_stream):
            await server.run(
                read_stream,
                write_stream,
                server.create_initialization_options(),
            )


def main_sync():
    """Synchronous entry point for scripts."""
    asyncio.run(main())


if __name__ == "__main__":
    main_sync()

