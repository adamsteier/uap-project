"""Composition engine endpoints — Phase 4.

Allows creating and executing chained connector workflows.
"""

import time
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy import select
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
from app.models.composed_connector import ComposedConnector
from app.models.connector import Connector
from app.models.transaction import Transaction
from app.services.exceptions import PaymentError
from app.services.payments import (
    cancel_stripe_payment,
    capture_stripe_payment,
    hold_stripe_payment,
    verify_usdc_transaction,
)

router = APIRouter()


class CompositionStepDef(BaseModel):
    child_connector_id: str
    step_order: int
    is_optional: bool = False
    input_mapping: dict = {}
    output_mapping: dict = {}


class CreateCompositionRequest(BaseModel):
    parent_connector_id: str
    steps: list[CompositionStepDef]
    composition_premium: float = 0.0


class ExecuteCompositionRequest(BaseModel):
    parent_connector_id: str
    params: dict
    payment: dict  # {method, stripe_payment_method_id?, usdc_tx_hash?}


@router.post("/compositions")
async def create_composition(
    request: CreateCompositionRequest,
    account: Account = Depends(get_current_account),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Define a composed connector workflow."""
    parent = await db.get(Connector, request.parent_connector_id)
    if not parent:
        raise HTTPException(status_code=404, detail="Parent connector not found")

    # Validate all child connectors exist
    for step in request.steps:
        child = await db.get(Connector, step.child_connector_id)
        if not child:
            raise HTTPException(
                status_code=404,
                detail=f"Child connector not found: {step.child_connector_id}",
            )

    # Delete existing composition steps for this parent
    existing = await db.execute(
        select(ComposedConnector).where(
            ComposedConnector.parent_connector_id == request.parent_connector_id
        )
    )
    for old in existing.scalars().all():
        await db.delete(old)

    # Create new steps
    created_steps = []
    for step in sorted(request.steps, key=lambda s: s.step_order):
        composed = ComposedConnector(
            parent_connector_id=request.parent_connector_id,
            child_connector_id=step.child_connector_id,
            step_order=step.step_order,
            is_optional=step.is_optional,
            input_mapping=step.input_mapping,
            output_mapping=step.output_mapping,
            composition_premium=request.composition_premium / len(request.steps),
        )
        db.add(composed)
        created_steps.append({
            "step_order": step.step_order,
            "child_connector_id": step.child_connector_id,
            "is_optional": step.is_optional,
        })

    await db.commit()

    return {
        "parent_connector_id": request.parent_connector_id,
        "steps": created_steps,
        "total_steps": len(created_steps),
        "composition_premium": request.composition_premium,
    }


@router.get("/compositions/{connector_id}")
async def get_composition(
    connector_id: str,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """View the composition steps for a connector."""
    connector = await db.get(Connector, connector_id)
    if not connector:
        raise HTTPException(status_code=404, detail="Connector not found")

    result = await db.execute(
        select(ComposedConnector)
        .where(ComposedConnector.parent_connector_id == connector_id)
        .order_by(ComposedConnector.step_order)
    )
    steps = result.scalars().all()

    if not steps:
        return {
            "connector_id": connector_id,
            "is_composed": False,
            "steps": [],
        }

    step_data = []
    total_cost = float(connector.price_per_call)
    for step in steps:
        child = await db.get(Connector, step.child_connector_id)
        step_data.append({
            "step_order": step.step_order,
            "child_connector_id": step.child_connector_id,
            "child_name": child.name if child else "Unknown",
            "child_price": float(child.price_per_call) if child else 0,
            "is_optional": step.is_optional,
            "input_mapping": step.input_mapping,
            "output_mapping": step.output_mapping,
            "composition_premium": float(step.composition_premium),
        })
        if child:
            total_cost += float(child.price_per_call) + float(step.composition_premium)

    return {
        "connector_id": connector_id,
        "is_composed": True,
        "steps": step_data,
        "total_estimated_cost": total_cost,
    }


@router.post("/compositions/execute")
async def execute_composition(
    body: ExecuteCompositionRequest,
    request: Request,
    account: Account = Depends(get_current_account),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Execute a composed connector workflow — runs steps sequentially, piping output to next input."""
    start_time = time.monotonic()
    request_id = getattr(request.state, "request_id", str(uuid.uuid4()))

    parent = await db.get(Connector, body.parent_connector_id)
    if not parent:
        raise HTTPException(status_code=404, detail="Parent connector not found")

    # Get composition steps
    result = await db.execute(
        select(ComposedConnector)
        .where(ComposedConnector.parent_connector_id == body.parent_connector_id)
        .order_by(ComposedConnector.step_order)
    )
    steps = result.scalars().all()
    if not steps:
        raise HTTPException(status_code=400, detail="Connector has no composition steps")

    # Calculate total cost
    total_cost = 0.0
    child_connectors = []
    for step in steps:
        child = await db.get(Connector, step.child_connector_id)
        if not child and not step.is_optional:
            raise HTTPException(
                status_code=502,
                detail=f"Required child connector unavailable: {step.child_connector_id}",
            )
        child_connectors.append((step, child))
        if child:
            total_cost += float(child.price_per_call) + float(step.composition_premium)

    # Check daily spend
    if account.daily_spend_limit is not None:
        remaining = float(account.daily_spend_limit) - float(account.daily_spend_used)
        if total_cost > remaining:
            raise HTTPException(
                status_code=429,
                detail=f"Daily spend limit exceeded. Need ${total_cost:.4f}, remaining: ${remaining:.4f}",
            )

    # Hold payment for total cost
    payment_intent_id = None
    usdc_tx = None
    payment_method = body.payment.get("method", "stripe")

    if payment_method == "usdc":
        try:
            await verify_usdc_transaction(body.payment.get("usdc_tx_hash"), total_cost)
            usdc_tx = body.payment.get("usdc_tx_hash")
        except PaymentError as e:
            raise HTTPException(status_code=402, detail=str(e))
    else:
        try:
            payment_intent_id = await hold_stripe_payment(
                amount_usd=total_cost,
                payment_method_id=body.payment.get("stripe_payment_method_id"),
                customer_id=account.stripe_customer_id,
            )
        except PaymentError as e:
            raise HTTPException(status_code=402, detail=str(e))

    # Execute steps sequentially, piping output
    current_data = body.params
    step_results = []
    failed = False
    http_client = getattr(request.app.state, "http_client", None)

    for step, child in child_connectors:
        if not child:
            step_results.append({
                "step": step.step_order,
                "connector": step.child_connector_id,
                "status": "skipped",
                "reason": "optional, connector unavailable",
            })
            continue

        # Apply input mapping: map previous output fields to this step's input
        step_input = dict(current_data)
        for target_key, source_key in step.input_mapping.items():
            if source_key in current_data:
                step_input[target_key] = current_data[source_key]

        try:
            step_data = await call_connector(
                endpoint_url=child.endpoint_url,
                method=child.endpoint_method,
                params=step_input,
                timeout_ms=child.timeout_ms,
                retry_max=child.retry_max,
                retry_backoff_ms=child.retry_backoff_ms,
                http_client=http_client,
            )
            step_results.append({
                "step": step.step_order,
                "connector": child.id,
                "status": "success",
                "data": step_data,
            })

            # Apply output mapping: rename fields for next step
            mapped_output = {}
            for target_key, source_key in step.output_mapping.items():
                if source_key in step_data:
                    mapped_output[target_key] = step_data[source_key]
            # Merge step output into current data for next step
            current_data = {**current_data, **step_data, **mapped_output}

        except (ConnectorClientError, ConnectorUpstreamError, ConnectorTimeoutError) as e:
            if step.is_optional:
                step_results.append({
                    "step": step.step_order,
                    "connector": child.id,
                    "status": "failed_optional",
                    "error": str(e),
                })
            else:
                step_results.append({
                    "step": step.step_order,
                    "connector": child.id,
                    "status": "failed",
                    "error": str(e),
                })
                failed = True
                break

    latency_ms = int((time.monotonic() - start_time) * 1000)

    if failed:
        if payment_intent_id:
            await cancel_stripe_payment(payment_intent_id)

        tx = Transaction(
            account_id=account.id,
            connector_id=body.parent_connector_id,
            capability_id=parent.capability_id,
            request_params=body.params,
            request_method="POST",
            route_method="composition",
            route_reason=f"Composed: {len(steps)} steps",
            response_status="error",
            response_latency_ms=latency_ms,
            error_code="502",
            error_message="Composition step failed",
            payment_method=payment_method,
            payment_status="cancelled",
            amount_usd=total_cost,
            stripe_payment_intent_id=payment_intent_id,
            usdc_tx_hash=usdc_tx,
            cache_hit=False,
        )
        db.add(tx)
        await db.commit()

        raise HTTPException(status_code=502, detail={
            "error": "Composition failed",
            "steps": step_results,
        })

    # Capture payment
    if payment_intent_id:
        try:
            await capture_stripe_payment(payment_intent_id)
        except PaymentError:
            await cancel_stripe_payment(payment_intent_id)
            raise HTTPException(status_code=502, detail="Payment capture failed")

    # Record transaction
    tx = Transaction(
        account_id=account.id,
        connector_id=body.parent_connector_id,
        capability_id=parent.capability_id,
        request_params=body.params,
        request_method="POST",
        route_method="composition",
        route_reason=f"Composed: {len(steps)} steps",
        response_status="success",
        response_data=current_data,
        response_latency_ms=latency_ms,
        payment_method=payment_method,
        payment_status="captured",
        amount_usd=total_cost,
        stripe_payment_intent_id=payment_intent_id,
        usdc_tx_hash=usdc_tx,
        cache_hit=False,
    )
    db.add(tx)

    audit = AuditLog(
        event_type="composition.executed",
        actor_type="account",
        actor_id=str(account.id),
        resource_type="connector",
        resource_id=body.parent_connector_id,
        details={
            "steps": len(steps),
            "latency_ms": latency_ms,
            "total_cost": total_cost,
        },
    )
    db.add(audit)

    account.daily_spend_used = float(account.daily_spend_used) + total_cost
    await db.commit()
    await db.refresh(tx)

    return {
        "status": "success",
        "request_id": request_id,
        "transaction_id": str(tx.id),
        "data": current_data,
        "steps": step_results,
        "meta": {
            "latency_ms": latency_ms,
            "total_cost": total_cost,
            "step_count": len(steps),
            "payment_status": "captured",
        },
    }
