import time
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_account
from app.connectors.base import call_connector
from app.connectors.exceptions import (
    ConnectorClientError,
    ConnectorTimeoutError,
    ConnectorUpstreamError,
)
from app.db.session import get_db
from app.models.account import Account
from app.models.audit_log import AuditLog
from app.models.transaction import Transaction
from app.schemas.execute import (
    AlternativeConnector,
    ExecuteMeta,
    ExecuteRequest,
    ExecuteResponse,
    RoutingMetadata,
)
from app.services.cache import cache_get, cache_set, get_cache_discount
from app.services.content_filter import ContentBlockedError, filter_request_params
from app.services.exceptions import PaymentError
from app.services.payments import (
    cancel_stripe_payment,
    capture_stripe_payment,
    hold_stripe_payment,
    verify_usdc_transaction,
)
from app.services.routing import resolve_connector

router = APIRouter()


@router.post("/execute", response_model=ExecuteResponse)
async def execute_tool(
    body: ExecuteRequest,
    request: Request,
    account: Account = Depends(get_current_account),
    db: AsyncSession = Depends(get_db),
) -> ExecuteResponse:
    """Execute a tool call. Handles payment, routing, and connector proxying."""
    start_time = time.monotonic()
    request_id = getattr(request.state, "request_id", str(uuid.uuid4()))

    # 2. Resolve tool -> connector
    route = await resolve_connector(
        tool=body.tool,
        account_routing_strategy=account.routing_strategy,
        preferred_connectors=account.preferred_connectors or {},
        latency_preference=body.options.latency_preference if body.options else None,
        max_price=body.options.max_price if body.options else None,
        pinned_connector_id=body.options.connector_id if body.options else None,
        db=db,
    )

    if route is None:
        raise HTTPException(status_code=404, detail=f"No connector found for tool: {body.tool}")

    connector = route["connector"]
    capability_id = route["capability_id"]

    # 3. Check trust tier
    if account.trust_tier < connector.trust_tier_required:
        raise HTTPException(
            status_code=403,
            detail=f"Trust tier {connector.trust_tier_required} required, you have {account.trust_tier}",
        )

    # 4. Check daily spend limit
    price = float(connector.price_per_call)
    if account.daily_spend_limit is not None:
        remaining = float(account.daily_spend_limit) - float(account.daily_spend_used)
        if price > remaining:
            raise HTTPException(
                status_code=429,
                detail=f"Daily spend limit exceeded. Remaining: ${remaining:.4f}, cost: ${price:.4f}",
            )

    # 5. Validate input -- basic required-key check
    schema = connector.input_schema or {}
    required_keys = schema.get("required", [])
    missing = [k for k in required_keys if k not in body.params]
    if missing:
        raise HTTPException(
            status_code=422,
            detail=f"Missing required parameters: {', '.join(missing)}",
        )

    # 6. Content filter
    try:
        await filter_request_params(body.params, capability_id)
    except ContentBlockedError as e:
        raise HTTPException(status_code=422, detail=f"Content blocked: {e.reason}")

    # 7. Cache check
    cache_hit = False
    cache_age_seconds = None
    cached = await cache_get(connector.id, body.params)
    if cached is not None:
        cache_hit = True
        cache_age_seconds = cached["age_seconds"]
        response_data = cached["data"]
        # Cached responses are cheaper
        cache_discount = get_cache_discount()
        actual_price = price * (1.0 - cache_discount)

        # Still need to charge for cached response
        payment_intent_id = None
        usdc_tx = None
        if body.payment.method == "usdc":
            try:
                await verify_usdc_transaction(body.payment.usdc_tx_hash, actual_price)
                usdc_tx = body.payment.usdc_tx_hash
            except PaymentError as e:
                raise HTTPException(status_code=402, detail=str(e))
        else:
            try:
                payment_intent_id = await hold_stripe_payment(
                    amount_usd=actual_price,
                    payment_method_id=body.payment.stripe_payment_method_id,
                    customer_id=account.stripe_customer_id,
                )
                await capture_stripe_payment(payment_intent_id)
            except PaymentError as e:
                raise HTTPException(status_code=402, detail=str(e))

        latency_ms = int((time.monotonic() - start_time) * 1000)

        tx = Transaction(
            account_id=account.id,
            connector_id=connector.id,
            capability_id=capability_id,
            request_params=body.params,
            request_method=connector.endpoint_method,
            route_method=route["route_method"],
            route_reason=route["route_reason"],
            response_status="success",
            response_data=response_data,
            response_latency_ms=latency_ms,
            payment_method=body.payment.method,
            payment_status="captured",
            amount_usd=actual_price,
            stripe_payment_intent_id=payment_intent_id,
            usdc_tx_hash=usdc_tx,
            cache_hit=True,
            cache_age_seconds=cache_age_seconds,
        )
        db.add(tx)
        account.daily_spend_used = float(account.daily_spend_used) + actual_price
        await db.commit()
        await db.refresh(tx)

        alternatives = [
            AlternativeConnector(
                connector=alt.id,
                cost=float(alt.price_per_call),
                avg_latency_ms=int(alt.avg_latency_ms or 0),
                additional_fields=alt.extra_output_fields or [],
                latency_class=alt.latency_class,
            )
            for alt in route["alternatives"]
        ]

        return ExecuteResponse(
            status="success",
            data=response_data,
            meta=ExecuteMeta(
                request_id=request_id,
                transaction_id=str(tx.id),
                latency_ms=latency_ms,
                cost_usd=actual_price,
                cache_hit=True,
                payment_status="captured",
            ),
            routing_metadata=RoutingMetadata(
                served_by=connector.id,
                capability=capability_id,
                route_reason=route["route_reason"],
                alternatives=alternatives,
                browse_all=f"GET /api/capabilities/{capability_id}/connectors",
            ),
        )

    # 8. Hold payment
    payment_intent_id = None
    usdc_tx = None
    if body.payment.method == "usdc":
        try:
            await verify_usdc_transaction(body.payment.usdc_tx_hash, price)
            usdc_tx = body.payment.usdc_tx_hash
        except PaymentError as e:
            raise HTTPException(status_code=402, detail=str(e))
    else:
        try:
            payment_intent_id = await hold_stripe_payment(
                amount_usd=price,
                payment_method_id=body.payment.stripe_payment_method_id,
                customer_id=account.stripe_customer_id,
            )
        except PaymentError as e:
            raise HTTPException(status_code=402, detail=str(e))

    # 9. Forward to connector
    connector_error = None
    response_data = None
    try:
        http_client = getattr(request.app.state, "http_client", None)
        response_data = await call_connector(
            endpoint_url=connector.endpoint_url,
            method=connector.endpoint_method,
            params=body.params,
            timeout_ms=connector.timeout_ms,
            retry_max=connector.retry_max,
            retry_backoff_ms=connector.retry_backoff_ms,
            http_client=http_client,
        )
    except (ConnectorClientError, ConnectorUpstreamError, ConnectorTimeoutError) as e:
        connector_error = e

    # 10. Validate response -- basic non-empty check
    if connector_error or not response_data:
        if payment_intent_id:
            await cancel_stripe_payment(payment_intent_id)

        error_msg = str(connector_error) if connector_error else "Empty response from connector"
        status_code = 502
        if isinstance(connector_error, ConnectorClientError):
            status_code = connector_error.status_code

        tx = Transaction(
            account_id=account.id,
            connector_id=connector.id,
            capability_id=capability_id,
            request_params=body.params,
            request_method=connector.endpoint_method,
            route_method=route["route_method"],
            route_reason=route["route_reason"],
            response_status="error",
            response_latency_ms=int((time.monotonic() - start_time) * 1000),
            error_code=str(status_code),
            error_message=error_msg,
            payment_method=body.payment.method,
            payment_status="cancelled",
            amount_usd=price,
            stripe_payment_intent_id=payment_intent_id,
            usdc_tx_hash=usdc_tx,
            cache_hit=False,
        )
        db.add(tx)
        await db.commit()

        raise HTTPException(status_code=status_code, detail=error_msg)

    # 11. Capture payment (Stripe only — USDC already verified)
    if payment_intent_id:
        try:
            await capture_stripe_payment(payment_intent_id)
        except PaymentError:
            await cancel_stripe_payment(payment_intent_id)
            raise HTTPException(status_code=502, detail="Payment capture failed")

    latency_ms = int((time.monotonic() - start_time) * 1000)

    # 12. Write records + cache response
    tx = Transaction(
        account_id=account.id,
        connector_id=connector.id,
        capability_id=capability_id,
        request_params=body.params,
        request_method=connector.endpoint_method,
        route_method=route["route_method"],
        route_reason=route["route_reason"],
        response_status="success",
        response_data=response_data,
        response_latency_ms=latency_ms,
        payment_method=body.payment.method,
        payment_status="captured",
        amount_usd=price,
        stripe_payment_intent_id=payment_intent_id,
        usdc_tx_hash=usdc_tx,
        cache_hit=False,
    )
    db.add(tx)

    audit = AuditLog(
        event_type="tool.executed",
        actor_type="account",
        actor_id=str(account.id),
        resource_type="connector",
        resource_id=connector.id,
        details={
            "capability_id": capability_id,
            "latency_ms": latency_ms,
            "amount_usd": price,
        },
    )
    db.add(audit)

    account.daily_spend_used = float(account.daily_spend_used) + price
    await db.commit()
    await db.refresh(tx)

    # Cache the response for future requests
    freshness = connector.freshness_seconds or 3600
    await cache_set(connector.id, body.params, response_data, freshness)

    # 13. Build response
    alternatives = [
        AlternativeConnector(
            connector=alt.id,
            cost=float(alt.price_per_call),
            avg_latency_ms=int(alt.avg_latency_ms or 0),
            additional_fields=alt.extra_output_fields or [],
            latency_class=alt.latency_class,
        )
        for alt in route["alternatives"]
    ]

    return ExecuteResponse(
        status="success",
        data=response_data,
        meta=ExecuteMeta(
            request_id=request_id,
            transaction_id=str(tx.id),
            latency_ms=latency_ms,
            cost_usd=price,
            cache_hit=False,
            payment_status="captured",
        ),
        routing_metadata=RoutingMetadata(
            served_by=connector.id,
            capability=capability_id,
            route_reason=route["route_reason"],
            alternatives=alternatives,
            browse_all=f"GET /api/capabilities/{capability_id}/connectors",
        ),
    )
