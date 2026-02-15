from datetime import datetime
from typing import Any

from pydantic import BaseModel


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: dict[str, Any] | None = None


class Meta(BaseModel):
    request_id: str
    timestamp: datetime


class ErrorResponse(BaseModel):
    status: str = "error"
    error: ErrorDetail
    meta: Meta


class PaginationInfo(BaseModel):
    page: int
    per_page: int
    total: int
