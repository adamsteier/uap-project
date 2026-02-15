"""Tool routing service.

Resolves a tool identifier (capability ID or connector ID) to the best
connector based on account preferences, health status, latency, and cost.
"""

from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.connector import Connector


async def resolve_connector(
    tool: str,
    account_routing_strategy: str,
    preferred_connectors: dict[str, str],
    latency_preference: str | None,
    max_price: float | None,
    pinned_connector_id: str | None,
    db: AsyncSession,
) -> dict:
    """Resolve a tool identifier to a specific connector.

    Returns dict with:
      - connector: Connector ORM object
      - capability_id: str
      - route_method: str (direct | capability)
      - route_reason: str
      - alternatives: list[Connector]
    """
    # 1. If pinned connector_id from options, use directly
    if pinned_connector_id:
        result = await db.execute(
            select(Connector).where(
                Connector.id == pinned_connector_id,
                Connector.is_active == True,
            )
        )
        connector = result.scalar_one_or_none()
        if connector and connector.health_status != "unhealthy":
            return {
                "connector": connector,
                "capability_id": connector.capability_id,
                "route_method": "pinned",
                "route_reason": f"Pinned to {connector.id} by request",
                "alternatives": [],
            }

    # 2. Check if tool is a connector ID (direct match)
    result = await db.execute(
        select(Connector).where(
            Connector.id == tool,
            Connector.is_active == True,
        )
    )
    direct = result.scalar_one_or_none()
    if direct and direct.health_status != "unhealthy":
        return {
            "connector": direct,
            "capability_id": direct.capability_id,
            "route_method": "direct",
            "route_reason": f"Direct connector match: {tool}",
            "alternatives": [],
        }

    # 3. Treat tool as capability ID — query active healthy connectors
    result = await db.execute(
        select(Connector).where(
            Connector.capability_id == tool,
            Connector.is_active == True,
            Connector.health_status != "unhealthy",
        )
    )
    candidates = list(result.scalars().all())

    if not candidates:
        return None

    # 4. Filter by max_price
    if max_price is not None:
        candidates = [c for c in candidates if float(c.price_per_call) <= max_price]
        if not candidates:
            return None

    # 5. Check preferred connectors for this capability
    preferred_id = preferred_connectors.get(tool)
    if preferred_id:
        preferred = [c for c in candidates if c.id == preferred_id]
        if preferred:
            others = [c for c in candidates if c.id != preferred_id]
            return {
                "connector": preferred[0],
                "capability_id": tool,
                "route_method": "preferred",
                "route_reason": f"Account preferred connector: {preferred_id}",
                "alternatives": others[:3],
            }

    # 6. Score by strategy
    strategy = account_routing_strategy or "auto"

    if strategy == "cheapest":
        candidates.sort(key=lambda c: float(c.price_per_call))
        reason = f"Cheapest: ${float(candidates[0].price_per_call):.4f}/call"
    elif strategy == "fastest":
        candidates.sort(key=lambda c: float(c.avg_latency_ms or 9999))
        reason = f"Fastest: {candidates[0].avg_latency_ms}ms avg"
    else:  # "auto" — weighted score
        def auto_score(c: Connector) -> float:
            reliability = float(c.reliability_score or 0)
            price = float(c.price_per_call or 0)
            latency = float(c.avg_latency_ms or 9999)
            # Normalize: higher is better
            # Reliability: 0-100 scale, weight 0.4
            r_score = (reliability / 100.0) * 0.4
            # Price: invert, lower is better — cap at 1.0 for $0, 0 for $0.1
            p_score = max(0, (1.0 - price / 0.1)) * 0.3
            # Latency: invert, lower is better — cap at 1.0 for 0ms, 0 for 1000ms
            l_score = max(0, (1.0 - latency / 1000.0)) * 0.3
            return r_score + p_score + l_score

        candidates.sort(key=auto_score, reverse=True)
        reason = f"Auto-routed: best score ({auto_score(candidates[0]):.3f})"

    # Apply latency preference filter
    if latency_preference:
        filtered = [c for c in candidates if c.latency_class == latency_preference]
        if filtered:
            candidates = filtered

    return {
        "connector": candidates[0],
        "capability_id": tool,
        "route_method": "capability",
        "route_reason": reason,
        "alternatives": candidates[1:4],
    }
