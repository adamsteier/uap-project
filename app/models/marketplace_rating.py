"""Marketplace rating model — user ratings and reviews for connectors (Phase 3)."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, SmallInteger, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class MarketplaceRating(Base):
    __tablename__ = "marketplace_ratings"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    connector_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("connectors.id"), nullable=False
    )
    account_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=False
    )

    rating: Mapped[int] = mapped_column(SmallInteger, nullable=False)  # 1-5
    review: Mapped[str | None] = mapped_column(Text)
    transaction_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    # How many txns the user had with this connector at time of rating

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index("idx_ratings_connector", "connector_id"),
        Index("idx_ratings_account", "account_id"),
        Index("idx_ratings_unique", "connector_id", "account_id", unique=True),
    )
