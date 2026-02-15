"""Partner credential model — stores references to secrets in the credential vault."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class PartnerCredential(Base):
    __tablename__ = "partner_credentials"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    partner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("partners.id"), nullable=False
    )
    connector_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("connectors.id"), nullable=False
    )

    # Vault reference (never store raw secrets in DB)
    vault_path: Mapped[str] = mapped_column(String(512), nullable=False)
    vault_version: Mapped[str] = mapped_column(String(64), nullable=False, default="1")
    credential_type: Mapped[str] = mapped_column(String(32), nullable=False, default="api_key")
    # api_key, oauth_token, basic_auth, hmac_secret

    # Status
    is_active: Mapped[bool] = mapped_column(default=True)
    last_rotated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index("idx_partner_creds_partner", "partner_id"),
        Index("idx_partner_creds_connector", "connector_id"),
    )
