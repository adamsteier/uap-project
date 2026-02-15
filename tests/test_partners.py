"""Tests for partner (BYOC) endpoints — Phase 2."""

import uuid

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.models.connector import Connector
from app.models.partner import Partner
from app.models.settlement import Settlement
from app.models.transaction import Transaction
from tests.conftest import test_session_factory


@pytest.mark.asyncio
async def test_register_partner(client: AsyncClient):
    """Partner registration returns partner_id and pending status."""
    resp = await client.post("/api/partners/register", json={
        "name": "Acme Corp",
        "email": "partner@acme.com",
        "domain": "acme.com",
        "wallet_address": "0xabc123",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "pending"
    assert data["partner_id"]
    assert data["domain_verification_required"] is True


@pytest.mark.asyncio
async def test_register_partner_no_domain(client: AsyncClient):
    """Partner without domain doesn't need verification."""
    resp = await client.post("/api/partners/register", json={
        "name": "Simple LLC",
        "email": "simple@example.com",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["domain_verification_required"] is False


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    """Duplicate email returns 409."""
    payload = {
        "name": "First",
        "email": "dup@example.com",
    }
    resp1 = await client.post("/api/partners/register", json=payload)
    assert resp1.status_code == 200

    resp2 = await client.post("/api/partners/register", json={
        "name": "Second",
        "email": "dup@example.com",
    })
    assert resp2.status_code == 409


@pytest.mark.asyncio
async def test_submit_connector(client: AsyncClient, db_session):
    """Submit a connector for review — schema validation passes."""
    # Create partner first
    partner = Partner(
        name="Test Partner",
        email="test-submit@example.com",
        status="active",
    )
    db_session.add(partner)
    await db_session.commit()
    await db_session.refresh(partner)

    resp = await client.post(
        f"/api/partners/{partner.id}/connectors",
        json={
            "connector_id": "test-connector-1",
            "name": "Test Connector",
            "capability_id": "geocoding",
            "endpoint_url": "http://example.com/api",
            "version": "1.0.0",
            "input_schema": {"type": "object", "properties": {}},
            "output_schema": {"type": "object", "properties": {}},
            "price_per_call": 0.01,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "in_review"
    assert data["current_stage"] == 2  # stage 1 auto-passed


@pytest.mark.asyncio
async def test_submit_connector_bad_schema(client: AsyncClient, db_session):
    """Submit with bad schema — review gets rejected."""
    partner = Partner(
        name="Bad Schema Partner",
        email="bad-schema@example.com",
        status="active",
    )
    db_session.add(partner)
    await db_session.commit()
    await db_session.refresh(partner)

    resp = await client.post(
        f"/api/partners/{partner.id}/connectors",
        json={
            "connector_id": "bad-schema-1",
            "name": "Bad Schema",
            "capability_id": "geocoding",
            "endpoint_url": "http://example.com/api",
            "input_schema": {"no_type_field": True},  # Missing "type"
            "output_schema": {"also_bad": True},
            "price_per_call": 0.01,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "rejected"


@pytest.mark.asyncio
async def test_partner_not_found(client: AsyncClient):
    """Submit to non-existent partner returns 404."""
    fake_id = str(uuid.uuid4())
    resp = await client.post(
        f"/api/partners/{fake_id}/connectors",
        json={
            "connector_id": "x",
            "name": "X",
            "capability_id": "geocoding",
            "endpoint_url": "http://x.com/api",
            "input_schema": {"type": "object"},
            "output_schema": {"type": "object"},
            "price_per_call": 0.01,
        },
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_partner_dashboard(client: AsyncClient, db_session):
    """Dashboard returns connector and revenue summary."""
    partner = Partner(
        name="Dashboard Partner",
        email="dash@example.com",
        status="active",
    )
    db_session.add(partner)
    await db_session.commit()
    await db_session.refresh(partner)

    # Add a connector owned by this partner
    connector = Connector(
        id="dash-connector",
        capability_id="geocoding",
        name="Dashboard Conn",
        partner_id=str(partner.id),
        endpoint_url="http://mock/api",
        price_per_call=0.01,
        input_schema={"type": "object"},
        output_schema={"type": "object"},
        is_active=True,
    )
    db_session.add(connector)
    await db_session.commit()

    resp = await client.get(f"/api/partners/{partner.id}/dashboard")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_connectors"] == 1
    assert data["active_connectors"] == 1


@pytest.mark.asyncio
async def test_settlements_empty(client: AsyncClient, db_session):
    """Settlements list returns empty when no settlements exist."""
    partner = Partner(
        name="No Settlements",
        email="nosettlements@example.com",
        status="active",
    )
    db_session.add(partner)
    await db_session.commit()
    await db_session.refresh(partner)

    resp = await client.get(f"/api/partners/{partner.id}/settlements")
    assert resp.status_code == 200
    data = resp.json()
    assert data["settlements"] == []
    assert data["pagination"]["total"] == 0
