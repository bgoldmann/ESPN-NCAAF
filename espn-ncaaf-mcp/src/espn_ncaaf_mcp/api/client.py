"""ESPN API HTTP client with rate limiting and retry logic."""

import asyncio
import time
from typing import Any, Optional

import httpx
import structlog

from ..errors import (
    ESPNAPIError,
    ESPNNotFoundError,
    ESPNRateLimitError,
    ESPNTimeoutError,
)

logger = structlog.get_logger(__name__)


class ESPNClient:
    """HTTP client for ESPN API with rate limiting and retry logic."""

    def __init__(
        self,
        base_url: str = "https://site.api.espn.com",
        rate_limit: float = 1.0,  # requests per second
        max_retries: int = 3,
        backoff_factor: float = 2.0,
        timeout: float = 30.0,
    ):
        """Initialize ESPN API client.

        Args:
            base_url: Base URL for ESPN API
            rate_limit: Maximum requests per second
            max_retries: Maximum number of retry attempts
            backoff_factor: Exponential backoff factor
            timeout: Request timeout in seconds
        """
        self.base_url = base_url
        self.rate_limit = rate_limit
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self.timeout = timeout

        # Rate limiting
        self._last_request_time = 0.0
        self._min_interval = 1.0 / rate_limit

        # HTTP client
        self._client = httpx.AsyncClient(
            base_url=base_url,
            timeout=timeout,
            headers={
                "User-Agent": "ESPN-NCAAF-MCP-Server/0.1.0",
                "Accept": "application/json",
            },
        )

    async def _wait_for_rate_limit(self) -> None:
        """Wait if necessary to respect rate limit."""
        current_time = time.time()
        time_since_last = current_time - self._last_request_time

        if time_since_last < self._min_interval:
            wait_time = self._min_interval - time_since_last
            await asyncio.sleep(wait_time)

        self._last_request_time = time.time()

    async def _make_request(
        self, method: str, url: str, **kwargs: Any
    ) -> httpx.Response:
        """Make HTTP request with retry logic.

        Args:
            method: HTTP method
            url: Request URL
            **kwargs: Additional request arguments

        Returns:
            HTTP response

        Raises:
            ESPNAPIError: For API errors
            ESPNRateLimitError: For rate limit errors
            ESPNTimeoutError: For timeout errors
        """
        last_exception = None

        for attempt in range(self.max_retries + 1):
            try:
                # Wait for rate limit
                await self._wait_for_rate_limit()

                # Make request
                logger.debug("Making request", method=method, url=url, attempt=attempt + 1)
                response = await self._client.request(method, url, **kwargs)

                # Handle status codes
                if response.status_code == 200:
                    return response
                elif response.status_code == 404:
                    raise ESPNNotFoundError(f"Resource not found: {url}")
                elif response.status_code == 429:
                    raise ESPNRateLimitError("Rate limit exceeded")
                elif response.status_code >= 500:
                    # Server error - retry
                    if attempt < self.max_retries:
                        wait_time = self.backoff_factor ** attempt
                        logger.warning(
                            "Server error, retrying",
                            status_code=response.status_code,
                            attempt=attempt + 1,
                            wait_time=wait_time,
                        )
                        await asyncio.sleep(wait_time)
                        continue
                    raise ESPNAPIError(
                        f"Server error: {response.status_code}", response.status_code
                    )
                else:
                    raise ESPNAPIError(
                        f"API error: {response.status_code}", response.status_code
                    )

            except httpx.TimeoutException as e:
                last_exception = e
                if attempt < self.max_retries:
                    wait_time = self.backoff_factor ** attempt
                    logger.warning(
                        "Request timeout, retrying",
                        attempt=attempt + 1,
                        wait_time=wait_time,
                    )
                    await asyncio.sleep(wait_time)
                    continue
                raise ESPNTimeoutError("Request timeout") from e
            except httpx.RequestError as e:
                last_exception = e
                if attempt < self.max_retries:
                    wait_time = self.backoff_factor ** attempt
                    logger.warning(
                        "Request error, retrying",
                        error=str(e),
                        attempt=attempt + 1,
                        wait_time=wait_time,
                    )
                    await asyncio.sleep(wait_time)
                    continue
                raise ESPNAPIError(f"Request error: {str(e)}") from e

        # If we get here, all retries failed
        if last_exception:
            raise ESPNAPIError(f"Request failed after {self.max_retries} retries") from last_exception
        raise ESPNAPIError(f"Request failed after {self.max_retries} retries")

    async def get(self, url: str, **kwargs: Any) -> dict[str, Any]:
        """Make GET request and return JSON response.

        Args:
            url: Request URL
            **kwargs: Additional request arguments

        Returns:
            JSON response as dictionary
        """
        response = await self._make_request("GET", url, **kwargs)
        return response.json()

    async def close(self) -> None:
        """Close HTTP client."""
        await self._client.aclose()

    async def __aenter__(self):
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()

