"""Background job definitions (arq worker).

Run with: arq app.jobs.worker.WorkerSettings
"""

from datetime import datetime, timedelta, timezone

import httpx
import structlog
from arq import cron
from sqlalchemy import func, select, update

from app.db.session import async_session_factory
from app.models.account import Account
from app.models.connector import Connector
from app.models.connector_sla import ConnectorSLA
from app.models.connector_version import ConnectorVersion
from app.models.partner import Partner
from app.models.settlement import Settlement
from app.models.transaction import Transaction

log = structlog.get_logger()


async def health_check(ctx: dict) -> None:
    """Ping all active connector health_check_urls.

    Update health_status and consecutive_failures.
    """
    async with async_session_factory() as db:
        result = await db.execute(
            select(Connector).where(
                Connector.is_active == True,
                Connector.health_check_url.isnot(None),
            )
        )
        connectors = result.scalars().all()

        async with httpx.AsyncClient(timeout=httpx.Timeout(5.0)) as client:
            for connector in connectors:
                try:
                    resp = await client.get(connector.health_check_url)
                    if resp.status_code == 200:
                        connector.health_status = "healthy"
                        connector.health_consecutive_failures = 0
                    else:
                        connector.health_consecutive_failures += 1
                except Exception:
                    connector.health_consecutive_failures += 1

                if connector.health_consecutive_failures >= connector.unhealthy_threshold:
                    connector.health_status = "unhealthy"

                connector.health_last_check = datetime.now(timezone.utc)

        await db.commit()
        log.info("health_check.complete", checked=len(connectors))


async def metrics_rollup(ctx: dict) -> None:
    """Compute avg/p95/p99 latency, error rate, uptime from recent transactions."""
    async with async_session_factory() as db:
        result = await db.execute(
            select(Connector).where(Connector.is_active == True)
        )
        connectors = result.scalars().all()

        now = datetime.now(timezone.utc)
        window_7d = now - timedelta(days=7)
        window_30d = now - timedelta(days=30)
        updated = 0

        for connector in connectors:
            # 7-day transaction stats
            stats = await db.execute(
                select(
                    func.count(Transaction.id),
                    func.avg(Transaction.response_latency_ms),
                    func.count(Transaction.id).filter(
                        Transaction.response_status == "error"
                    ),
                ).where(
                    Transaction.connector_id == connector.id,
                    Transaction.created_at >= window_7d,
                )
            )
            row = stats.one()
            total_7d = row[0]
            avg_latency = row[1]
            error_count = row[2]

            if total_7d > 0:
                connector.avg_latency_ms = float(avg_latency) if avg_latency else None
                connector.error_rate_7d = error_count / total_7d

                # Compute percentiles using a simple approximation
                latency_result = await db.execute(
                    select(Transaction.response_latency_ms)
                    .where(
                        Transaction.connector_id == connector.id,
                        Transaction.created_at >= window_7d,
                        Transaction.response_latency_ms.isnot(None),
                    )
                    .order_by(Transaction.response_latency_ms.asc())
                )
                latencies = [r[0] for r in latency_result.all()]
                if latencies:
                    p95_idx = int(len(latencies) * 0.95)
                    p99_idx = int(len(latencies) * 0.99)
                    connector.p95_latency_ms = latencies[min(p95_idx, len(latencies) - 1)]
                    connector.p99_latency_ms = latencies[min(p99_idx, len(latencies) - 1)]

                updated += 1

            # 30-day uptime: % of successful calls
            uptime_stats = await db.execute(
                select(
                    func.count(Transaction.id),
                    func.count(Transaction.id).filter(
                        Transaction.response_status == "success"
                    ),
                ).where(
                    Transaction.connector_id == connector.id,
                    Transaction.created_at >= window_30d,
                )
            )
            uptime_row = uptime_stats.one()
            total_30d = uptime_row[0]
            success_30d = uptime_row[1]
            if total_30d > 0:
                connector.uptime_30d = (success_30d / total_30d) * 100
                # Reliability score: weighted combo
                uptime = float(connector.uptime_30d or 99)
                error_rate = float(connector.error_rate_7d or 0)
                connector.reliability_score = round(
                    uptime * 0.6 + (1 - error_rate) * 100 * 0.4, 2
                )

        await db.commit()
        log.info("metrics_rollup.complete", updated=updated)


async def cache_cleanup(ctx: dict) -> None:
    """Clean expired entries from the in-memory cache."""
    from app.services.cache import cache_cleanup as do_cleanup
    removed = await do_cleanup()
    log.info("cache_cleanup.complete", removed=removed)


async def daily_spend_reset(ctx: dict) -> None:
    """Reset daily_spend_used to 0 for all accounts."""
    async with async_session_factory() as db:
        await db.execute(
            update(Account).values(daily_spend_used=0)
        )
        await db.commit()
        log.info("daily_spend_reset.complete")


async def stale_payment_cleanup(ctx: dict) -> None:
    """Cancel Stripe payment intents held > 30 min without completion."""
    async with async_session_factory() as db:
        cutoff = datetime.now(timezone.utc) - timedelta(minutes=30)
        result = await db.execute(
            select(Transaction).where(
                Transaction.payment_status == "held",
                Transaction.created_at < cutoff,
                Transaction.stripe_payment_intent_id.isnot(None),
            )
        )
        stale = result.scalars().all()

        cancelled = 0
        for tx in stale:
            try:
                from app.services.payments import cancel_stripe_payment
                await cancel_stripe_payment(tx.stripe_payment_intent_id)
                tx.payment_status = "cancelled"
                cancelled += 1
            except Exception as e:
                log.warning("stale_payment.cancel_failed", tx_id=str(tx.id), error=str(e))

        await db.commit()
        log.info("stale_payment_cleanup.complete", cancelled=cancelled, total_stale=len(stale))


async def settlement_calculation(ctx: dict) -> None:
    """Calculate and create settlements for partners with unsettled transactions."""
    async with async_session_factory() as db:
        # Get all active partners
        result = await db.execute(
            select(Partner).where(Partner.status == "active")
        )
        partners = result.scalars().all()

        now = datetime.now(timezone.utc)
        period_end = now
        period_start = now - timedelta(days=7)  # Weekly settlements

        created = 0
        for partner in partners:
            # Get partner's connector IDs
            conn_result = await db.execute(
                select(Connector.id).where(Connector.partner_id == str(partner.id))
            )
            connector_ids = [r[0] for r in conn_result.all()]
            if not connector_ids:
                continue

            # Sum successful transactions not yet settled
            tx_stats = await db.execute(
                select(
                    func.count(Transaction.id),
                    func.coalesce(func.sum(Transaction.amount_usd), 0),
                ).where(
                    Transaction.connector_id.in_(connector_ids),
                    Transaction.response_status == "success",
                    Transaction.payment_status == "captured",
                    Transaction.created_at >= period_start,
                    Transaction.created_at < period_end,
                )
            )
            row = tx_stats.one()
            tx_count = row[0]
            gross_revenue = float(row[1])

            if tx_count == 0:
                continue

            # Calculate fees: revenue_share_pct is stored as decimal (0.20 = 20%)
            revenue_share = float(partner.revenue_share_pct)
            platform_fee = gross_revenue * (1 - revenue_share)
            partner_payout = gross_revenue * revenue_share

            settlement = Settlement(
                partner_id=partner.id,
                period_start=period_start,
                period_end=period_end,
                gross_revenue=gross_revenue,
                platform_fee=platform_fee,
                partner_payout=partner_payout,
                transaction_count=tx_count,
                payout_method="stripe" if partner.wallet_address is None else "usdc",
                payout_status="pending",
                details={
                    "connector_ids": connector_ids,
                    "revenue_share_pct": float(partner.revenue_share_pct),
                },
            )
            db.add(settlement)
            created += 1

        await db.commit()
        log.info("settlement_calculation.complete", created=created)


async def sla_monitor(ctx: dict) -> None:
    """Check SLA compliance for all connectors with declared SLAs."""
    async with async_session_factory() as db:
        result = await db.execute(select(ConnectorSLA))
        slas = result.scalars().all()

        now = datetime.now(timezone.utc)
        updated = 0

        for sla in slas:
            # Get the connector's current metrics
            connector = await db.get(Connector, sla.connector_id)
            if not connector:
                continue

            # Update current performance metrics from connector
            sla.current_uptime_pct = connector.uptime_30d
            sla.current_avg_latency_ms = connector.avg_latency_ms
            sla.current_error_rate = connector.error_rate_7d

            # Check compliance
            was_compliant = sla.is_compliant
            violations = []

            if sla.current_uptime_pct and float(sla.current_uptime_pct) < float(sla.uptime_pct):
                violations.append("uptime")
            if sla.current_avg_latency_ms and float(sla.current_avg_latency_ms) > sla.max_latency_ms:
                violations.append("latency")
            if sla.current_error_rate and float(sla.current_error_rate) > float(sla.max_error_rate):
                violations.append("error_rate")

            if violations:
                sla.is_compliant = False
                sla.last_violation_at = now
                sla.violation_count += 1
                sla.compliant_since = None
                sla.badge_level = "bronze"
            else:
                sla.is_compliant = True
                if not was_compliant:
                    sla.compliant_since = now

                # Upgrade badge based on compliance duration
                if sla.compliant_since:
                    days_compliant = (now - sla.compliant_since).days
                    if days_compliant >= 30:
                        sla.badge_level = "gold"
                    elif days_compliant >= 7:
                        sla.badge_level = "silver"
                    else:
                        sla.badge_level = "bronze"

            sla.last_checked_at = now
            updated += 1

        await db.commit()
        log.info("sla_monitor.complete", updated=updated)


async def canary_monitor(ctx: dict) -> None:
    """Check canary deployments and auto-rollback if error rate exceeds threshold."""
    async with async_session_factory() as db:
        result = await db.execute(
            select(ConnectorVersion).where(
                ConnectorVersion.is_canary == True,
                ConnectorVersion.is_active == True,
            )
        )
        canaries = result.scalars().all()

        for canary in canaries:
            if canary.request_count < 10:
                continue  # Not enough data to evaluate

            if canary.error_rate and float(canary.error_rate) > float(canary.error_rate_threshold):
                # Auto-rollback
                canary.is_canary = False
                canary.is_active = False
                canary.rolled_back_at = datetime.now(timezone.utc)
                log.warning(
                    "canary.auto_rollback",
                    connector_id=canary.connector_id,
                    version=canary.version,
                    error_rate=float(canary.error_rate),
                    threshold=float(canary.error_rate_threshold),
                )

        await db.commit()
        log.info("canary_monitor.complete", checked=len(canaries))


class WorkerSettings:
    functions = [
        health_check,
        metrics_rollup,
        cache_cleanup,
        daily_spend_reset,
        stale_payment_cleanup,
        settlement_calculation,
        sla_monitor,
        canary_monitor,
    ]
    cron_jobs = [
        cron(health_check, second=0),                          # every minute
        cron(metrics_rollup, minute={0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55}),
        cron(cache_cleanup, minute={0, 10, 20, 30, 40, 50}),  # every 10 min
        cron(daily_spend_reset, hour=0, minute=0),             # midnight UTC
        cron(stale_payment_cleanup, minute={0, 15, 30, 45}),   # every 15 min
        cron(settlement_calculation, weekday=0, hour=2, minute=0),  # Monday 2am UTC
        cron(sla_monitor, minute={0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55}),
        cron(canary_monitor, minute={0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55}),
    ]
