"""ESPN NCAAF News tool."""

from typing import Optional

import structlog
from mcp.types import Tool

from ..api import ESPNClient, build_news_url
from ..cache import CacheManager

logger = structlog.get_logger(__name__)


def get_news_tool() -> Tool:
    """Get news tool definition.

    Returns:
        MCP Tool definition
    """
    return Tool(
        name="espn_ncaaf_news",
        description="Get latest NCAAF news articles. Returns headlines, summaries, authors, publication dates, and article links.",
        inputSchema={
            "type": "object",
            "properties": {
                "limit": {
                    "type": "integer",
                    "description": "Number of articles to return (default: 20, max: 100)",
                    "minimum": 1,
                    "maximum": 100,
                },
            },
        },
    )


async def espn_ncaaf_news(
    client: ESPNClient,
    cache: CacheManager,
    limit: Optional[int] = None,
) -> dict:
    """Get NCAAF news data.

    Args:
        client: ESPN API client
        cache: Cache manager
        limit: Number of articles to return

    Returns:
        News data as dictionary
    """
    # Default limit
    limit = limit or 20
    limit = min(max(limit, 1), 100)  # Clamp between 1 and 100

    # Build cache key
    cache_key = cache.get_cache_key("news", limit=limit)

    # Check cache
    cached_data = cache.get(cache_key, cache_type="news")
    if cached_data:
        logger.debug("Cache hit", cache_key=cache_key)
        return cached_data

    # Build URL
    url = build_news_url(limit=limit)

    logger.info("Fetching news", limit=limit, url=url)

    try:
        # Make API request
        response = await client.get(url)

        # Normalize response
        normalized_data = _normalize_news_response(response, limit)

        # Cache result
        cache.set(cache_key, normalized_data, cache_type="news")

        return normalized_data

    except Exception as e:
        logger.error("Error fetching news", error=str(e), limit=limit, url=url)
        raise


def _normalize_news_response(response: dict, limit: int) -> dict:
    """Normalize ESPN API news response.

    Args:
        response: Raw API response
        limit: Requested limit

    Returns:
        Normalized news data
    """
    articles_data = response.get("articles", [])
    articles = []

    for article_data in articles_data[:limit]:
        # Extract author
        author_data = article_data.get("byline", {})
        authors = author_data.get("names", [])
        author_name = authors[0].get("displayName", "") if authors else None

        # Extract images
        images = article_data.get("images", [])
        image_url = None
        if images:
            image_url = images[0].get("url")

        article = {
            "article_id": article_data.get("dataSourceIdentifier"),
            "headline": article_data.get("headline", ""),
            "summary": article_data.get("description", ""),
            "author": author_name,
            "published_date": article_data.get("published"),
            "updated_date": article_data.get("lastModified"),
            "url": article_data.get("links", {}).get("web", {}).get("href"),
            "image": image_url,
            "categories": article_data.get("categories", []),
        }

        articles.append(article)

    return {
        "articles": articles,
        "total_articles": len(articles),
        "requested_limit": limit,
    }

