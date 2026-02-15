"""Composed connector model — chains child connectors into workflows (Phase 4)."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, Numeric, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ComposedConnector(Base):
    __tablename__ = "composed_connectors"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    parent_connector_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("connectors.id"), nullable=False
    )
    child_connector_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("connectors.id"), nullable=False
    )

    # Chain ordering
    step_order: Mapped[int] = mapped_column(Integer, nullable=False)
    is_optional: Mapped[bool] = mapped_column(default=False)

    # Input/output mapping between steps
    input_mapping: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    output_mapping: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)

    # Pricing
    composition_premium: Mapped[float] = mapped_column(Numeric(10, 4), nullable=False, default=0)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        Index("idx_composed_parent", "parent_connector_id", "step_order"),
        Index("idx_composed_child", "child_connector_id"),
    )
