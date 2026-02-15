"""Tests for background jobs — covers metrics rollup, SLA monitor, canary monitor."""

import uuid
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, patch

import pytest
import pytest_asyncio

from app.models.account import Account
from app.models.connector import Connector
from app.models.connector_sla import ConnectorSLA
from app.models.connector_version import ConnectorVersion
from app.models.partner import Partner
from app.models.settlement import Settlement
from app.models.transaction import Transaction
from tests.conftest import test_session_factory


@pytest.mark.asyncio
async def test_daily_spend_reset(db_session):
    """daily_spend_reset zeros out all accounts' daily_spend_used."""
    account = Account(
        email="spender@example.com",
        daily_spend_used=50.0,
    )
    db_session.add(account)
    await db_session.commit()

    from app.jobs.worker import daily_spend_reset
    # Patch async_session_factory to use test session
    with patch("app.jobs.worker.async_session_factory", return_value=test_session_factory()):
        await daily_spend_reset({})

    await db_session.refresh(account)
    assert float(account.daily_spend_used) == 0


@pytest.mark.asyncio
async def test_sla_monitor_compliant(db_session, seeded_db):
    """SLA monitor marks compliant connectors correctly."""
    # Set up SLA
    sla = ConnectorSLA(
        connector_id="geocoding-basic",
        uptime_pct=99.0,
        max_latency_ms=1000,
        max_error_rate=0.05,
        is_compliant=False,
        badge_level="bronze",
    )
    db_session.add(sla)
    await db_session.commit()

    from app.jobs.worker import sla_monitor
    with patch("app.jobs.worker.async_session_factory", return_value=test_session_factory()):
        await sla_monitor({})

    await db_session.refresh(sla)
    # With seeded metrics (uptime 99.9, latency 85ms, error 0.002), should be compliant
    assert sla.is_compliant is True
    assert sla.last_checked_at is not None


@pytest.mark.asyncio
async def test_canary_monitor_rollback(db_session, seeded_db):
    """Canary monitor auto-rolls back high error rate versions."""
    version = ConnectorVersion(
        connector_id="geocoding-basic",
        version="2.0.0-bad",
        endpoint_url="http://mock/bad",
        traffic_pct=10,
        is_active=True,
        is_canary=True,
        canary_started_at=datetime.now(timezone.utc),
        error_rate=0.15,  # 15% — exceeds threshold
        error_rate_threshold=0.05,
        request_count=100,
    )
    db_session.add(version)
    await db_session.commit()

    from app.jobs.worker import canary_monitor
    with patch("app.jobs.worker.async_session_factory", return_value=test_session_factory()):
        await canary_monitor({})

    await db_session.refresh(version)
    assert version.is_canary is False
    assert version.is_active is False
    assert version.rolled_back_at is not None


@pytest.mark.asyncio
async def test_canary_monitor_skip_low_count(db_session, seeded_db):
    """Canary monitor skips versions with < 10 requests."""
    version = ConnectorVersion(
        connector_id="geocoding-basic",
        version="2.0.0-new",
        endpoint_url="http://mock/new",
        traffic_pct=10,
        is_active=True,
        is_canary=True,
        canary_started_at=datetime.now(timezone.utc),
        error_rate=0.5,  # High error rate, but too few requests
        error_rate_threshold=0.05,
        request_count=3,
    )
    db_session.add(version)
    await db_session.commit()

    from app.jobs.worker import canary_monitor
    with patch("app.jobs.worker.async_session_factory", return_value=test_session_factory()):
        await canary_monitor({})

    await db_session.refresh(version)
    # Should NOT be rolled back — not enough data
    assert version.is_canary is True
    assert version.is_active is True
