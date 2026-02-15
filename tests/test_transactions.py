"""Tests for transaction endpoints."""

import uuid

import pytest
from httpx import AsyncClient

from app.models.transaction import Transaction


@pytest.mark.asyncio
async def test_list_transactions_empty(client: AsyncClient, test_account, auth_headers):
    resp = await client.get("/api/transactions", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["transactions"] == []
    assert data["pagination"]["total"] == 0


@pytest.mark.asyncio
async def test_list_transactions_with_data(client: AsyncClient, seeded_db, test_account, auth_headers, db_session):
    """Insert a transaction and verify it shows up."""
    account, _ = test_account
    tx = Transaction(
        account_id=account.id,
        connector_id="geocoding-basic",
        capability_id="geocoding",
        request_params={"address": "Test"},
        request_method="POST",
        route_method="capability",
        response_status="success",
        response_latency_ms=100,
        payment_method="stripe",
        payment_status="captured",
        amount_usd=0.001,
    )
    db_session.add(tx)
    await db_session.commit()

    resp = await client.get("/api/transactions", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["pagination"]["total"] == 1
    assert data["transactions"][0]["capability_id"] == "geocoding"


@pytest.mark.asyncio
async def test_list_transactions_filter(client: AsyncClient, seeded_db, test_account, auth_headers, db_session):
    """Filter transactions by status."""
    account, _ = test_account
    for status in ["success", "error"]:
        tx = Transaction(
            account_id=account.id,
            connector_id="geocoding-basic",
            capability_id="geocoding",
            request_params={},
            request_method="POST",
            route_method="capability",
            response_status=status,
            response_latency_ms=100,
            payment_method="stripe",
            payment_status="captured",
            amount_usd=0.001,
        )
        db_session.add(tx)
    await db_session.commit()

    resp = await client.get("/api/transactions?status=error", headers=auth_headers)
    data = resp.json()
    assert data["pagination"]["total"] == 1
    assert data["transactions"][0]["status"] == "error"


@pytest.mark.asyncio
async def test_list_transactions_no_auth(client: AsyncClient):
    resp = await client.get("/api/transactions")
    assert resp.status_code == 422
