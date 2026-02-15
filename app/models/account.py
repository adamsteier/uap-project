import uuid
from datetime import datetime

from sqlalchemy import DateTime, Index, Integer, Numeric, SmallInteger, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    wallet_address: Mapped[str | None] = mapped_column(String(128), unique=True)
    stripe_customer_id: Mapped[str | None] = mapped_column(String(64), unique=True)
    trust_tier: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    display_name: Mapped[str | None] = mapped_column(String(255))
    email: Mapped[str | None] = mapped_column(String(320))
    api_key_hash: Mapped[str | None] = mapped_column(String(256))
    api_key_prefix: Mapped[str | None] = mapped_column(String(12))
    routing_strategy: Mapped[str] = mapped_column(String(32), default="auto")
    preferred_connectors: Mapped[dict] = mapped_column(JSONB, default=dict)
    max_price_per_call: Mapped[float | None] = mapped_column(Numeric(10, 4))
    daily_spend_limit: Mapped[float | None] = mapped_column(Numeric(10, 2))
    daily_spend_used: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    daily_spend_reset_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index("idx_accounts_wallet", "wallet_address", postgresql_where="wallet_address IS NOT NULL"),
        Index("idx_accounts_stripe", "stripe_customer_id", postgresql_where="stripe_customer_id IS NOT NULL"),
        Index("idx_accounts_trust_tier", "trust_tier"),
        Index("idx_accounts_api_key_prefix", "api_key_prefix", postgresql_where="api_key_prefix IS NOT NULL"),
    )
