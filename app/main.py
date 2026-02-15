from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

import httpx
import sentry_sdk
import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import (
    account,
    capabilities,
    composition,
    discovery,
    enterprise,
    execute,
    health,
    marketplace,
    partners,
    transactions,
    versions,
)
from app.config import settings
from app.middleware.rate_limit import RateLimitMiddleware
from app.middleware.request_logging import RequestLoggingMiddleware

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.dev.ConsoleRenderer() if settings.debug else structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.make_filtering_bound_logger(0),
    context_class=dict,
    logger_factory=structlog.PrintLoggerFactory(),
    cache_logger_on_first_use=True,
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Startup
    if settings.sentry_dsn:
        sentry_sdk.init(dsn=settings.sentry_dsn, traces_sample_rate=0.1)
    app.state.http_client = httpx.AsyncClient(timeout=httpx.Timeout(30.0))
    yield
    # Shutdown
    await app.state.http_client.aclose()


app = FastAPI(
    title="UAP — Unified Agent Protocol",
    description="API gateway for AI agent tool calls",
    version="0.1.0",
    lifespan=lifespan,
)

# Middleware (order matters — outermost first)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(RequestLoggingMiddleware)

# Routes
app.include_router(health.router, tags=["health"])
app.include_router(execute.router, prefix=settings.api_v1_prefix, tags=["execute"])
app.include_router(capabilities.router, prefix=settings.api_v1_prefix, tags=["capabilities"])
app.include_router(account.router, prefix=settings.api_v1_prefix, tags=["account"])
app.include_router(transactions.router, prefix=settings.api_v1_prefix, tags=["transactions"])
app.include_router(discovery.router, tags=["discovery"])
app.include_router(partners.router, prefix=settings.api_v1_prefix, tags=["partners"])
app.include_router(marketplace.router, prefix=settings.api_v1_prefix, tags=["marketplace"])
app.include_router(versions.router, prefix=settings.api_v1_prefix, tags=["versions"])
app.include_router(enterprise.router, prefix=settings.api_v1_prefix, tags=["enterprise"])
app.include_router(composition.router, prefix=settings.api_v1_prefix, tags=["composition"])
