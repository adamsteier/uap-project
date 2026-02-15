from typing import Any

from pydantic import BaseModel

from app.schemas.common import PaginationInfo


class PriceRange(BaseModel):
    min: float
    max: float


class LatencyRange(BaseModel):
    min_ms: int
    max_ms: int


class CapabilitySummary(BaseModel):
    id: str
    name: str
    category: str
    description: str | None
    connector_count: int
    price_range: PriceRange
    latency_range: LatencyRange
    min_trust_tier: int


class CapabilityListResponse(BaseModel):
    capabilities: list[CapabilitySummary]
    pagination: PaginationInfo


class ConnectorDetail(BaseModel):
    id: str
    provider: str
    version: str
    latency_class: str
    avg_latency_ms: float | None
    p95_latency_ms: float | None
    uptime_30d: float | None
    error_rate_7d: float | None
    reliability_score: float | None
    cost_per_call: float
    data_source: str | None
    freshness: str | None
    input_schema: dict[str, Any]
    extra_output_fields: list[str]
    routing_share: float | None


class CapabilityConnectorsResponse(BaseModel):
    capability: str
    connectors: list[ConnectorDetail]
    meta: dict[str, Any] = {"cost_usd": 0.00}
