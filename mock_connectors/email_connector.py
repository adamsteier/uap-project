"""Mock email connector — simulates sending emails."""

import asyncio
import random
import uuid

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()


class EmailRequest(BaseModel):
    to: str
    subject: str
    body: str
    from_name: str | None = None


class EmailPremiumRequest(EmailRequest):
    html_body: str | None = None
    cc: list[str] | None = None
    bcc: list[str] | None = None
    attachments: list[str] | None = None
    track_opens: bool = True
    track_clicks: bool = True


@router.post("/email")
async def send_email(request: EmailRequest):
    await asyncio.sleep(random.uniform(0.08, 0.2))

    if "@" not in request.to:
        raise HTTPException(status_code=400, detail="Invalid email address")

    return {
        "message_id": str(uuid.uuid4()),
        "to": request.to,
        "subject": request.subject,
        "status": "queued",
        "estimated_delivery_seconds": random.randint(2, 10),
    }


@router.post("/email-premium")
async def send_email_premium(request: EmailPremiumRequest):
    await asyncio.sleep(random.uniform(0.06, 0.15))

    if "@" not in request.to:
        raise HTTPException(status_code=400, detail="Invalid email address")

    recipients = 1 + len(request.cc or []) + len(request.bcc or [])

    return {
        "message_id": str(uuid.uuid4()),
        "to": request.to,
        "subject": request.subject,
        "status": "queued",
        "recipients": recipients,
        "has_html": request.html_body is not None,
        "attachment_count": len(request.attachments or []),
        "tracking": {
            "opens": request.track_opens,
            "clicks": request.track_clicks,
            "tracking_id": str(uuid.uuid4())[:8],
        },
        "estimated_delivery_seconds": random.randint(1, 5),
    }
