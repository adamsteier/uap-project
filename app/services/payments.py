"""Payment service for Stripe and USDC processing."""

import stripe
import structlog

from app.config import settings
from app.services.exceptions import PaymentCaptureError, PaymentHoldError

stripe.api_key = settings.stripe_secret_key
log = structlog.get_logger()


async def hold_stripe_payment(
    amount_usd: float,
    payment_method_id: str,
    customer_id: str | None = None,
) -> str:
    """Create a Stripe PaymentIntent with capture_method=manual.

    Returns the PaymentIntent ID.
    """
    try:
        intent_params = {
            "amount": int(round(amount_usd * 100)),  # Stripe uses cents
            "currency": "usd",
            "payment_method": payment_method_id,
            "capture_method": "manual",
            "confirm": True,
            "automatic_payment_methods": {"enabled": True, "allow_redirects": "never"},
        }
        if customer_id:
            intent_params["customer"] = customer_id

        intent = stripe.PaymentIntent.create(**intent_params)
        return intent.id
    except stripe.StripeError as e:
        raise PaymentHoldError(f"Stripe hold failed: {e}") from e


async def capture_stripe_payment(payment_intent_id: str) -> None:
    """Capture a previously held Stripe PaymentIntent."""
    try:
        stripe.PaymentIntent.capture(payment_intent_id)
    except stripe.StripeError as e:
        raise PaymentCaptureError(f"Stripe capture failed: {e}") from e


async def cancel_stripe_payment(payment_intent_id: str) -> None:
    """Cancel/refund a held Stripe PaymentIntent."""
    try:
        stripe.PaymentIntent.cancel(payment_intent_id)
    except stripe.StripeError:
        pass  # Best-effort cancel


async def verify_usdc_transaction(tx_hash: str, expected_amount_usd: float) -> bool:
    """Verify an on-chain USDC transaction.

    In production, this queries the blockchain via RPC to confirm:
    - Transaction exists and is finalized
    - Sent to the treasury wallet
    - Amount matches expected (USDC has 6 decimals)

    Currently uses mock verification for development/testing.
    """
    if not tx_hash or len(tx_hash) < 10:
        raise PaymentHoldError("Invalid USDC transaction hash")

    if not settings.usdc_rpc_url or "xxx" in settings.usdc_rpc_url:
        # Mock mode: accept any well-formed tx hash for dev/test
        log.warning("usdc.mock_verification", tx_hash=tx_hash, amount=expected_amount_usd)
        if tx_hash.startswith("0x") and len(tx_hash) >= 66:
            return True
        raise PaymentHoldError(f"Invalid USDC tx hash format: {tx_hash}")

    # Production: verify on-chain via RPC
    # This would use web3.py or httpx to query the blockchain
    raise PaymentHoldError("Production USDC verification requires configured RPC endpoint")
