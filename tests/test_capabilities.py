"""Tests for capabilities endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_list_capabilities(client: AsyncClient, seeded_db):
    resp = await client.get("/api/capabilities")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["capabilities"]) == 3
    assert data["pagination"]["total"] == 3


@pytest.mark.asyncio
async def test_list_capabilities_filter_category(client: AsyncClient, seeded_db):
    resp = await client.get("/api/capabilities?category=finance")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["capabilities"]) == 1
    assert data["capabilities"][0]["id"] == "stock_price"


@pytest.mark.asyncio
async def test_list_capabilities_pagination(client: AsyncClient, seeded_db):
    resp = await client.get("/api/capabilities?per_page=2&page=1")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["capabilities"]) == 2
    assert data["pagination"]["total"] == 3

    resp2 = await client.get("/api/capabilities?per_page=2&page=2")
    data2 = resp2.json()
    assert len(data2["capabilities"]) == 1


@pytest.mark.asyncio
async def test_list_capability_connectors(client: AsyncClient, seeded_db):
    resp = await client.get("/api/capabilities/geocoding/connectors")
    assert resp.status_code == 200
    data = resp.json()
    assert data["capability"] == "geocoding"
    assert len(data["connectors"]) == 2


@pytest.mark.asyncio
async def test_list_capability_connectors_not_found(client: AsyncClient, seeded_db):
    resp = await client.get("/api/capabilities/nonexistent/connectors")
    assert resp.status_code == 404
