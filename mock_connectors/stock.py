"""Mock stock price connector endpoints."""

import asyncio
import random

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()

STOCK_DB = {
    "AAPL": {"price": 178.50, "currency": "USD", "change_pct": 1.2, "volume": 52_000_000, "market_cap": 2_800_000_000_000, "day_high": 180.10, "day_low": 177.20},
    "GOOGL": {"price": 141.80, "currency": "USD", "change_pct": -0.5, "volume": 25_000_000, "market_cap": 1_780_000_000_000, "day_high": 143.00, "day_low": 140.50},
    "MSFT": {"price": 378.90, "currency": "USD", "change_pct": 0.8, "volume": 22_000_000, "market_cap": 2_810_000_000_000, "day_high": 381.00, "day_low": 376.50},
    "AMZN": {"price": 185.60, "currency": "USD", "change_pct": 2.1, "volume": 48_000_000, "market_cap": 1_930_000_000_000, "day_high": 187.00, "day_low": 183.40},
    "TSLA": {"price": 245.30, "currency": "USD", "change_pct": -1.8, "volume": 95_000_000, "market_cap": 780_000_000_000, "day_high": 250.00, "day_low": 243.10},
    "META": {"price": 505.20, "currency": "USD", "change_pct": 0.3, "volume": 18_000_000, "market_cap": 1_290_000_000_000, "day_high": 508.00, "day_low": 502.50},
    "NVDA": {"price": 875.40, "currency": "USD", "change_pct": 3.5, "volume": 42_000_000, "market_cap": 2_160_000_000_000, "day_high": 880.00, "day_low": 860.20},
    "JPM": {"price": 198.70, "currency": "USD", "change_pct": -0.2, "volume": 9_000_000, "market_cap": 573_000_000_000, "day_high": 200.00, "day_low": 197.30},
    "V": {"price": 280.50, "currency": "USD", "change_pct": 0.6, "volume": 7_500_000, "market_cap": 575_000_000_000, "day_high": 282.00, "day_low": 279.10},
    "WMT": {"price": 165.80, "currency": "USD", "change_pct": -0.4, "volume": 8_200_000, "market_cap": 445_000_000_000, "day_high": 167.00, "day_low": 164.90},
}


class StockRequest(BaseModel):
    symbol: str


class StockPremiumRequest(BaseModel):
    symbol: str
    include_history: bool = False


def _get_stock(symbol: str) -> dict:
    data = STOCK_DB.get(symbol.upper())
    if data is None:
        return None
    # Add small random jitter to price
    jitter = random.uniform(-0.5, 0.5)
    result = dict(data)
    result["price"] = round(result["price"] + jitter, 2)
    return result


@router.post("/stock")
async def stock_price(req: StockRequest) -> dict:
    await asyncio.sleep(random.uniform(0.03, 0.08))
    data = _get_stock(req.symbol)
    if data is None:
        raise HTTPException(status_code=404, detail=f"Unknown symbol: {req.symbol}")
    return {
        "symbol": req.symbol.upper(),
        "price": data["price"],
        "currency": data["currency"],
    }


@router.post("/stock-premium")
async def stock_price_premium(req: StockPremiumRequest) -> dict:
    await asyncio.sleep(random.uniform(0.06, 0.15))
    data = _get_stock(req.symbol)
    if data is None:
        raise HTTPException(status_code=404, detail=f"Unknown symbol: {req.symbol}")
    return {
        "symbol": req.symbol.upper(),
        "price": data["price"],
        "currency": data["currency"],
        "change_pct": data["change_pct"],
        "volume": data["volume"],
        "market_cap": data["market_cap"],
        "day_high": data["day_high"],
        "day_low": data["day_low"],
    }
