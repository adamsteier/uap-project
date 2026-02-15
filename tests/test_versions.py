"""Tests for connector version / canary endpoints — Phase 3."""

import uuid

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.models.connector import Connector
from tests.conftest import test_session_factory


@pytest.mark.asyncio
async def test_deploy_version(client: AsyncClient, seeded_db):
    """Deploy a canary version for a connector."""
    # The seeded connectors don't have a partner_id matching,
    # so let's create one with a known partner_id
    async with test_session_factory() as db:
        conn = Connector(
            id="version-test",
            capability_id="geocoding",
            name="Version Test",
            partner_id="partner-123",
            endpoint_url="http://mock/v1",
            price_per_call=0.01,
            input_schema={"type": "object"},
            output_schema={"type": "object"},
            is_active=True,
        )
        db.add(conn)
        await db.commit()

    resp = await client.put(
        "/api/partners/partner-123/connectors/version-test/versions",
        json={
            "version": "2.0.0",
            "endpoint_url": "http://mock/v2",
            "canary_pct": 10.0,
            "error_rate_threshold": 0.05,
            "changelog": "New features",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "canary_active"
    assert data["traffic_pct"] == 10.0
    assert data["version"] == "2.0.0"


@pytest.mark.asyncio
async def test_deploy_version_invalid_canary_pct(client: AsyncClient, seeded_db):
    """Invalid canary_pct returns 422."""
    async with test_session_factory() as db:
        conn = Connector(
            id="version-test-2",
            capability_id="geocoding",
            name="Version Test 2",
            partner_id="partner-456",
            endpoint_url="http://mock/v1",
            price_per_call=0.01,
            input_schema={"type": "object"},
            output_schema={"type": "object"},
            is_active=True,
        )
        db.add(conn)
        await db.commit()

    resp = await client.put(
        "/api/partners/partner-456/connectors/version-test-2/versions",
        json={
            "version": "2.0.0",
            "endpoint_url": "http://mock/v2",
            "canary_pct": 0,  # Invalid — must be > 0
        },
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_deploy_version_wrong_partner(client: AsyncClient, seeded_db):
    """Deploying to another partner's connector returns 403."""
    async with test_session_factory() as db:
        conn = Connector(
            id="version-test-3",
            capability_id="geocoding",
            name="Version Test 3",
            partner_id="owner-partner",
            endpoint_url="http://mock/v1",
            price_per_call=0.01,
            input_schema={"type": "object"},
            output_schema={"type": "object"},
            is_active=True,
        )
        db.add(conn)
        await db.commit()

    resp = await client.put(
        "/api/partners/wrong-partner/connectors/version-test-3/versions",
        json={
            "version": "2.0.0",
            "endpoint_url": "http://mock/v2",
            "canary_pct": 10.0,
        },
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_list_versions(client: AsyncClient, seeded_db):
    """List versions for a connector."""
    # Deploy a version first
    async with test_session_factory() as db:
        conn = Connector(
            id="version-list-test",
            capability_id="geocoding",
            name="Version List Test",
            partner_id="list-partner",
            endpoint_url="http://mock/v1",
            price_per_call=0.01,
            input_schema={"type": "object"},
            output_schema={"type": "object"},
            is_active=True,
        )
        db.add(conn)
        await db.commit()

    # Deploy a version
    await client.put(
        "/api/partners/list-partner/connectors/version-list-test/versions",
        json={
            "version": "1.1.0",
            "endpoint_url": "http://mock/v1.1",
            "canary_pct": 5.0,
        },
    )

    resp = await client.get(
        "/api/partners/list-partner/connectors/version-list-test/versions"
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["versions"]) >= 1
    assert data["versions"][0]["version"] == "1.1.0"
    assert data["versions"][0]["is_canary"] is True


@pytest.mark.asyncio
async def test_list_versions_connector_not_found(client: AsyncClient, seeded_db):
    """List versions for non-existent connector returns 404."""
    resp = await client.get(
        "/api/partners/any/connectors/nonexistent/versions"
    )
    assert resp.status_code == 404
