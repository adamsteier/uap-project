from typing import Any

from pydantic import BaseModel


class PaymentInfo(BaseModel):
    method: str  # "usdc" | "stripe"
    stripe_payment_method_id: str | None = None
    usdc_tx_hash: str | None = None


class ExecuteOptions(BaseModel):
    latency_preference: str | None = None  # "real-time" | "fast" | "batch"
    max_price: float | None = None
    connector_id: str | None = None


class ExecuteRequest(BaseModel):
    tool: str
    params: dict[str, Any]
    payment: PaymentInfo
    options: ExecuteOptions | None = None


class AlternativeConnector(BaseModel):
    connector: str
    cost: float
    avg_latency_ms: int
    additional_fields: list[str] = []
    latency_class: str


class RoutingMetadata(BaseModel):
    served_by: str
    capability: str
    route_reason: str
    alternatives: list[AlternativeConnector] = []
    you_can_pin: str = "PUT /api/account/preferences"
    browse_all: str = ""


class ExecuteMeta(BaseModel):
    request_id: str
    transaction_id: str
    latency_ms: int
    cost_usd: float
    cache_hit: bool
    payment_status: str


class ExecuteResponse(BaseModel):
    status: str  # "success" | "accepted"
    data: dict[str, Any]
    meta: ExecuteMeta
    routing_metadata: RoutingMetadata
