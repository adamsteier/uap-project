from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Connector(Base):
    __tablename__ = "connectors"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    capability_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("capabilities.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    version: Mapped[str] = mapped_column(String(32), nullable=False, default="1.0.0")
    provider_type: Mapped[str] = mapped_column(String(16), nullable=False, default="uap")
    partner_id: Mapped[str | None] = mapped_column(String(128))

    # Endpoint configuration
    endpoint_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    endpoint_method: Mapped[str] = mapped_column(String(8), nullable=False, default="POST")
    timeout_ms: Mapped[int] = mapped_column(Integer, nullable=False, default=10000)
    retry_max: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=2)
    retry_backoff_ms: Mapped[int] = mapped_column(Integer, nullable=False, default=1000)

    # Classification
    latency_class: Mapped[str] = mapped_column(String(16), nullable=False, default="fast")
    data_source: Mapped[str | None] = mapped_column(String(32), default="direct_feed")
    freshness_seconds: Mapped[int | None] = mapped_column(Integer, default=3600)
    trust_tier_required: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)

    # Pricing
    price_per_call: Mapped[float] = mapped_column(Numeric(10, 4), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), nullable=False, default="USD")

    # Schemas
    input_schema: Mapped[dict] = mapped_column(JSONB, nullable=False)
    output_schema: Mapped[dict] = mapped_column(JSONB, nullable=False)
    extra_output_fields: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)

    # Health
    health_check_url: Mapped[str | None] = mapped_column(String(2048))
    health_check_interval_s: Mapped[int | None] = mapped_column(Integer, default=60)
    health_status: Mapped[str] = mapped_column(String(16), nullable=False, default="unknown")
    health_last_check: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    health_consecutive_failures: Mapped[int] = mapped_column(SmallInteger, default=0)
    unhealthy_threshold: Mapped[int] = mapped_column(SmallInteger, default=3)

    # Metrics
    avg_latency_ms: Mapped[float | None] = mapped_column(Numeric(10, 2))
    p95_latency_ms: Mapped[float | None] = mapped_column(Numeric(10, 2))
    p99_latency_ms: Mapped[float | None] = mapped_column(Numeric(10, 2))
    uptime_7d: Mapped[float | None] = mapped_column(Numeric(5, 2))
    uptime_30d: Mapped[float | None] = mapped_column(Numeric(5, 2))
    error_rate_7d: Mapped[float | None] = mapped_column(Numeric(5, 4))
    reliability_score: Mapped[float | None] = mapped_column(Numeric(5, 2))
    routing_share: Mapped[float | None] = mapped_column(Numeric(5, 4))

    # Status
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="active")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    manifest_data: Mapped[dict | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index("idx_connectors_capability", "capability_id"),
        Index(
            "idx_connectors_active",
            "is_active",
            "status",
            postgresql_where="is_active = true",
        ),
        Index("idx_connectors_health", "health_status"),
        Index("idx_connectors_provider", "provider_type"),
    )
