"""Connector region model — multi-region endpoints for latency-optimized routing (Phase 4)."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Numeric, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ConnectorRegion(Base):
    __tablename__ = "connector_regions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    connector_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("connectors.id"), nullable=False
    )
    region: Mapped[str] = mapped_column(String(32), nullable=False)
    # us-east-1, eu-west-1, ap-southeast-1, etc.

    endpoint_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    health_status: Mapped[str] = mapped_column(String(16), nullable=False, default="unknown")

    # Performance per region
    avg_latency_ms: Mapped[float | None] = mapped_column(Numeric(10, 2))
    uptime_pct: Mapped[float | None] = mapped_column(Numeric(5, 2))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        Index("idx_regions_connector", "connector_id"),
        Index("idx_regions_region", "region"),
        Index("idx_regions_active", "connector_id", "is_active", "region"),
    )
