"""Connector version model — supports versioned deployments with canary rollouts (Phase 3)."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, Numeric, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ConnectorVersion(Base):
    __tablename__ = "connector_versions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    connector_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("connectors.id"), nullable=False
    )
    version: Mapped[str] = mapped_column(String(32), nullable=False)
    endpoint_url: Mapped[str] = mapped_column(String(2048), nullable=False)

    # Canary config
    traffic_pct: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_canary: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # Rollout
    canary_started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    promoted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    rolled_back_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    # Performance
    error_rate: Mapped[float | None] = mapped_column(Numeric(5, 4))
    avg_latency_ms: Mapped[float | None] = mapped_column(Numeric(10, 2))
    request_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_rate_threshold: Mapped[float] = mapped_column(Numeric(5, 4), nullable=False, default=0.05)

    # Schema changes
    input_schema: Mapped[dict | None] = mapped_column(JSONB)
    output_schema: Mapped[dict | None] = mapped_column(JSONB)
    changelog: Mapped[str | None] = mapped_column(String(2048))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        Index("idx_versions_connector", "connector_id"),
        Index("idx_versions_active", "connector_id", "is_active"),
    )
