"""Mock QR code connector endpoints."""

import asyncio
import hashlib
import random

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class QRRequest(BaseModel):
    data: str


class QRPremiumRequest(BaseModel):
    data: str
    size: int = 256
    color: str = "#000000"


def _deterministic_url(data: str, variant: str = "basic") -> str:
    """Generate a deterministic mock image URL from input data."""
    hash_hex = hashlib.md5(data.encode()).hexdigest()[:12]
    return f"https://mock-qr.uap.dev/{variant}/{hash_hex}.png"


@router.post("/qr")
async def qr_generate(req: QRRequest) -> dict:
    await asyncio.sleep(random.uniform(0.02, 0.06))
    return {
        "image_url": _deterministic_url(req.data, "basic"),
        "format": "png",
    }


@router.post("/qr-premium")
async def qr_generate_premium(req: QRPremiumRequest) -> dict:
    await asyncio.sleep(random.uniform(0.05, 0.12))
    return {
        "image_url": _deterministic_url(req.data, f"premium-{req.size}"),
        "format": "png",
        "size_px": req.size,
        "error_correction": "H",
    }
