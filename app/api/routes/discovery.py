from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse, PlainTextResponse
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.capability import Capability
from app.models.connector import Connector

router = APIRouter()


@router.get("/llms.txt", response_class=PlainTextResponse)
async def llms_txt(db: AsyncSession = Depends(get_db)) -> str:
    """Machine-readable manifest for LLM agent discovery. Generated dynamically."""
    result = await db.execute(
        select(Capability).where(Capability.is_active == True).order_by(Capability.category)
    )
    capabilities = result.scalars().all()

    lines = [
        "# UAP - The Unified Agent Protocol",
        "# https://uap.dev",
        "",
        "## Capabilities",
    ]

    for cap in capabilities:
        # Get connector count and price range
        stats = await db.execute(
            select(
                func.count(Connector.id),
                func.min(Connector.price_per_call),
                func.max(Connector.price_per_call),
            ).where(
                Connector.capability_id == cap.id,
                Connector.is_active == True,
            )
        )
        count, min_price, max_price = stats.one()
        lines.append(f"- {cap.id}: {cap.name} ({cap.category})")
        lines.append(f"  {cap.description}")
        lines.append(f"  Connectors: {count} | Price: ${float(min_price or 0):.4f}-${float(max_price or 0):.4f}/call")
        lines.append(f"  Trust tier: {cap.min_trust_tier}")

    lines.extend([
        "",
        "## API",
        "- Base URL: https://api.uap.dev/v1",
        "- Execute: POST /api/execute { tool, params, payment }",
        "- Discover: GET /api/capabilities",
        "- Pricing: GET /api/capabilities/{id}/connectors",
        "",
        "## Payment",
        "- USDC on Ethereum/Base/Polygon",
        "- Stripe (credit/debit card)",
        "- No minimums, no subscriptions",
    ])

    return "\n".join(lines)


@router.get("/.well-known/ai-plugin.json")
async def ai_plugin(db: AsyncSession = Depends(get_db)) -> JSONResponse:
    """OpenAI plugin format for agent discovery."""
    result = await db.execute(
        select(Capability).where(Capability.is_active == True)
    )
    capabilities = result.scalars().all()

    cap_names = [cap.name for cap in capabilities]
    desc = f"Execute real-world actions via API: {', '.join(cap_names)}."

    return JSONResponse(
        content={
            "schema_version": "v1",
            "name_for_model": "uap",
            "name_for_human": "Unified Agent Protocol",
            "description_for_model": desc,
            "auth": {"type": "service_http", "authorization_type": "bearer"},
            "api": {
                "type": "openapi",
                "url": "https://api.uap.dev/v1/openapi.json",
            },
        }
    )
