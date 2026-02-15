"""Tests for account endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_account(client: AsyncClient):
    resp = await client.post("/api/account", json={"email": "new@example.com"})
    assert resp.status_code == 200
    data = resp.json()
    assert "api_key" in data
    assert data["api_key"].startswith("uap_")
    assert "account_id" in data
    assert data["trust_tier"] == 0


@pytest.mark.asyncio
async def test_create_account_no_body(client: AsyncClient):
    resp = await client.post("/api/account", json={})
    assert resp.status_code == 200
    data = resp.json()
    assert data["api_key"].startswith("uap_")


@pytest.mark.asyncio
async def test_get_account(client: AsyncClient, test_account, auth_headers):
    resp = await client.get("/api/account", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["account_id"] == str(test_account[0].id)
    assert data["routing_strategy"] == "auto"
    assert data["total_transactions"] == 0
    assert data["total_spend_usd"] == 0.0


@pytest.mark.asyncio
async def test_get_account_no_auth(client: AsyncClient):
    resp = await client.get("/api/account")
    assert resp.status_code == 422  # missing header


@pytest.mark.asyncio
async def test_get_account_bad_key(client: AsyncClient):
    resp = await client.get("/api/account", headers={"X-API-Key": "uap_invalidkey1234567890123456789012345678901234567890"})
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_update_preferences(client: AsyncClient, test_account, auth_headers):
    resp = await client.put(
        "/api/account/preferences",
        json={"routing_strategy": "cheapest", "daily_spend_limit": 10.0},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "updated"

    # Verify changes persisted
    resp2 = await client.get("/api/account", headers=auth_headers)
    assert resp2.json()["routing_strategy"] == "cheapest"
    assert resp2.json()["daily_spend_limit"] == 10.0


@pytest.mark.asyncio
async def test_update_preferences_invalid_strategy(client: AsyncClient, test_account, auth_headers):
    resp = await client.put(
        "/api/account/preferences",
        json={"routing_strategy": "invalid"},
        headers=auth_headers,
    )
    assert resp.status_code == 422
