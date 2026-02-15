from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_account
from app.auth import generate_api_key, get_api_key_prefix, hash_api_key
from app.db.session import get_db
from app.models.account import Account
from app.models.audit_log import AuditLog
from app.models.transaction import Transaction
from app.schemas.account import (
    AccountCreateRequest,
    AccountCreateResponse,
    AccountDetailResponse,
    AccountPreferencesRequest,
    PaymentMethodInfo,
)

router = APIRouter()

VALID_STRATEGIES = {"auto", "cheapest", "fastest"}


@router.post("/account", response_model=AccountCreateResponse)
async def create_account(
    request: AccountCreateRequest,
    db: AsyncSession = Depends(get_db),
) -> AccountCreateResponse:
    """Register a new account. Returns account ID and API key (shown once)."""
    api_key = generate_api_key()

    account = Account(
        email=request.email,
        display_name=request.display_name,
        wallet_address=request.wallet_address,
        api_key_hash=hash_api_key(api_key),
        api_key_prefix=get_api_key_prefix(api_key),
    )
    db.add(account)

    audit = AuditLog(
        event_type="account.created",
        actor_type="system",
        actor_id=str(account.id),
        resource_type="account",
        resource_id=str(account.id),
        details={"email": request.email},
    )
    db.add(audit)

    await db.commit()
    await db.refresh(account)

    return AccountCreateResponse(
        account_id=str(account.id),
        api_key=api_key,
        trust_tier=account.trust_tier,
        created_at=account.created_at,
    )


@router.get("/account", response_model=AccountDetailResponse)
async def get_account(
    account: Account = Depends(get_current_account),
    db: AsyncSession = Depends(get_db),
) -> AccountDetailResponse:
    """Get current account details. Requires authentication."""
    # Aggregate transaction stats
    stats = await db.execute(
        select(
            func.count(Transaction.id).label("count"),
            func.coalesce(func.sum(Transaction.amount_usd), 0).label("total"),
        ).where(Transaction.account_id == account.id)
    )
    row = stats.one()

    payment_methods = []
    if account.wallet_address:
        payment_methods.append(PaymentMethodInfo(type="usdc", wallet=account.wallet_address))
    if account.stripe_customer_id:
        payment_methods.append(PaymentMethodInfo(type="stripe", last4="****"))

    return AccountDetailResponse(
        account_id=str(account.id),
        trust_tier=account.trust_tier,
        routing_strategy=account.routing_strategy,
        preferred_connectors=account.preferred_connectors or {},
        daily_spend_limit=float(account.daily_spend_limit) if account.daily_spend_limit else None,
        daily_spend_used=float(account.daily_spend_used),
        daily_spend_resets_at=account.daily_spend_reset_at,
        total_transactions=row.count,
        total_spend_usd=float(row.total),
        payment_methods=payment_methods,
    )


@router.put("/account/preferences")
async def update_preferences(
    request: AccountPreferencesRequest,
    account: Account = Depends(get_current_account),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Update routing preferences and spend controls. Requires authentication."""
    if request.routing_strategy is not None:
        if request.routing_strategy not in VALID_STRATEGIES:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid routing_strategy. Must be one of: {', '.join(VALID_STRATEGIES)}",
            )
        account.routing_strategy = request.routing_strategy

    if request.preferred_connectors is not None:
        account.preferred_connectors = request.preferred_connectors

    if request.max_price_per_call is not None:
        if request.max_price_per_call < 0:
            raise HTTPException(status_code=422, detail="max_price_per_call must be >= 0")
        account.max_price_per_call = request.max_price_per_call

    if request.daily_spend_limit is not None:
        if request.daily_spend_limit < 0:
            raise HTTPException(status_code=422, detail="daily_spend_limit must be >= 0")
        account.daily_spend_limit = request.daily_spend_limit

    await db.commit()

    return {"status": "updated"}
