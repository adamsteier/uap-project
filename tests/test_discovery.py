"""Tests for discovery endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_llms_txt(client: AsyncClient, seeded_db):
    resp = await client.get("/llms.txt")
    assert resp.status_code == 200
    text = resp.text
    assert "UAP" in text
    assert "geocoding" in text
    assert "stock_price" in text
    assert "qr_code" in text
    assert "POST /api/execute" in text


@pytest.mark.asyncio
async def test_ai_plugin_json(client: AsyncClient, seeded_db):
    resp = await client.get("/.well-known/ai-plugin.json")
    assert resp.status_code == 200
    data = resp.json()
    assert data["schema_version"] == "v1"
    assert data["name_for_model"] == "uap"
    assert "Geocoding" in data["description_for_model"]
