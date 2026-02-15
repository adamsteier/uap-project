"""Marketplace endpoints — Phase 3."""

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_account
from app.db.session import get_db
from app.models.account import Account
from app.models.connector import Connector
from app.models.connector_sla import ConnectorSLA
from app.models.marketplace_rating import MarketplaceRating
from app.models.transaction import Transaction

router = APIRouter()


class RateRequest(BaseModel):
    rating: int  # 1-5
    review: str | None = None


class ConnectorBenchmarks(BaseModel):
    connector_id: str
    name: str
    capability_id: str
    provider: str
    version: str
    avg_latency_ms: float | None
    p95_latency_ms: float | None
    p99_latency_ms: float | None
    uptime_30d: float | None
    error_rate_7d: float | None
    reliability_score: float | None
    avg_rating: float | None
    rating_count: int
    total_transactions: int
    price_per_call: float
    sla_badge: str | None


@router.get("/marketplace")
async def browse_marketplace(
    category: str | None = None,
    search: str | None = None,
    sort_by: str = Query(default="reliability", pattern="^(reliability|price|latency|rating)$"),
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Browse the public connector marketplace."""
    query = select(Connector).where(Connector.is_active == True)

    if category:
        query = query.where(Connector.capability_id == category)
    if search:
        query = query.where(
            Connector.name.ilike(f"%{search}%")
            | Connector.id.ilike(f"%{search}%")
        )

    # Count
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    # Sort
    if sort_by == "price":
        query = query.order_by(Connector.price_per_call.asc())
    elif sort_by == "latency":
        query = query.order_by(Connector.avg_latency_ms.asc().nullslast())
    elif sort_by == "rating":
        query = query.order_by(Connector.reliability_score.desc().nullslast())
    else:  # reliability
        query = query.order_by(Connector.reliability_score.desc().nullslast())

    query = query.offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(query)
    connectors = result.scalars().all()

    items = []
    for c in connectors:
        # Get rating stats
        rating_result = await db.execute(
            select(
                func.avg(MarketplaceRating.rating),
                func.count(MarketplaceRating.id),
            ).where(MarketplaceRating.connector_id == c.id)
        )
        avg_rating, rating_count = rating_result.one()

        # Get SLA badge
        sla_result = await db.execute(
            select(ConnectorSLA.badge_level).where(ConnectorSLA.connector_id == c.id)
        )
        sla_badge = sla_result.scalar_one_or_none()

        items.append({
            "id": c.id,
            "name": c.name,
            "capability_id": c.capability_id,
            "provider": c.provider_type,
            "version": c.version,
            "price_per_call": float(c.price_per_call),
            "avg_latency_ms": float(c.avg_latency_ms) if c.avg_latency_ms else None,
            "reliability_score": float(c.reliability_score) if c.reliability_score else None,
            "avg_rating": round(float(avg_rating), 1) if avg_rating else None,
            "rating_count": rating_count,
            "sla_badge": sla_badge,
            "latency_class": c.latency_class,
        })

    return {
        "connectors": items,
        "pagination": {"page": page, "per_page": per_page, "total": total},
    }


@router.post("/marketplace/{connector_id}/rate")
async def rate_connector(
    connector_id: str,
    request: RateRequest,
    account: Account = Depends(get_current_account),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Submit a rating for a connector. Requires 5+ transactions."""
    if not 1 <= request.rating <= 5:
        raise HTTPException(status_code=422, detail="Rating must be between 1 and 5")

    connector = await db.get(Connector, connector_id)
    if not connector:
        raise HTTPException(status_code=404, detail="Connector not found")

    # Check minimum transaction count
    tx_count_result = await db.execute(
        select(func.count(Transaction.id)).where(
            Transaction.account_id == account.id,
            Transaction.connector_id == connector_id,
            Transaction.response_status == "success",
        )
    )
    tx_count = tx_count_result.scalar()
    if tx_count < 5:
        raise HTTPException(
            status_code=403,
            detail=f"Need 5+ successful transactions to rate. You have {tx_count}.",
        )

    # Upsert rating
    existing = await db.execute(
        select(MarketplaceRating).where(
            MarketplaceRating.connector_id == connector_id,
            MarketplaceRating.account_id == account.id,
        )
    )
    rating = existing.scalar_one_or_none()

    if rating:
        rating.rating = request.rating
        rating.review = request.review
        rating.transaction_count = tx_count
    else:
        rating = MarketplaceRating(
            connector_id=connector_id,
            account_id=account.id,
            rating=request.rating,
            review=request.review,
            transaction_count=tx_count,
        )
        db.add(rating)

    await db.commit()
    return {"status": "rated", "rating": request.rating}


@router.get("/marketplace/{connector_id}/benchmarks")
async def get_benchmarks(
    connector_id: str,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Full transparent benchmarks for a connector. Open to all."""
    connector = await db.get(Connector, connector_id)
    if not connector:
        raise HTTPException(status_code=404, detail="Connector not found")

    # Rating stats
    rating_result = await db.execute(
        select(
            func.avg(MarketplaceRating.rating),
            func.count(MarketplaceRating.id),
        ).where(MarketplaceRating.connector_id == connector_id)
    )
    avg_rating, rating_count = rating_result.one()

    # Transaction count
    tx_result = await db.execute(
        select(func.count(Transaction.id)).where(
            Transaction.connector_id == connector_id
        )
    )
    total_txns = tx_result.scalar()

    # SLA
    sla_result = await db.execute(
        select(ConnectorSLA).where(ConnectorSLA.connector_id == connector_id)
    )
    sla = sla_result.scalar_one_or_none()

    return {
        "connector_id": connector_id,
        "name": connector.name,
        "capability_id": connector.capability_id,
        "provider": connector.provider_type,
        "version": connector.version,
        "avg_latency_ms": float(connector.avg_latency_ms) if connector.avg_latency_ms else None,
        "p95_latency_ms": float(connector.p95_latency_ms) if connector.p95_latency_ms else None,
        "p99_latency_ms": float(connector.p99_latency_ms) if connector.p99_latency_ms else None,
        "uptime_30d": float(connector.uptime_30d) if connector.uptime_30d else None,
        "error_rate_7d": float(connector.error_rate_7d) if connector.error_rate_7d else None,
        "reliability_score": float(connector.reliability_score) if connector.reliability_score else None,
        "avg_rating": round(float(avg_rating), 1) if avg_rating else None,
        "rating_count": rating_count,
        "total_transactions": total_txns,
        "price_per_call": float(connector.price_per_call),
        "sla": {
            "badge_level": sla.badge_level,
            "uptime_guarantee": float(sla.uptime_pct),
            "max_latency_ms": sla.max_latency_ms,
            "is_compliant": sla.is_compliant,
            "compliant_since": sla.compliant_since.isoformat() if sla.compliant_since else None,
        } if sla else None,
    }
