"""Custom exceptions for ESPN NCAAF MCP Server."""


class ESPNAPIError(Exception):
    """Base exception for ESPN API errors."""

    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.message = message


class ESPNNotFoundError(ESPNAPIError):
    """Raised when a resource is not found (404)."""

    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, status_code=404)


class ESPNRateLimitError(ESPNAPIError):
    """Raised when rate limit is exceeded (429)."""

    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(message, status_code=429)


class ESPNTimeoutError(ESPNAPIError):
    """Raised when a request times out."""

    def __init__(self, message: str = "Request timeout"):
        super().__init__(message, status_code=408)


class CacheError(Exception):
    """Raised when cache operations fail."""

    pass


class ValidationError(Exception):
    """Raised when data validation fails."""

    pass

