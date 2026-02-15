"""Partner model — represents a BYOC partner organization."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Index, Numeric, SmallInteger, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Partner(Base):
    __tablename__ = "partners"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(320), nullable=False, unique=True)
    domain: Mapped[str | None] = mapped_column(String(255))
    domain_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    wallet_address: Mapped[str | None] = mapped_column(String(128))
    stripe_connect_id: Mapped[str | None] = mapped_column(String(64))

    # Revenue sharing
    revenue_share_pct: Mapped[float] = mapped_column(Numeric(5, 4), nullable=False, default=0.20)

    # Verification
    identity_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    trust_tier: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")
    # pending, active, suspended, deactivated

    # Contact
    contact_name: Mapped[str | None] = mapped_column(String(255))
    contact_phone: Mapped[str | None] = mapped_column(String(32))
    description: Mapped[str | None] = mapped_column(Text)
    website: Mapped[str | None] = mapped_column(String(2048))

    # Metadata
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, default=dict)
    setup_fee_paid: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    setup_fee_payment_id: Mapped[str | None] = mapped_column(String(128))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index("idx_partners_status", "status"),
        Index("idx_partners_email", "email"),
        Index("idx_partners_domain", "domain", postgresql_where="domain IS NOT NULL"),
    )
