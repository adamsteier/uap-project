# UAP — Launch TODO

Everything needed to go from dev to live, in order of priority.

---

## Phase 0: Run It Locally (do this first)

- [ ] `docker compose up -d` — start Postgres, Redis, mock connectors
- [ ] `alembic upgrade head` — create all database tables (17 models)
- [ ] `python scripts/seed.py` — load 8 capabilities + 16 connectors
- [ ] `uvicorn app.main:app --reload` — start on :8000
- [ ] Test: `curl localhost:8000/health` → `{"status": "ok"}`
- [ ] Test: `curl -X POST localhost:8000/api/account -H "Content-Type: application/json" -d '{"email":"you@example.com"}'` → get your API key
- [ ] Test: `curl localhost:8000/api/capabilities` → see 8 capabilities
- [ ] Test: `curl localhost:8000/api/marketplace` → browse marketplace
- [ ] Test: `curl localhost:8000/llms.txt` → see dynamic manifest

---

## Phase 1: Security — MUST DO before any real traffic

### Secrets (`.env`)
- [ ] Generate real `API_KEY_SALT` — run: `python -c "import secrets; print(secrets.token_urlsafe(64))"`
- [ ] Generate real `HMAC_SECRET` — run: `python -c "import secrets; print(secrets.token_urlsafe(64))"`
- [ ] Set `DEBUG=false`

### Stripe (`.env`)
- [ ] Create Stripe account and get test keys from https://dashboard.stripe.com/test/apikeys
- [ ] Set `STRIPE_SECRET_KEY=sk_test_...` (your real test key)
- [ ] Set `STRIPE_WEBHOOK_SECRET=whsec_...`
- [ ] When going fully live, swap `sk_test_` → `sk_live_`

### CORS (`app/main.py`)
- [ ] Change `allow_origins=["*"]` to your actual frontend domain(s)

### API key hashing (`app/auth.py`)
- [ ] Consider upgrading from SHA-256 to Argon2id for key storage

---

## Phase 2: Connect Real APIs

Each connector needs a real URL swap in `scripts/seed.py`.

### Phase 1 Connectors (3 capabilities, 6 connectors)
- [ ] Geocoding: Google Maps / Mapbox / Nominatim
- [ ] Stock Prices: Alpha Vantage / Polygon.io / Finnhub
- [ ] QR Codes: QR Server / GoQR.me / self-host

### Phase 2 Connectors (5 capabilities, 10 connectors)
- [ ] SMS: Twilio / Vonage / Sinch
- [ ] Email: SendGrid / Postmark / Mailgun
- [ ] Image Generation: DALL-E / Stable Diffusion / Midjourney API
- [ ] Web Proxy: ScrapingBee / Browserless / Puppeteer service
- [ ] TTS: ElevenLabs / Google TTS / Amazon Polly

### After connecting each provider
- [ ] Run `python scripts/seed.py` to update DB with new URLs/schemas
- [ ] Test each connector manually with `POST /api/execute`
- [ ] Update metrics with measured values

---

## Phase 3: Infrastructure for Production

### Database
- [ ] Set up managed Postgres (Neon, Supabase, RDS, Cloud SQL)
- [ ] Update `DATABASE_URL` in `.env` with production connection string
- [ ] Run `alembic upgrade head` against production DB
- [ ] Set up automated backups

### Redis
- [ ] Set up managed Redis (Upstash, ElastiCache, Redis Cloud)
- [ ] Update `REDIS_URL` in `.env`

### Domain & TLS
- [ ] Register/configure `api.uap.dev` (or your domain)
- [ ] Set up TLS termination (Cloudflare, ALB, nginx, Caddy)
- [ ] Update hardcoded URLs in discovery routes

### Deployment
- [ ] Choose platform: Fly.io, Railway, ECS, Kubernetes, VPS
- [ ] Move secrets from `.env` to secrets manager
- [ ] Set up CI/CD pipeline
  - Run `pytest tests/` on every PR (76 tests)
  - Deploy on merge to main

### Monitoring
- [ ] Create Sentry project, set `SENTRY_DSN`
- [ ] Set up log aggregation
- [ ] Set up uptime monitoring for `/health`

---

## Phase 4: Production Hardening

### Background Jobs
- [ ] Start the arq worker: `arq app.jobs.worker.WorkerSettings`
- [ ] All 8 jobs are implemented and ready:
  - `health_check` — every minute, pings connector health endpoints
  - `metrics_rollup` — every 5 minutes, computes latency/error/uptime stats
  - `cache_cleanup` — every 10 minutes, removes expired cache entries
  - `daily_spend_reset` — midnight UTC, resets daily spend counters
  - `stale_payment_cleanup` — every 15 minutes, cancels stale payment holds
  - `settlement_calculation` — weekly, calculates partner payouts
  - `sla_monitor` — every 5 minutes, checks SLA compliance
  - `canary_monitor` — every 5 minutes, auto-rolls back bad canary deployments

### USDC Payments (production)
- [ ] Set real `USDC_CONTRACT_ADDRESS`, `USDC_RPC_URL`, `USDC_TREASURY_WALLET` in `.env`
- [ ] Implement real on-chain verification in `app/services/payments.py`
  - Current: mock mode that accepts any valid-looking tx hash

### Advanced Content Filtering
- [ ] Add email/phone number pattern detection
- [ ] Load rules from `content_filter_rules` DB table

### Stripe Webhooks
- [ ] Add webhook endpoint for async payment events

---

## Implemented Feature Summary

### Phase 1 — Core Gateway (Complete)
- Account creation with API key auth
- Execute pipeline (13-step flow: auth → route → validate → filter → cache → pay → call → respond)
- Smart routing (cheapest / fastest / auto strategies)
- Capability discovery + connector browsing
- Transaction history with filtering
- Content filtering (SSN, credit card detection)
- Response caching with cache discount
- Rate limiting middleware
- Dynamic `llms.txt` and `ai-plugin.json`
- Health checks

### Phase 2 — BYOC Partners (Complete)
- Partner registration and identity verification flow
- Connector submission with 4-stage review pipeline
- Review status tracking (schema → security → reliability → compliance)
- Partner dashboard with analytics
- Settlement history (paginated)
- 5 new tool categories: SMS, Email, Image Gen, Web Proxy, TTS
- 10 new mock connectors (basic + premium for each)
- Settlement calculation background job

### Phase 3 — Marketplace (Complete)
- Marketplace browsing with search, category filter, sorting (price/latency/rating/reliability)
- Connector rating system (requires 5+ successful transactions)
- Transparent benchmarks (latency, uptime, error rate, SLA badge)
- Connector versioning with canary deployments
- Auto-rollback when canary error rate exceeds threshold
- Canary monitoring background job

### Phase 4 — Enterprise (Complete)
- Composition engine (create, view, execute chained workflows)
- SLA framework with badge levels (bronze → silver → gold)
- SLA monitoring background job with compliance tracking
- Enterprise audit log export with date range and event type filtering
- Enterprise account model (custom rate limits, IP allowlist, contract terms)
- Multi-region connector model (per-region health and latency tracking)

---

## File Quick Reference

| What | Where |
|------|-------|
| All env vars / secrets | `.env` |
| Seed data (connectors, pricing, URLs) | `scripts/seed.py` |
| CORS config | `app/main.py` |
| Auth / API key hashing | `app/auth.py` |
| Execute pipeline (13 steps) | `app/api/routes/execute.py` |
| Composition engine | `app/api/routes/composition.py` |
| Partner BYOC endpoints | `app/api/routes/partners.py` |
| Marketplace endpoints | `app/api/routes/marketplace.py` |
| Versioning / canary | `app/api/routes/versions.py` |
| Enterprise / SLA / audit | `app/api/routes/enterprise.py` |
| Stripe payments | `app/services/payments.py` |
| Content filter patterns | `app/services/content_filter.py` |
| Routing logic | `app/services/routing.py` |
| Response cache | `app/services/cache.py` |
| Background jobs (8 jobs) | `app/jobs/worker.py` |
| Discovery endpoints | `app/api/routes/discovery.py` |
| Connector proxy + retries | `app/connectors/base.py` |
| Rate limiting middleware | `app/middleware/rate_limit.py` |
| DB models (17 models) | `app/models/` |
| Full dummy data reference | `DUMMY_DATA_AND_PLACEHOLDERS.md` |
| Docker setup | `docker-compose.yml`, `Dockerfile` |
| Mock connectors (remove for prod) | `mock_connectors/` |
| DB migrations | `alembic/` |
| Tests (76 passing) | `tests/` |
