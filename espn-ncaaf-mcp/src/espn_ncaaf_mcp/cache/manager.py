"""Cache manager with TTL support."""

import time
from dataclasses import dataclass
from typing import Any, Optional

from cachetools import TTLCache

from ..errors import CacheError


@dataclass
class CacheConfig:
    """Cache configuration."""

    max_size: int = 500
    ttl_live_games: int = 30  # seconds
    ttl_completed_games: int = 300  # 5 minutes
    ttl_static_data: int = 3600  # 1 hour
    ttl_standings: int = 900  # 15 minutes
    ttl_rankings: int = 3600  # 1 hour
    ttl_news: int = 600  # 10 minutes
    ttl_odds: int = 300  # 5 minutes


class CacheManager:
    """Manages caching with different TTLs for different data types."""

    def __init__(self, config: Optional[CacheConfig] = None):
        """Initialize cache manager.

        Args:
            config: Cache configuration (uses defaults if not provided)
        """
        self.config = config or CacheConfig()

        # Create separate caches for different data types
        self._caches: dict[str, TTLCache] = {
            "live_games": TTLCache(
                maxsize=self.config.max_size, ttl=self.config.ttl_live_games
            ),
            "completed_games": TTLCache(
                maxsize=self.config.max_size, ttl=self.config.ttl_completed_games
            ),
            "static_data": TTLCache(
                maxsize=self.config.max_size, ttl=self.config.ttl_static_data
            ),
            "standings": TTLCache(
                maxsize=self.config.max_size, ttl=self.config.ttl_standings
            ),
            "rankings": TTLCache(
                maxsize=self.config.max_size, ttl=self.config.ttl_rankings
            ),
            "news": TTLCache(maxsize=self.config.max_size, ttl=self.config.ttl_news),
            "odds": TTLCache(maxsize=self.config.max_size, ttl=self.config.ttl_odds),
        }

    def get(self, key: str, cache_type: str = "static_data") -> Optional[Any]:
        """Get value from cache.

        Args:
            key: Cache key
            cache_type: Type of cache to use

        Returns:
            Cached value or None if not found/expired
        """
        cache = self._caches.get(cache_type)
        if cache is None:
            raise CacheError(f"Invalid cache type: {cache_type}")

        return cache.get(key)

    def set(self, key: str, value: Any, cache_type: str = "static_data") -> None:
        """Set value in cache.

        Args:
            key: Cache key
            value: Value to cache
            cache_type: Type of cache to use
        """
        cache = self._caches.get(cache_type)
        if cache is None:
            raise CacheError(f"Invalid cache type: {cache_type}")

        cache[key] = value

    def clear(self, cache_type: Optional[str] = None) -> None:
        """Clear cache(s).

        Args:
            cache_type: Specific cache type to clear, or None to clear all
        """
        if cache_type:
            cache = self._caches.get(cache_type)
            if cache is None:
                raise CacheError(f"Invalid cache type: {cache_type}")
            cache.clear()
        else:
            for cache in self._caches.values():
                cache.clear()

    def get_cache_key(self, *args: Any, **kwargs: Any) -> str:
        """Generate cache key from arguments.

        Args:
            *args: Positional arguments
            **kwargs: Keyword arguments

        Returns:
            Cache key string
        """
        parts = [str(arg) for arg in args]
        parts.extend(f"{k}={v}" for k, v in sorted(kwargs.items()))
        return "|".join(parts)

