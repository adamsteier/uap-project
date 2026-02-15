from datetime import datetime

from pydantic import BaseModel


class AccountCreateRequest(BaseModel):
    wallet_address: str | None = None
    email: str | None = None
    display_name: str | None = None


class AccountCreateResponse(BaseModel):
    account_id: str
    api_key: str
    trust_tier: int
    created_at: datetime


class PaymentMethodInfo(BaseModel):
    type: str
    wallet: str | None = None
    last4: str | None = None


class AccountDetailResponse(BaseModel):
    account_id: str
    trust_tier: int
    routing_strategy: str
    preferred_connectors: dict[str, str]
    daily_spend_limit: float | None
    daily_spend_used: float
    daily_spend_resets_at: datetime | None
    total_transactions: int
    total_spend_usd: float
    payment_methods: list[PaymentMethodInfo]


class AccountPreferencesRequest(BaseModel):
    routing_strategy: str | None = None
    preferred_connectors: dict[str, str] | None = None
    latency_tolerance: str | None = None
    max_price_per_call: float | None = None
    daily_spend_limit: float | None = None
