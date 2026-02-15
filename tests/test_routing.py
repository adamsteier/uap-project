"""Tests for routing service."""

import pytest

from app.services.routing import resolve_connector


@pytest.mark.asyncio
async def test_route_by_capability(seeded_db, db_session):
    result = await resolve_connector(
        tool="geocoding",
        account_routing_strategy="auto",
        preferred_connectors={},
        latency_preference=None,
        max_price=None,
        pinned_connector_id=None,
        db=db_session,
    )
    assert result is not None
    assert result["capability_id"] == "geocoding"
    assert result["route_method"] == "capability"
    assert result["connector"].id in ("geocoding-basic", "geocoding-premium")


@pytest.mark.asyncio
async def test_route_by_connector_id(seeded_db, db_session):
    result = await resolve_connector(
        tool="geocoding-premium",
        account_routing_strategy="auto",
        preferred_connectors={},
        latency_preference=None,
        max_price=None,
        pinned_connector_id=None,
        db=db_session,
    )
    assert result is not None
    assert result["connector"].id == "geocoding-premium"
    assert result["route_method"] == "direct"


@pytest.mark.asyncio
async def test_route_cheapest_strategy(seeded_db, db_session):
    result = await resolve_connector(
        tool="geocoding",
        account_routing_strategy="cheapest",
        preferred_connectors={},
        latency_preference=None,
        max_price=None,
        pinned_connector_id=None,
        db=db_session,
    )
    assert result is not None
    assert result["connector"].id == "geocoding-basic"  # cheaper


@pytest.mark.asyncio
async def test_route_fastest_strategy(seeded_db, db_session):
    result = await resolve_connector(
        tool="geocoding",
        account_routing_strategy="fastest",
        preferred_connectors={},
        latency_preference=None,
        max_price=None,
        pinned_connector_id=None,
        db=db_session,
    )
    assert result is not None
    assert result["connector"].id == "geocoding-basic"  # lower latency


@pytest.mark.asyncio
async def test_route_excludes_unhealthy(seeded_db, db_session):
    """Mark basic as unhealthy — should route to premium."""
    from app.models.connector import Connector
    conn = await db_session.get(Connector, "geocoding-basic")
    conn.health_status = "unhealthy"
    await db_session.commit()

    result = await resolve_connector(
        tool="geocoding",
        account_routing_strategy="cheapest",
        preferred_connectors={},
        latency_preference=None,
        max_price=None,
        pinned_connector_id=None,
        db=db_session,
    )
    assert result is not None
    assert result["connector"].id == "geocoding-premium"


@pytest.mark.asyncio
async def test_route_unknown_tool(seeded_db, db_session):
    result = await resolve_connector(
        tool="nonexistent",
        account_routing_strategy="auto",
        preferred_connectors={},
        latency_preference=None,
        max_price=None,
        pinned_connector_id=None,
        db=db_session,
    )
    assert result is None
