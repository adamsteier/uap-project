"""Partner (BYOC) endpoints — Phase 2."""

import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.audit_log import AuditLog
from app.models.connector import Connector
from app.models.connector_review import ConnectorReview
from app.models.partner import Partner
from app.models.partner_credential import PartnerCredential
from app.models.settlement import Settlement
from app.models.transaction import Transaction

router = APIRouter()


# --- Schemas ---

class PartnerRegisterRequest(BaseModel):
    name: str
    email: str
    domain: str | None = None
    wallet_address: str | None = None
    contact_name: str | None = None
    description: str | None = None
    website: str | None = None


class PartnerRegisterResponse(BaseModel):
    partner_id: str
    status: str
    domain_verification_required: bool
    setup_fee_usd: float = 500.0


class ConnectorSubmitRequest(BaseModel):
    connector_id: str
    name: str
    capability_id: str
    endpoint_url: str
    version: str = "1.0.0"
    input_schema: dict
    output_schema: dict
    price_per_call: float
    health_check_url: str | None = None
    description: str | None = None


class ConnectorSubmitResponse(BaseModel):
    review_id: str
    connector_id: str
    status: str
    current_stage: int
    message: str


class ReviewStatusResponse(BaseModel):
    review_id: str
    connector_id: str
    overall_status: str
    current_stage: int
    stages: dict
    rejection_reason: str | None = None
    resubmission_deadline: str | None = None


class DashboardResponse(BaseModel):
    partner_id: str
    total_connectors: int
    active_connectors: int
    total_transactions: int
    total_revenue: float
    total_payouts: float
    connectors: list[dict]


class SettlementItem(BaseModel):
    id: str
    period_start: str
    period_end: str
    gross_revenue: float
    platform_fee: float
    partner_payout: float
    transaction_count: int
    payout_method: str
    payout_status: str


# --- Endpoints ---

@router.post("/partners/register", response_model=PartnerRegisterResponse)
async def register_partner(
    request: PartnerRegisterRequest,
    db: AsyncSession = Depends(get_db),
) -> PartnerRegisterResponse:
    """Register as a BYOC partner. Initiates identity verification."""
    # Check for existing partner with same email
    existing = await db.execute(
        select(Partner).where(Partner.email == request.email)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Partner with this email already exists")

    partner = Partner(
        name=request.name,
        email=request.email,
        domain=request.domain,
        wallet_address=request.wallet_address,
        contact_name=request.contact_name,
        description=request.description,
        website=request.website,
        status="pending",
    )
    db.add(partner)

    audit = AuditLog(
        event_type="partner.registered",
        actor_type="partner",
        actor_id=str(partner.id),
        resource_type="partner",
        resource_id=str(partner.id),
        details={"email": request.email, "domain": request.domain},
    )
    db.add(audit)

    await db.commit()
    await db.refresh(partner)

    return PartnerRegisterResponse(
        partner_id=str(partner.id),
        status=partner.status,
        domain_verification_required=partner.domain is not None,
    )


@router.post(
    "/partners/{partner_id}/connectors",
    response_model=ConnectorSubmitResponse,
)
async def submit_connector(
    partner_id: str,
    request: ConnectorSubmitRequest,
    db: AsyncSession = Depends(get_db),
) -> ConnectorSubmitResponse:
    """Submit a new connector for review."""
    partner = await db.get(Partner, uuid.UUID(partner_id))
    if not partner:
        raise HTTPException(status_code=404, detail="Partner not found")

    # Create the connector in inactive state
    connector = Connector(
        id=request.connector_id,
        capability_id=request.capability_id,
        name=request.name,
        version=request.version,
        provider_type="partner",
        partner_id=partner_id,
        endpoint_url=request.endpoint_url,
        price_per_call=request.price_per_call,
        input_schema=request.input_schema,
        output_schema=request.output_schema,
        health_check_url=request.health_check_url,
        is_active=False,
        status="in_review",
    )
    db.add(connector)

    # Create review record
    review = ConnectorReview(
        connector_id=request.connector_id,
        partner_id=partner.id,
        manifest={
            "connector_id": request.connector_id,
            "name": request.name,
            "capability_id": request.capability_id,
            "endpoint_url": request.endpoint_url,
            "version": request.version,
            "input_schema": request.input_schema,
            "output_schema": request.output_schema,
            "price_per_call": request.price_per_call,
        },
        current_stage=1,
        overall_status="in_review",
    )
    db.add(review)

    # Stage 1: Auto schema validation
    schema_valid = (
        isinstance(request.input_schema, dict)
        and "type" in request.input_schema
        and isinstance(request.output_schema, dict)
        and "type" in request.output_schema
    )
    if schema_valid:
        review.stage_1_status = "passed"
        review.stage_1_notes = "Schema validation passed automatically"
        review.stage_1_completed_at = datetime.now(timezone.utc)
        review.current_stage = 2
        message = "Submitted. Stage 1 (schema validation) passed. Awaiting Stage 2 (security audit)."
    else:
        review.stage_1_status = "failed"
        review.stage_1_notes = "Invalid schema: must include 'type' field"
        review.stage_1_completed_at = datetime.now(timezone.utc)
        review.overall_status = "rejected"
        review.rejection_reason = "Schema validation failed"
        review.resubmission_deadline = datetime.now(timezone.utc) + timedelta(days=30)
        message = "Schema validation failed. Fix and resubmit within 30 days."

    await db.commit()
    await db.refresh(review)

    return ConnectorSubmitResponse(
        review_id=str(review.id),
        connector_id=request.connector_id,
        status=review.overall_status,
        current_stage=review.current_stage,
        message=message,
    )


@router.get(
    "/partners/{partner_id}/connectors/{connector_id}/review",
    response_model=ReviewStatusResponse,
)
async def get_review_status(
    partner_id: str,
    connector_id: str,
    db: AsyncSession = Depends(get_db),
) -> ReviewStatusResponse:
    """Check the current status of a connector review."""
    result = await db.execute(
        select(ConnectorReview).where(
            ConnectorReview.connector_id == connector_id,
            ConnectorReview.partner_id == uuid.UUID(partner_id),
        ).order_by(ConnectorReview.created_at.desc())
    )
    review = result.scalar_one_or_none()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")

    return ReviewStatusResponse(
        review_id=str(review.id),
        connector_id=connector_id,
        overall_status=review.overall_status,
        current_stage=review.current_stage,
        stages={
            "stage_1_schema_validation": {
                "status": review.stage_1_status,
                "notes": review.stage_1_notes,
                "completed_at": review.stage_1_completed_at.isoformat() if review.stage_1_completed_at else None,
            },
            "stage_2_security_audit": {
                "status": review.stage_2_status,
                "notes": review.stage_2_notes,
                "completed_at": review.stage_2_completed_at.isoformat() if review.stage_2_completed_at else None,
            },
            "stage_3_reliability_test": {
                "status": review.stage_3_status,
                "notes": review.stage_3_notes,
                "completed_at": review.stage_3_completed_at.isoformat() if review.stage_3_completed_at else None,
            },
            "stage_4_compliance": {
                "status": review.stage_4_status,
                "notes": review.stage_4_notes,
                "completed_at": review.stage_4_completed_at.isoformat() if review.stage_4_completed_at else None,
            },
        },
        rejection_reason=review.rejection_reason,
        resubmission_deadline=review.resubmission_deadline.isoformat() if review.resubmission_deadline else None,
    )


@router.get("/partners/{partner_id}/dashboard", response_model=DashboardResponse)
async def get_partner_dashboard(
    partner_id: str,
    db: AsyncSession = Depends(get_db),
) -> DashboardResponse:
    """Partner analytics dashboard data."""
    partner = await db.get(Partner, uuid.UUID(partner_id))
    if not partner:
        raise HTTPException(status_code=404, detail="Partner not found")

    # Get connectors
    conn_result = await db.execute(
        select(Connector).where(Connector.partner_id == partner_id)
    )
    connectors = conn_result.scalars().all()
    connector_ids = [c.id for c in connectors]

    # Transaction stats
    total_txns = 0
    total_revenue = 0.0
    if connector_ids:
        stats = await db.execute(
            select(
                func.count(Transaction.id),
                func.coalesce(func.sum(Transaction.amount_usd), 0),
            ).where(Transaction.connector_id.in_(connector_ids))
        )
        row = stats.one()
        total_txns = row[0]
        total_revenue = float(row[1])

    # Settlement totals
    settle_result = await db.execute(
        select(func.coalesce(func.sum(Settlement.partner_payout), 0)).where(
            Settlement.partner_id == partner.id,
            Settlement.payout_status == "completed",
        )
    )
    total_payouts = float(settle_result.scalar())

    connector_data = [
        {
            "id": c.id,
            "name": c.name,
            "capability_id": c.capability_id,
            "is_active": c.is_active,
            "status": c.status,
            "health_status": c.health_status,
            "avg_latency_ms": float(c.avg_latency_ms) if c.avg_latency_ms else None,
            "price_per_call": float(c.price_per_call),
        }
        for c in connectors
    ]

    return DashboardResponse(
        partner_id=str(partner.id),
        total_connectors=len(connectors),
        active_connectors=sum(1 for c in connectors if c.is_active),
        total_transactions=total_txns,
        total_revenue=total_revenue,
        total_payouts=total_payouts,
        connectors=connector_data,
    )


@router.get("/partners/{partner_id}/settlements")
async def list_settlements(
    partner_id: str,
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Paginated settlement history."""
    partner = await db.get(Partner, uuid.UUID(partner_id))
    if not partner:
        raise HTTPException(status_code=404, detail="Partner not found")

    query = select(Settlement).where(Settlement.partner_id == partner.id)
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    query = query.order_by(Settlement.period_end.desc())
    query = query.offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(query)
    settlements = result.scalars().all()

    items = [
        {
            "id": str(s.id),
            "period_start": s.period_start.isoformat(),
            "period_end": s.period_end.isoformat(),
            "gross_revenue": float(s.gross_revenue),
            "platform_fee": float(s.platform_fee),
            "partner_payout": float(s.partner_payout),
            "transaction_count": s.transaction_count,
            "payout_method": s.payout_method,
            "payout_status": s.payout_status,
        }
        for s in settlements
    ]

    return {
        "settlements": items,
        "pagination": {"page": page, "per_page": per_page, "total": total},
    }
