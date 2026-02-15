from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_account
from app.db.session import get_db
from app.models.account import Account
from app.models.transaction import Transaction

router = APIRouter()


@router.get("/transactions")
async def list_transactions(
    connector_id: str | None = None,
    capability_id: str | None = None,
    status: str | None = None,
    from_: str | None = Query(default=None, alias="from"),
    to: str | None = None,
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
    account: Account = Depends(get_current_account),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Paginated transaction history for the authenticated account."""
    query = select(Transaction).where(Transaction.account_id == account.id)

    if connector_id:
        query = query.where(Transaction.connector_id == connector_id)
    if capability_id:
        query = query.where(Transaction.capability_id == capability_id)
    if status:
        query = query.where(Transaction.response_status == status)
    if from_:
        query = query.where(Transaction.created_at >= datetime.fromisoformat(from_))
    if to:
        query = query.where(Transaction.created_at <= datetime.fromisoformat(to))

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    # Paginate, ordered by created_at DESC
    query = query.order_by(Transaction.created_at.desc())
    query = query.offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(query)
    transactions = result.scalars().all()

    items = [
        {
            "id": str(tx.id),
            "connector_id": tx.connector_id,
            "capability_id": tx.capability_id,
            "status": tx.response_status,
            "latency_ms": tx.response_latency_ms,
            "cost_usd": float(tx.amount_usd),
            "payment_method": tx.payment_method,
            "payment_status": tx.payment_status,
            "cache_hit": tx.cache_hit,
            "created_at": tx.created_at.isoformat(),
        }
        for tx in transactions
    ]

    return {
        "transactions": items,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
        },
    }
