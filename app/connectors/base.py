"""Base connector proxy layer.

Handles forwarding requests to upstream connector endpoints,
with retries and exponential backoff on transient failures.
"""

import asyncio
from typing import Any

import httpx
import structlog

from app.connectors.exceptions import (
    ConnectorClientError,
    ConnectorTimeoutError,
    ConnectorUpstreamError,
)

log = structlog.get_logger()

RETRYABLE_STATUS_CODES = {502, 503, 504}


async def call_connector(
    endpoint_url: str,
    method: str,
    params: dict[str, Any],
    timeout_ms: int,
    retry_max: int,
    retry_backoff_ms: int,
    headers: dict[str, str] | None = None,
    http_client: httpx.AsyncClient | None = None,
) -> dict[str, Any]:
    """Forward a request to an upstream connector endpoint.

    Retries on 502/503/504 and timeouts with exponential backoff.
    Raises ConnectorClientError for 4xx, ConnectorUpstreamError for 5xx after retries,
    ConnectorTimeoutError if all retries time out.
    """
    timeout = httpx.Timeout(timeout_ms / 1000.0)
    request_headers = {"Content-Type": "application/json"}
    if headers:
        request_headers.update(headers)

    client = http_client or httpx.AsyncClient()
    should_close = http_client is None

    last_error: Exception | None = None

    try:
        for attempt in range(retry_max + 1):
            try:
                response = await client.request(
                    method=method.upper(),
                    url=endpoint_url,
                    json=params,
                    headers=request_headers,
                    timeout=timeout,
                )

                if response.status_code < 400:
                    return response.json()

                if 400 <= response.status_code < 500:
                    raise ConnectorClientError(
                        status_code=response.status_code,
                        detail=response.text,
                    )

                # 5xx — retry if retryable
                if response.status_code in RETRYABLE_STATUS_CODES and attempt < retry_max:
                    wait_ms = retry_backoff_ms * (2 ** attempt)
                    log.warning(
                        "connector.retry",
                        url=endpoint_url,
                        status=response.status_code,
                        attempt=attempt + 1,
                        wait_ms=wait_ms,
                    )
                    await asyncio.sleep(wait_ms / 1000.0)
                    last_error = ConnectorUpstreamError(
                        status_code=response.status_code,
                        detail=response.text,
                    )
                    continue

                raise ConnectorUpstreamError(
                    status_code=response.status_code,
                    detail=response.text,
                )

            except httpx.TimeoutException:
                if attempt < retry_max:
                    wait_ms = retry_backoff_ms * (2 ** attempt)
                    log.warning(
                        "connector.timeout_retry",
                        url=endpoint_url,
                        attempt=attempt + 1,
                        wait_ms=wait_ms,
                    )
                    await asyncio.sleep(wait_ms / 1000.0)
                    last_error = ConnectorTimeoutError(url=endpoint_url, timeout_ms=timeout_ms)
                    continue
                raise ConnectorTimeoutError(url=endpoint_url, timeout_ms=timeout_ms)

        # All retries exhausted
        if last_error:
            raise last_error
        raise ConnectorUpstreamError(status_code=500, detail="All retries exhausted")

    finally:
        if should_close:
            await client.aclose()
