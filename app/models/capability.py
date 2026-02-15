from datetime import datetime

from sqlalchemy import Boolean, DateTime, Index, SmallInteger, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Capability(Base):
    __tablename__ = "capabilities"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(128), nullable=False)
    required_output: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    optional_output: Mapped[dict] = mapped_column(JSONB, default=dict)
    min_trust_tier: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index("idx_capabilities_category", "category"),
        Index("idx_capabilities_active", "is_active", postgresql_where="is_active = true"),
    )
