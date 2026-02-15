"""Tests for execute endpoint."""

from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_execute_success(client: AsyncClient, seeded_db, test_account, auth_headers):
    """Test successful execution with mocked payment and connector."""
    with patch("app.api.routes.execute.hold_stripe_payment", new_callable=AsyncMock, return_value="pi_test_123"), \
         patch("app.api.routes.execute.capture_stripe_payment", new_callable=AsyncMock), \
         patch("app.api.routes.execute.call_connector", new_callable=AsyncMock, return_value={"latitude": 40.7128, "longitude": -74.006, "formatted_address": "New York, NY"}):

        resp = await client.post(
            "/api/execute",
            json={
                "tool": "geocoding",
                "params": {"address": "New York"},
                "payment": {"method": "stripe", "stripe_payment_method_id": "pm_card_visa"},
            },
            headers=auth_headers,
        )

    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "success"
    assert "latitude" in data["data"]
    assert data["meta"]["payment_status"] == "captured"
    assert data["routing_metadata"]["capability"] == "geocoding"


@pytest.mark.asyncio
async def test_execute_no_auth(client: AsyncClient, seeded_db):
    resp = await client.post(
        "/api/execute",
        json={
            "tool": "geocoding",
            "params": {"address": "New York"},
            "payment": {"method": "stripe", "stripe_payment_method_id": "pm_card_visa"},
        },
    )
    assert resp.status_code == 422  # missing X-API-Key header


@pytest.mark.asyncio
async def test_execute_unknown_tool(client: AsyncClient, seeded_db, test_account, auth_headers):
    resp = await client.post(
        "/api/execute",
        json={
            "tool": "nonexistent",
            "params": {"data": "test"},
            "payment": {"method": "stripe", "stripe_payment_method_id": "pm_card_visa"},
        },
        headers=auth_headers,
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_execute_trust_tier_denied(client: AsyncClient, seeded_db, test_account, auth_headers, db_session):
    """Set connector to require trust_tier 5, account has 0."""
    from app.models.connector import Connector
    conn = await db_session.get(Connector, "geocoding-basic")
    conn.trust_tier_required = 5
    await db_session.commit()

    with patch("app.api.routes.execute.hold_stripe_payment", new_callable=AsyncMock, return_value="pi_test_123"):
        resp = await client.post(
            "/api/execute",
            json={
                "tool": "geocoding-basic",
                "params": {"address": "New York"},
                "payment": {"method": "stripe", "stripe_payment_method_id": "pm_card_visa"},
            },
            headers=auth_headers,
        )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_execute_spend_limit(client: AsyncClient, seeded_db, test_account, auth_headers, db_session):
    """Set daily spend limit to 0.0001 so the call exceeds it."""
    account = test_account[0]
    account.daily_spend_limit = 0.0001
    account.daily_spend_used = 0.0001
    await db_session.commit()

    resp = await client.post(
        "/api/execute",
        json={
            "tool": "geocoding",
            "params": {"address": "New York"},
            "payment": {"method": "stripe", "stripe_payment_method_id": "pm_card_visa"},
        },
        headers=auth_headers,
    )
    assert resp.status_code == 429


@pytest.mark.asyncio
async def test_execute_content_blocked(client: AsyncClient, seeded_db, test_account, auth_headers):
    """SSN in params should be blocked."""
    resp = await client.post(
        "/api/execute",
        json={
            "tool": "geocoding",
            "params": {"address": "123-45-6789"},
            "payment": {"method": "stripe", "stripe_payment_method_id": "pm_card_visa"},
        },
        headers=auth_headers,
    )
    assert resp.status_code == 422
    assert "Content blocked" in resp.json()["detail"]
