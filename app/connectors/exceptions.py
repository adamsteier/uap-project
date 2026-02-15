"""Connector proxy exceptions."""


class ConnectorClientError(Exception):
    """4xx error from upstream connector (bad request, not found, etc.)."""

    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"Connector returned {status_code}: {detail}")


class ConnectorUpstreamError(Exception):
    """5xx error from upstream connector after all retries exhausted."""

    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"Connector upstream error {status_code}: {detail}")


class ConnectorTimeoutError(Exception):
    """Upstream connector timed out after all retries."""

    def __init__(self, url: str, timeout_ms: int):
        self.url = url
        self.timeout_ms = timeout_ms
        super().__init__(f"Connector timeout after {timeout_ms}ms: {url}")
