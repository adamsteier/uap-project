"""Tests for enterprise endpoints — Phase 4."""

import uuid
from datetime import datetime, timezone

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.auth import generate_api_key, get_api_key_prefix, hash_api_key
from app.main import app
from app.models.account import Account
from app.models.audit_log import AuditLog
from app.models.connector import Connector
from app.models.connector_sla import ConnectorSLA
from app.models.enterprise_account import EnterpriseAccount
from tests.conftest import test_session_factory


@pytest.mark.asyncio
async def test_get_sla_no_sla(client: AsyncClient, seeded_db):
    """Connector without SLA returns sla_declared: false."""
    resp = await client.get("/api/connectors/geocoding-basic/sla")
    assert resp.status_code == 200
    data = resp.json()
    assert data["sla_declared"] is False


@pytest.mark.asyncio
async def test_get_sla_with_sla(client: AsyncClient, seeded_db, db_session):
    """Connector with SLA returns full compliance data."""
    sla = ConnectorSLA(
        connector_id="geocoding-basic",
        uptime_pct=99.9,
        max_latency_ms=500,
        max_error_rate=0.01,
        current_uptime_pct=99.95,
        current_avg_latency_ms=85,
        current_error_rate=0.002,
        is_compliant=True,
        badge_level="gold",
        compliant_since=datetime(2025, 1, 1, tzinfo=timezone.utc),
    )
    db_session.add(sla)
    await db_session.commit()

    resp = await client.get("/api/connectors/geocoding-basic/sla")
    assert resp.status_code == 200
    data = resp.json()
    assert data["sla_declared"] is True
    assert data["guarantees"]["uptime_pct"] == 99.9
    assert data["compliance"]["badge_level"] == "gold"
    assert data["compliance"]["is_compliant"] is True


@pytest.mark.asyncio
async def test_get_sla_not_found(client: AsyncClient, seeded_db):
    """SLA for non-existent connector returns 404."""
    resp = await client.get("/api/connectors/nonexistent/sla")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_audit_export_not_enterprise(client: AsyncClient, db_session):
    """Non-enterprise account gets 403 on audit export."""
    api_key = generate_api_key()
    account = Account(
        email="noenterprise@example.com",
        api_key_hash=hash_api_key(api_key),
        api_key_prefix=get_api_key_prefix(api_key),
    )
    db_session.add(account)
    await db_session.commit()

    resp = await client.get(
        "/api/enterprise/audit-export",
        headers={"X-API-Key": api_key},
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_audit_export_success(client: AsyncClient, db_session):
    """Enterprise account can export audit logs."""
    api_key = generate_api_key()
    account = Account(
        email="enterprise@example.com",
        api_key_hash=hash_api_key(api_key),
        api_key_prefix=get_api_key_prefix(api_key),
    )
    db_session.add(account)
    await db_session.flush()

    enterprise = EnterpriseAccount(
        account_id=account.id,
    )
    db_session.add(enterprise)

    # Add an audit log entry
    audit = AuditLog(
        event_type="test.event",
        actor_type="account",
        actor_id=str(account.id),
        resource_type="test",
        resource_id="res-1",
        details={"key": "value"},
    )
    db_session.add(audit)
    await db_session.commit()

    resp = await client.get(
        "/api/enterprise/audit-export",
        headers={"X-API-Key": api_key},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["audit_logs"]) >= 1
    assert data["audit_logs"][0]["event_type"] == "test.event"
    assert data["pagination"]["page"] == 1
