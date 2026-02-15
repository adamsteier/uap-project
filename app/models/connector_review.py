"""Connector review model — tracks the 4-stage certification pipeline."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, SmallInteger, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ConnectorReview(Base):
    __tablename__ = "connector_reviews"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    connector_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("connectors.id"), nullable=False
    )
    partner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("partners.id"), nullable=False
    )

    # Manifest submitted for review
    manifest: Mapped[dict] = mapped_column(JSONB, nullable=False)

    # Review stages: 1=schema_validation, 2=security_audit, 3=reliability_test, 4=compliance
    current_stage: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=1)
    overall_status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")
    # pending, in_review, approved, rejected

    # Stage results
    stage_1_status: Mapped[str] = mapped_column(String(16), nullable=False, default="pending")
    stage_1_notes: Mapped[str | None] = mapped_column(Text)
    stage_1_completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    stage_2_status: Mapped[str] = mapped_column(String(16), nullable=False, default="pending")
    stage_2_notes: Mapped[str | None] = mapped_column(Text)
    stage_2_completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    stage_3_status: Mapped[str] = mapped_column(String(16), nullable=False, default="pending")
    stage_3_notes: Mapped[str | None] = mapped_column(Text)
    stage_3_completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    stage_4_status: Mapped[str] = mapped_column(String(16), nullable=False, default="pending")
    stage_4_notes: Mapped[str | None] = mapped_column(Text)
    stage_4_completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    # Reviewer
    reviewer_id: Mapped[str | None] = mapped_column(String(128))
    rejection_reason: Mapped[str | None] = mapped_column(Text)
    resubmission_deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index("idx_reviews_connector", "connector_id"),
        Index("idx_reviews_partner", "partner_id"),
        Index("idx_reviews_status", "overall_status"),
    )
