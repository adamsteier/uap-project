"""Enterprise account model — extended features for enterprise tier (Phase 4)."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, func
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class EnterpriseAccount(Base):
    __tablename__ = "enterprise_accounts"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    account_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=False, unique=True
    )

    # Custom limits
    custom_rate_limit: Mapped[int | None] = mapped_column(Integer)
    custom_daily_spend_limit: Mapped[float | None] = mapped_column()

    # Security
    ip_allowlist: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    require_ip_allowlist: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # Contract
    contract_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    contract_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    contract_terms: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Audit
    audit_retention_days: Mapped[int] = mapped_column(Integer, nullable=False, default=365)
    last_audit_export: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        Index("idx_enterprise_account", "account_id"),
    )
