"""Enterprise endpoints — Phase 4."""

import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_account
from app.db.session import get_db
from app.models.account import Account
from app.models.audit_log import AuditLog
from app.models.connector import Connector
from app.models.connector_sla import ConnectorSLA
from app.models.enterprise_account import EnterpriseAccount

router = APIRouter()


@router.get("/connectors/{connector_id}/sla")
async def get_connector_sla(
    connector_id: str,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """View a connector's SLA guarantees and current compliance."""
    connector = await db.get(Connector, connector_id)
    if not connector:
        raise HTTPException(status_code=404, detail="Connector not found")

    result = await db.execute(
        select(ConnectorSLA).where(ConnectorSLA.connector_id == connector_id)
    )
    sla = result.scalar_one_or_none()

    if not sla:
        return {
            "connector_id": connector_id,
            "sla_declared": False,
            "message": "No SLA declared for this connector",
        }

    return {
        "connector_id": connector_id,
        "sla_declared": True,
        "guarantees": {
            "uptime_pct": float(sla.uptime_pct),
            "max_latency_ms": sla.max_latency_ms,
            "max_error_rate": float(sla.max_error_rate),
        },
        "current_performance": {
            "uptime_pct": float(sla.current_uptime_pct) if sla.current_uptime_pct else None,
            "avg_latency_ms": float(sla.current_avg_latency_ms) if sla.current_avg_latency_ms else None,
            "error_rate": float(sla.current_error_rate) if sla.current_error_rate else None,
        },
        "compliance": {
            "is_compliant": sla.is_compliant,
            "badge_level": sla.badge_level,
            "compliant_since": sla.compliant_since.isoformat() if sla.compliant_since else None,
            "last_violation": sla.last_violation_at.isoformat() if sla.last_violation_at else None,
            "violation_count": sla.violation_count,
        },
    }


@router.get("/enterprise/audit-export")
async def audit_export(
    from_date: str | None = Query(default=None, alias="from"),
    to_date: str | None = Query(default=None, alias="to"),
    event_type: str | None = None,
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=100, ge=1, le=1000),
    account: Account = Depends(get_current_account),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Export audit logs for the enterprise account."""
    # Verify enterprise status
    result = await db.execute(
        select(EnterpriseAccount).where(EnterpriseAccount.account_id == account.id)
    )
    enterprise = result.scalar_one_or_none()
    if not enterprise:
        raise HTTPException(status_code=403, detail="Enterprise account required")

    query = select(AuditLog).where(
        AuditLog.actor_id == str(account.id)
    )

    if from_date:
        query = query.where(AuditLog.created_at >= datetime.fromisoformat(from_date))
    if to_date:
        query = query.where(AuditLog.created_at <= datetime.fromisoformat(to_date))
    if event_type:
        query = query.where(AuditLog.event_type == event_type)

    query = query.order_by(AuditLog.created_at.desc())
    query = query.offset((page - 1) * per_page).limit(per_page)

    result = await db.execute(query)
    logs = result.scalars().all()

    # Update last export timestamp
    enterprise.last_audit_export = datetime.now()
    await db.commit()

    return {
        "audit_logs": [
            {
                "id": log.id,
                "event_type": log.event_type,
                "actor_type": log.actor_type,
                "actor_id": log.actor_id,
                "resource_type": log.resource_type,
                "resource_id": log.resource_id,
                "details": log.details,
                "created_at": log.created_at.isoformat(),
            }
            for log in logs
        ],
        "pagination": {"page": page, "per_page": per_page},
    }
