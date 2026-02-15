"""Mock SMS connector — simulates sending SMS messages."""

import asyncio
import random
import uuid

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()


class SMSRequest(BaseModel):
    to: str
    message: str
    sender_id: str | None = None


class SMSPremiumRequest(SMSRequest):
    priority: str = "normal"  # normal, high
    schedule_at: str | None = None


@router.post("/sms")
async def send_sms(request: SMSRequest):
    await asyncio.sleep(random.uniform(0.05, 0.15))

    if not request.to or not request.to.startswith("+"):
        raise HTTPException(status_code=400, detail="Phone number must start with +")
    if len(request.message) > 160:
        segments = (len(request.message) + 159) // 160
    else:
        segments = 1

    return {
        "message_id": str(uuid.uuid4()),
        "to": request.to,
        "status": "sent",
        "segments": segments,
        "cost_usd": 0.0075 * segments,
    }


@router.post("/sms-premium")
async def send_sms_premium(request: SMSPremiumRequest):
    await asyncio.sleep(random.uniform(0.05, 0.12))

    if not request.to or not request.to.startswith("+"):
        raise HTTPException(status_code=400, detail="Phone number must start with +")

    segments = max(1, (len(request.message) + 159) // 160)

    return {
        "message_id": str(uuid.uuid4()),
        "to": request.to,
        "status": "sent" if not request.schedule_at else "scheduled",
        "segments": segments,
        "cost_usd": 0.005 * segments,
        "priority": request.priority,
        "delivery_estimate_ms": 800 if request.priority == "high" else 3000,
        "scheduled_at": request.schedule_at,
    }
