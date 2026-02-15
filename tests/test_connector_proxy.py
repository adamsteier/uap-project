"""Tests for connector proxy (base.py)."""

from unittest.mock import AsyncMock, MagicMock

import httpx
import pytest

from app.connectors.base import call_connector
from app.connectors.exceptions import (
    ConnectorClientError,
    ConnectorTimeoutError,
    ConnectorUpstreamError,
)


@pytest.mark.asyncio
async def test_call_connector_success():
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"result": "ok"}

    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.request = AsyncMock(return_value=mock_response)

    result = await call_connector(
        endpoint_url="http://mock/test",
        method="POST",
        params={"key": "value"},
        timeout_ms=5000,
        retry_max=2,
        retry_backoff_ms=100,
        http_client=mock_client,
    )
    assert result == {"result": "ok"}


@pytest.mark.asyncio
async def test_call_connector_timeout_retry():
    """Should retry on timeout, then succeed."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"result": "ok"}

    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.request = AsyncMock(
        side_effect=[httpx.TimeoutException("timeout"), mock_response]
    )

    result = await call_connector(
        endpoint_url="http://mock/test",
        method="POST",
        params={},
        timeout_ms=1000,
        retry_max=2,
        retry_backoff_ms=10,
        http_client=mock_client,
    )
    assert result == {"result": "ok"}
    assert mock_client.request.call_count == 2


@pytest.mark.asyncio
async def test_call_connector_4xx_no_retry():
    """4xx errors should not be retried."""
    mock_response = MagicMock()
    mock_response.status_code = 404
    mock_response.text = "Not found"

    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.request = AsyncMock(return_value=mock_response)

    with pytest.raises(ConnectorClientError) as exc_info:
        await call_connector(
            endpoint_url="http://mock/test",
            method="POST",
            params={},
            timeout_ms=5000,
            retry_max=2,
            retry_backoff_ms=100,
            http_client=mock_client,
        )
    assert exc_info.value.status_code == 404
    assert mock_client.request.call_count == 1


@pytest.mark.asyncio
async def test_call_connector_5xx_exhausted():
    """5xx retryable errors should exhaust retries then raise."""
    mock_response = MagicMock()
    mock_response.status_code = 502
    mock_response.text = "Bad Gateway"

    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.request = AsyncMock(return_value=mock_response)

    with pytest.raises(ConnectorUpstreamError):
        await call_connector(
            endpoint_url="http://mock/test",
            method="POST",
            params={},
            timeout_ms=5000,
            retry_max=2,
            retry_backoff_ms=10,
            http_client=mock_client,
        )
    assert mock_client.request.call_count == 3  # initial + 2 retries
