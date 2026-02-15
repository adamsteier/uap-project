"""Connector SLA model — declared SLA guarantees with monitoring (Phase 4)."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, Numeric, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ConnectorSLA(Base):
    __tablename__ = "connector_slas"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    connector_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("connectors.id"), nullable=False, unique=True
    )

    # Declared guarantees
    uptime_pct: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=99.0)
    max_latency_ms: Mapped[int] = mapped_column(Integer, nullable=False, default=5000)
    max_error_rate: Mapped[float] = mapped_column(Numeric(5, 4), nullable=False, default=0.01)

    # Current compliance
    current_uptime_pct: Mapped[float | None] = mapped_column(Numeric(5, 2))
    current_avg_latency_ms: Mapped[float | None] = mapped_column(Numeric(10, 2))
    current_error_rate: Mapped[float | None] = mapped_column(Numeric(5, 4))
    is_compliant: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # Badge: gold (30+ days compliant), silver (7+ days), bronze (declared)
    badge_level: Mapped[str] = mapped_column(String(16), nullable=False, default="bronze")
    compliant_since: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_violation_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    # Monitoring
    check_interval_s: Mapped[int] = mapped_column(Integer, nullable=False, default=300)
    last_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    violation_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index("idx_sla_connector", "connector_id"),
        Index("idx_sla_badge", "badge_level"),
    )
