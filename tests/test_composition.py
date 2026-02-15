"""Tests for composition engine endpoints — Phase 4."""

import uuid
from unittest.mock import AsyncMock, patch

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.auth import generate_api_key, get_api_key_prefix, hash_api_key
from app.main import app
from app.models.account import Account
from app.models.capability import Capability
from app.models.composed_connector import ComposedConnector
from app.models.connector import Connector
from tests.conftest import test_session_factory


@pytest.mark.asyncio
async def test_create_composition(client: AsyncClient, seeded_db, test_account):
    """Create a composition linking two connectors."""
    account, api_key = test_account

    resp = await client.post(
        "/api/compositions",
        json={
            "parent_connector_id": "geocoding-basic",
            "steps": [
                {
                    "child_connector_id": "qr-basic",
                    "step_order": 1,
                    "input_mapping": {"data": "formatted_address"},
                    "output_mapping": {},
                },
            ],
            "composition_premium": 0.002,
        },
        headers={"X-API-Key": api_key},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_steps"] == 1
    assert data["parent_connector_id"] == "geocoding-basic"


@pytest.mark.asyncio
async def test_get_composition(client: AsyncClient, seeded_db, db_session):
    """View composition steps."""
    # Create a composition manually
    step = ComposedConnector(
        parent_connector_id="geocoding-basic",
        child_connector_id="qr-basic",
        step_order=1,
        input_mapping={"data": "formatted_address"},
        output_mapping={},
        composition_premium=0.001,
    )
    db_session.add(step)
    await db_session.commit()

    resp = await client.get("/api/compositions/geocoding-basic")
    assert resp.status_code == 200
    data = resp.json()
    assert data["is_composed"] is True
    assert len(data["steps"]) == 1
    assert data["steps"][0]["child_connector_id"] == "qr-basic"


@pytest.mark.asyncio
async def test_get_composition_not_composed(client: AsyncClient, seeded_db):
    """Non-composed connector returns is_composed: false."""
    resp = await client.get("/api/compositions/stock-basic")
    assert resp.status_code == 200
    data = resp.json()
    assert data["is_composed"] is False
    assert data["steps"] == []


@pytest.mark.asyncio
async def test_get_composition_not_found(client: AsyncClient, seeded_db):
    """Non-existent connector returns 404."""
    resp = await client.get("/api/compositions/nonexistent")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_execute_composition_no_steps(
    client: AsyncClient, seeded_db, test_account
):
    """Execute composition with no steps returns 400."""
    account, api_key = test_account

    resp = await client.post(
        "/api/compositions/execute",
        json={
            "parent_connector_id": "stock-basic",  # No composition steps
            "params": {"symbol": "AAPL"},
            "payment": {
                "method": "stripe",
                "stripe_payment_method_id": "pm_card_visa",
            },
        },
        headers={"X-API-Key": api_key},
    )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_execute_composition_success(
    client: AsyncClient, seeded_db, db_session
):
    """Execute a composed workflow with mocked connector calls."""
    # Create account
    api_key = generate_api_key()
    account = Account(
        email="composer@example.com",
        api_key_hash=hash_api_key(api_key),
        api_key_prefix=get_api_key_prefix(api_key),
    )
    db_session.add(account)
    await db_session.flush()

    # Set up composition
    step = ComposedConnector(
        parent_connector_id="geocoding-basic",
        child_connector_id="qr-basic",
        step_order=1,
        input_mapping={"data": "formatted_address"},
        output_mapping={},
        composition_premium=0.001,
    )
    db_session.add(step)
    await db_session.commit()

    # Only 1 step (qr-basic), so call_connector is called once
    async def mock_call(*args, **kwargs):
        return {"image_url": "https://qr.example.com/abc.png", "format": "png"}

    with (
        patch("app.api.routes.composition.call_connector", side_effect=mock_call),
        patch("app.api.routes.composition.hold_stripe_payment", return_value="pi_test"),
        patch("app.api.routes.composition.capture_stripe_payment", return_value=None),
    ):
        resp = await client.post(
            "/api/compositions/execute",
            json={
                "parent_connector_id": "geocoding-basic",
                "params": {"address": "New York"},
                "payment": {
                    "method": "stripe",
                    "stripe_payment_method_id": "pm_card_visa",
                },
            },
            headers={"X-API-Key": api_key},
        )

    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "success"
    assert len(data["steps"]) == 1
    assert data["steps"][0]["status"] == "success"
    # Final data merges original params with step output
    assert "image_url" in data["data"]
    assert "address" in data["data"]
