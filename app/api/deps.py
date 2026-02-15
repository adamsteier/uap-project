from collections.abc import AsyncGenerator

from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_api_key_prefix, verify_api_key
from app.db.session import get_db
from app.models.account import Account


async def get_session(db: AsyncSession = Depends(get_db)) -> AsyncGenerator[AsyncSession, None]:
    """Dependency that provides a database session."""
    yield db


async def get_current_account(
    x_api_key: str = Header(..., alias="X-API-Key"),
    db: AsyncSession = Depends(get_db),
) -> Account:
    """Authenticate via X-API-Key header. Returns Account or raises 401."""
    prefix = get_api_key_prefix(x_api_key)
    result = await db.execute(
        select(Account).where(Account.api_key_prefix == prefix)
    )
    account = result.scalar_one_or_none()

    if account is None or not verify_api_key(x_api_key, account.api_key_hash):
        raise HTTPException(status_code=401, detail="Invalid API key")

    return account
