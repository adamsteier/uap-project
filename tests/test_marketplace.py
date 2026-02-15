"""Tests for marketplace endpoints — Phase 3."""

import uuid

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.auth import generate_api_key, get_api_key_prefix, hash_api_key
from app.main import app
from app.models.account import Account
from app.models.connector import Connector
from app.models.connector_sla import ConnectorSLA
from app.models.marketplace_rating import MarketplaceRating
from app.models.transaction import Transaction
from tests.conftest import test_session_factory


@pytest.mark.asyncio
async def test_browse_marketplace(client: AsyncClient, seeded_db):
    """Browse marketplace returns active connectors."""
    resp = await client.get("/api/marketplace")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["connectors"]) > 0
    assert "pagination" in data


@pytest.mark.asyncio
async def test_browse_marketplace_search(client: AsyncClient, seeded_db):
    """Search filters connectors by name."""
    resp = await client.get("/api/marketplace?search=Premium")
    assert resp.status_code == 200
    data = resp.json()
    for c in data["connectors"]:
        assert "premium" in c["name"].lower()


@pytest.mark.asyncio
async def test_browse_marketplace_category(client: AsyncClient, seeded_db):
    """Category filter returns only matching connectors."""
    resp = await client.get("/api/marketplace?category=geocoding")
    assert resp.status_code == 200
    data = resp.json()
    for c in data["connectors"]:
        assert c["capability_id"] == "geocoding"


@pytest.mark.asyncio
async def test_browse_marketplace_sort_price(client: AsyncClient, seeded_db):
    """Sort by price returns cheapest first."""
    resp = await client.get("/api/marketplace?sort_by=price")
    assert resp.status_code == 200
    data = resp.json()
    prices = [c["price_per_call"] for c in data["connectors"]]
    assert prices == sorted(prices)


@pytest.mark.asyncio
async def test_rate_connector_insufficient_txns(
    client: AsyncClient, seeded_db, test_account
):
    """Rating with < 5 transactions returns 403."""
    account, api_key = test_account

    resp = await client.post(
        "/api/marketplace/geocoding-basic/rate",
        json={"rating": 5, "review": "Great!"},
        headers={"X-API-Key": api_key},
    )
    assert resp.status_code == 403
    assert "5+" in resp.json()["detail"]


@pytest.mark.asyncio
async def test_rate_connector_success(client: AsyncClient, seeded_db, db_session):
    """Rating succeeds after 5+ successful transactions."""
    # Create account
    api_key = generate_api_key()
    account = Account(
        email="rater@example.com",
        api_key_hash=hash_api_key(api_key),
        api_key_prefix=get_api_key_prefix(api_key),
    )
    db_session.add(account)
    await db_session.flush()

    # Create 5 successful transactions
    for i in range(5):
        tx = Transaction(
            account_id=account.id,
            connector_id="geocoding-basic",
            capability_id="geocoding",
            request_params={"address": f"test {i}"},
            request_method="POST",
            route_method="direct",
            response_status="success",
            payment_method="stripe",
            payment_status="captured",
            amount_usd=0.001,
        )
        db_session.add(tx)
    await db_session.commit()

    resp = await client.post(
        "/api/marketplace/geocoding-basic/rate",
        json={"rating": 4, "review": "Good service"},
        headers={"X-API-Key": api_key},
    )
    assert resp.status_code == 200
    assert resp.json()["rating"] == 4


@pytest.mark.asyncio
async def test_rate_invalid_rating(client: AsyncClient, seeded_db, test_account):
    """Rating outside 1-5 returns 422."""
    _, api_key = test_account
    resp = await client.post(
        "/api/marketplace/geocoding-basic/rate",
        json={"rating": 6},
        headers={"X-API-Key": api_key},
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_connector_benchmarks(client: AsyncClient, seeded_db):
    """Benchmarks endpoint returns performance data."""
    resp = await client.get("/api/marketplace/geocoding-basic/benchmarks")
    assert resp.status_code == 200
    data = resp.json()
    assert data["connector_id"] == "geocoding-basic"
    assert data["name"] == "Geocoding Basic"
    assert "avg_latency_ms" in data
    assert "price_per_call" in data


@pytest.mark.asyncio
async def test_benchmarks_not_found(client: AsyncClient, seeded_db):
    """Benchmarks for non-existent connector returns 404."""
    resp = await client.get("/api/marketplace/nonexistent/benchmarks")
    assert resp.status_code == 404
