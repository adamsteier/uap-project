import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    account_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=False
    )
    connector_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("connectors.id"), nullable=False
    )
    capability_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("capabilities.id"), nullable=False
    )

    # Request
    request_params: Mapped[dict] = mapped_column(JSONB, nullable=False)
    request_method: Mapped[str] = mapped_column(String(8), nullable=False)

    # Routing
    route_method: Mapped[str] = mapped_column(String(16), nullable=False)
    route_reason: Mapped[str | None] = mapped_column(String(255))

    # Response
    response_status: Mapped[str] = mapped_column(String(16), nullable=False)
    response_data: Mapped[dict | None] = mapped_column(JSONB)
    response_latency_ms: Mapped[int | None] = mapped_column(Integer)
    error_code: Mapped[str | None] = mapped_column(String(64))
    error_message: Mapped[str | None] = mapped_column(Text)

    # Payment
    payment_method: Mapped[str] = mapped_column(String(16), nullable=False)
    payment_status: Mapped[str] = mapped_column(String(16), nullable=False)
    amount_usd: Mapped[float] = mapped_column(Numeric(10, 4), nullable=False)
    stripe_payment_intent_id: Mapped[str | None] = mapped_column(String(128))
    usdc_tx_hash: Mapped[str | None] = mapped_column(String(128))

    # Cache
    cache_hit: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    cache_age_seconds: Mapped[int | None] = mapped_column(Integer)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    __table_args__ = (
        Index("idx_tx_account", "account_id", "created_at"),
        Index("idx_tx_connector", "connector_id", "created_at"),
        Index("idx_tx_capability", "capability_id", "created_at"),
        Index(
            "idx_tx_payment_status",
            "payment_status",
            postgresql_where="payment_status = 'held'",
        ),
        Index("idx_tx_created", "created_at"),
    )
