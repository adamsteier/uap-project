from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.capability import Capability
from app.models.connector import Connector
from app.schemas.capability import (
    CapabilityConnectorsResponse,
    CapabilityListResponse,
    CapabilitySummary,
    ConnectorDetail,
    LatencyRange,
    PriceRange,
)
from app.schemas.common import PaginationInfo

router = APIRouter()


@router.get("/capabilities", response_model=CapabilityListResponse)
async def list_capabilities(
    category: str | None = None,
    trust_tier: int | None = None,
    search: str | None = None,
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> CapabilityListResponse:
    """List all available capabilities. No auth required."""
    query = select(Capability).where(Capability.is_active == True)

    if category:
        query = query.where(Capability.category == category)
    if trust_tier is not None:
        query = query.where(Capability.min_trust_tier <= trust_tier)
    if search:
        query = query.where(
            Capability.name.ilike(f"%{search}%")
            | Capability.description.ilike(f"%{search}%")
        )

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    # Paginate
    query = query.offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(query)
    capabilities = result.scalars().all()

    summaries = []
    for cap in capabilities:
        # Get connector stats for this capability
        conn_result = await db.execute(
            select(
                func.count(Connector.id).label("count"),
                func.min(Connector.price_per_call).label("min_price"),
                func.max(Connector.price_per_call).label("max_price"),
                func.min(Connector.avg_latency_ms).label("min_latency"),
                func.max(Connector.avg_latency_ms).label("max_latency"),
            ).where(
                Connector.capability_id == cap.id,
                Connector.is_active == True,
            )
        )
        stats = conn_result.one()

        summaries.append(
            CapabilitySummary(
                id=cap.id,
                name=cap.name,
                category=cap.category,
                description=cap.description,
                connector_count=stats.count,
                price_range=PriceRange(
                    min=float(stats.min_price or 0),
                    max=float(stats.max_price or 0),
                ),
                latency_range=LatencyRange(
                    min_ms=int(stats.min_latency or 0),
                    max_ms=int(stats.max_latency or 0),
                ),
                min_trust_tier=cap.min_trust_tier,
            )
        )

    return CapabilityListResponse(
        capabilities=summaries,
        pagination=PaginationInfo(page=page, per_page=per_page, total=total),
    )


@router.get(
    "/capabilities/{capability_id}/connectors",
    response_model=CapabilityConnectorsResponse,
)
async def list_capability_connectors(
    capability_id: str,
    db: AsyncSession = Depends(get_db),
) -> CapabilityConnectorsResponse:
    """List all connectors for a capability with benchmarks. No auth required."""
    # Verify capability exists
    cap = await db.get(Capability, capability_id)
    if not cap:
        raise HTTPException(status_code=404, detail=f"Capability not found: {capability_id}")

    result = await db.execute(
        select(Connector).where(
            Connector.capability_id == capability_id,
            Connector.is_active == True,
        )
    )
    connectors = result.scalars().all()

    details = [
        ConnectorDetail(
            id=c.id,
            provider=c.provider_type,
            version=c.version,
            latency_class=c.latency_class,
            avg_latency_ms=float(c.avg_latency_ms) if c.avg_latency_ms else None,
            p95_latency_ms=float(c.p95_latency_ms) if c.p95_latency_ms else None,
            uptime_30d=float(c.uptime_30d) if c.uptime_30d else None,
            error_rate_7d=float(c.error_rate_7d) if c.error_rate_7d else None,
            reliability_score=float(c.reliability_score) if c.reliability_score else None,
            cost_per_call=float(c.price_per_call),
            data_source=c.data_source,
            freshness=f"{c.freshness_seconds}s" if c.freshness_seconds else None,
            input_schema=c.input_schema,
            extra_output_fields=c.extra_output_fields or [],
            routing_share=float(c.routing_share) if c.routing_share else None,
        )
        for c in connectors
    ]

    return CapabilityConnectorsResponse(
        capability=capability_id,
        connectors=details,
    )
