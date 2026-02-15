"""Settlement model — tracks aggregated payouts to partners."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, Numeric, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Settlement(Base):
    __tablename__ = "settlements"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    partner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("partners.id"), nullable=False
    )

    # Period
    period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # Amounts
    gross_revenue: Mapped[float] = mapped_column(Numeric(12, 4), nullable=False, default=0)
    platform_fee: Mapped[float] = mapped_column(Numeric(12, 4), nullable=False, default=0)
    partner_payout: Mapped[float] = mapped_column(Numeric(12, 4), nullable=False, default=0)
    transaction_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Payment
    payout_method: Mapped[str] = mapped_column(String(16), nullable=False)  # usdc, stripe
    payout_status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")
    # pending, processing, completed, failed
    payout_tx_hash: Mapped[str | None] = mapped_column(String(128))
    stripe_transfer_id: Mapped[str | None] = mapped_column(String(128))

    # Details
    details: Mapped[dict] = mapped_column(JSONB, default=dict)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    __table_args__ = (
        Index("idx_settlements_partner", "partner_id", "period_start"),
        Index("idx_settlements_status", "payout_status"),
    )
