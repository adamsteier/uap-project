"""Response cache service.

Uses an in-memory dict for Phase 1. Replace with Redis for production.
"""

import hashlib
import json
import time
from typing import Any

import structlog

from app.config import settings

log = structlog.get_logger()

# In-memory cache store: key -> (data, expires_at, connector_id)
_cache: dict[str, tuple[dict, float, str]] = {}


def _make_cache_key(connector_id: str, params: dict[str, Any]) -> str:
    """Generate a deterministic cache key from connector + params."""
    params_str = json.dumps(params, sort_keys=True)
    raw = f"{connector_id}:{params_str}"
    return hashlib.sha256(raw.encode()).hexdigest()


async def cache_get(connector_id: str, params: dict[str, Any]) -> dict | None:
    """Look up cached response. Returns (data, age_seconds) or None."""
    key = _make_cache_key(connector_id, params)
    entry = _cache.get(key)
    if entry is None:
        return None

    data, expires_at, _ = entry
    now = time.time()
    if now > expires_at:
        del _cache[key]
        return None

    age_seconds = int(now - (expires_at - 3600))  # Compute age from creation time
    log.info("cache.hit", connector_id=connector_id, age_seconds=age_seconds)
    return {"data": data, "age_seconds": max(0, age_seconds)}


async def cache_set(
    connector_id: str,
    params: dict[str, Any],
    data: dict[str, Any],
    freshness_seconds: int = 3600,
) -> None:
    """Store a response in the cache."""
    key = _make_cache_key(connector_id, params)
    expires_at = time.time() + freshness_seconds
    _cache[key] = (data, expires_at, connector_id)
    log.info("cache.set", connector_id=connector_id, ttl=freshness_seconds)


async def cache_cleanup() -> int:
    """Remove expired entries. Returns count removed."""
    now = time.time()
    expired = [k for k, (_, exp, _) in _cache.items() if now > exp]
    for k in expired:
        del _cache[k]
    return len(expired)


def get_cache_discount() -> float:
    """Return the cache discount percentage (e.g. 0.50 = 50% off)."""
    return settings.cache_discount_pct
