"""Connector version / canary deployment endpoints — Phase 3."""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.connector import Connector
from app.models.connector_version import ConnectorVersion

router = APIRouter()


class DeployVersionRequest(BaseModel):
    version: str
    endpoint_url: str
    canary_pct: float = 10.0  # % of traffic to new version
    error_rate_threshold: float = 0.05  # Auto-rollback if exceeded
    input_schema: dict | None = None
    output_schema: dict | None = None
    changelog: str | None = None


@router.put("/partners/{partner_id}/connectors/{connector_id}/versions")
async def deploy_version(
    partner_id: str,
    connector_id: str,
    request: DeployVersionRequest,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Deploy a new version of a connector with canary rollout."""
    connector = await db.get(Connector, connector_id)
    if not connector:
        raise HTTPException(status_code=404, detail="Connector not found")
    if connector.partner_id != partner_id:
        raise HTTPException(status_code=403, detail="Not your connector")

    if not 0 < request.canary_pct <= 100:
        raise HTTPException(status_code=422, detail="canary_pct must be between 0 and 100")

    # Deactivate existing canaries
    existing = await db.execute(
        select(ConnectorVersion).where(
            ConnectorVersion.connector_id == connector_id,
            ConnectorVersion.is_canary == True,
        )
    )
    for old_canary in existing.scalars().all():
        old_canary.is_canary = False
        old_canary.rolled_back_at = datetime.now(timezone.utc)

    # Create new version
    version = ConnectorVersion(
        connector_id=connector_id,
        version=request.version,
        endpoint_url=request.endpoint_url,
        traffic_pct=request.canary_pct,
        is_active=True,
        is_canary=True,
        canary_started_at=datetime.now(timezone.utc),
        error_rate_threshold=request.error_rate_threshold,
        input_schema=request.input_schema,
        output_schema=request.output_schema,
        changelog=request.changelog,
    )
    db.add(version)
    await db.commit()
    await db.refresh(version)

    return {
        "version_id": str(version.id),
        "connector_id": connector_id,
        "version": request.version,
        "status": "canary_active",
        "traffic_pct": request.canary_pct,
        "error_rate_threshold": request.error_rate_threshold,
        "message": f"Canary deployed at {request.canary_pct}% traffic. Auto-rollback if error rate > {request.error_rate_threshold}",
    }


@router.get("/partners/{partner_id}/connectors/{connector_id}/versions")
async def list_versions(
    partner_id: str,
    connector_id: str,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """List all versions for a connector."""
    connector = await db.get(Connector, connector_id)
    if not connector:
        raise HTTPException(status_code=404, detail="Connector not found")

    result = await db.execute(
        select(ConnectorVersion)
        .where(ConnectorVersion.connector_id == connector_id)
        .order_by(ConnectorVersion.created_at.desc())
    )
    versions = result.scalars().all()

    return {
        "connector_id": connector_id,
        "versions": [
            {
                "id": str(v.id),
                "version": v.version,
                "endpoint_url": v.endpoint_url,
                "traffic_pct": float(v.traffic_pct),
                "is_active": v.is_active,
                "is_canary": v.is_canary,
                "error_rate": float(v.error_rate) if v.error_rate else None,
                "request_count": v.request_count,
                "canary_started_at": v.canary_started_at.isoformat() if v.canary_started_at else None,
                "promoted_at": v.promoted_at.isoformat() if v.promoted_at else None,
                "rolled_back_at": v.rolled_back_at.isoformat() if v.rolled_back_at else None,
                "changelog": v.changelog,
            }
            for v in versions
        ],
    }
