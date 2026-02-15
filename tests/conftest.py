"""Shared test fixtures for UAP tests.

Uses an in-memory SQLite database for fast, isolated testing.
Patches PostgreSQL-specific types for SQLite compatibility.
"""

import asyncio
import json
import sqlite3
from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import event, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# Import all models so their tables are registered with Base.metadata
import app.models  # noqa: F401

from app.auth import generate_api_key, get_api_key_prefix, hash_api_key
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.account import Account
from app.models.capability import Capability
from app.models.connector import Connector

# Register SQLite adapters for Python types that Postgres handles natively
sqlite3.register_adapter(list, lambda val: json.dumps(val))
sqlite3.register_adapter(dict, lambda val: json.dumps(val))

# Use SQLite for tests — need to handle Postgres-specific DDL
TEST_DATABASE_URL = "sqlite+aiosqlite://"

test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
test_session_factory = async_sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)


# Compile PostgreSQL types to SQLite equivalents
from sqlalchemy.dialects.postgresql import JSONB, UUID, INET, ARRAY
from sqlalchemy import JSON, String, Text


@event.listens_for(test_engine.sync_engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.close()


# Register type adapters so DDL compiles for SQLite
from sqlalchemy.ext.compiler import compiles

@compiles(JSONB, "sqlite")
def compile_jsonb_sqlite(type_, compiler, **kw):
    return "JSON"

@compiles(UUID, "sqlite")
def compile_uuid_sqlite(type_, compiler, **kw):
    return "VARCHAR(36)"

@compiles(INET, "sqlite")
def compile_inet_sqlite(type_, compiler, **kw):
    return "VARCHAR(45)"

@compiles(ARRAY, "sqlite")
def compile_array_sqlite(type_, compiler, **kw):
    return "JSON"


@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    """Create all tables before each test, drop after."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
    async with test_session_factory() as session:
        yield session


# Override DB dependency globally
app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with test_session_factory() as session:
        yield session


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as c:
        yield c


@pytest_asyncio.fixture
async def seeded_db(db_session: AsyncSession):
    """Seed the DB with capabilities and connectors."""
    caps = [
        Capability(id="geocoding", name="Geocoding", category="location",
                    description="Convert addresses to coordinates",
                    required_output={"latitude": "number", "longitude": "number"}),
        Capability(id="stock_price", name="Stock Price", category="finance",
                    description="Get stock prices",
                    required_output={"symbol": "string", "price": "number"}),
        Capability(id="qr_code", name="QR Code Generator", category="utility",
                    description="Generate QR codes",
                    required_output={"image_url": "string"}),
    ]
    for cap in caps:
        db_session.add(cap)

    connectors = [
        Connector(
            id="geocoding-basic", capability_id="geocoding", name="Geocoding Basic",
            endpoint_url="http://mock:9100/geocode", price_per_call=0.001,
            health_status="healthy", avg_latency_ms=85, reliability_score=99.5,
            uptime_30d=99.9, error_rate_7d=0.002,
            input_schema={"type": "object", "required": ["address"],
                          "properties": {"address": {"type": "string"}}},
            output_schema={"type": "object"},
        ),
        Connector(
            id="geocoding-premium", capability_id="geocoding", name="Geocoding Premium",
            endpoint_url="http://mock:9100/geocode-premium", price_per_call=0.005,
            health_status="healthy", avg_latency_ms=120, reliability_score=99.8,
            uptime_30d=99.95, error_rate_7d=0.001,
            input_schema={"type": "object", "required": ["address"],
                          "properties": {"address": {"type": "string"}}},
            output_schema={"type": "object"},
            extra_output_fields=["country", "city", "timezone"],
        ),
        Connector(
            id="stock-basic", capability_id="stock_price", name="Stock Basic",
            endpoint_url="http://mock:9100/stock", price_per_call=0.002,
            health_status="healthy", avg_latency_ms=60, reliability_score=99.2,
            input_schema={"type": "object", "required": ["symbol"],
                          "properties": {"symbol": {"type": "string"}}},
            output_schema={"type": "object"},
        ),
        Connector(
            id="stock-premium", capability_id="stock_price", name="Stock Premium",
            endpoint_url="http://mock:9100/stock-premium", price_per_call=0.01,
            health_status="healthy", avg_latency_ms=95, reliability_score=99.7,
            input_schema={"type": "object", "required": ["symbol"],
                          "properties": {"symbol": {"type": "string"}}},
            output_schema={"type": "object"},
            extra_output_fields=["change_pct", "volume", "market_cap"],
        ),
        Connector(
            id="qr-basic", capability_id="qr_code", name="QR Basic",
            endpoint_url="http://mock:9100/qr", price_per_call=0.0005,
            health_status="healthy", avg_latency_ms=40, reliability_score=99.9,
            input_schema={"type": "object", "required": ["data"],
                          "properties": {"data": {"type": "string"}}},
            output_schema={"type": "object"},
        ),
        Connector(
            id="qr-premium", capability_id="qr_code", name="QR Premium",
            endpoint_url="http://mock:9100/qr-premium", price_per_call=0.003,
            health_status="healthy", avg_latency_ms=75, reliability_score=99.85,
            input_schema={"type": "object", "required": ["data"],
                          "properties": {"data": {"type": "string"}}},
            output_schema={"type": "object"},
            extra_output_fields=["size_px", "error_correction"],
        ),
    ]
    for conn in connectors:
        db_session.add(conn)

    await db_session.commit()
    return db_session


@pytest_asyncio.fixture
async def test_account(db_session: AsyncSession) -> tuple[Account, str]:
    """Create a test account and return (account, raw_api_key)."""
    api_key = generate_api_key()
    account = Account(
        email="test@example.com",
        api_key_hash=hash_api_key(api_key),
        api_key_prefix=get_api_key_prefix(api_key),
    )
    db_session.add(account)
    await db_session.commit()
    await db_session.refresh(account)
    return account, api_key


@pytest_asyncio.fixture
def auth_headers(test_account: tuple[Account, str]) -> dict[str, str]:
    """Return auth headers for the test account."""
    _, api_key = test_account
    return {"X-API-Key": api_key}
