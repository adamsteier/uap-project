# UAP Launch Roadmap — From Code to Live Platform

Everything needed to take UAP from "builds and passes tests" to "people are paying to route API calls through it" — organized by phase.

---

## Phase 0: Foundation (Week 1)
> Get the backend running in production with real infrastructure.

### 0.1 — Production Database
- [ ] Provision managed PostgreSQL (Neon, Supabase, AWS RDS, or Cloud SQL)
- [ ] Generate initial Alembic migration: `alembic revision --autogenerate -m "initial"`
- [ ] Run migration against production DB: `alembic upgrade head`
- [ ] Update `DATABASE_URL` env var with production connection string
- [ ] Enable connection pooling (PgBouncer or built-in managed pooler)
- [ ] Set up automated daily backups with 30-day retention

### 0.2 — Redis
- [ ] Provision managed Redis (Upstash serverless, AWS ElastiCache, or Railway)
- [ ] Update `REDIS_URL` env var
- [ ] Migrate in-memory cache (`app/services/cache.py`) to Redis
  - Replace `_cache` dict with `redis.get()`/`redis.set()` calls
  - Use Redis TTL instead of manual expiry checking
- [ ] Migrate in-memory rate limiter (`app/middleware/rate_limit.py`) to Redis
  - Use Redis sorted sets with sliding window pattern
  - This enables horizontal scaling (multiple API instances)

### 0.3 — Secrets & Security Hardening
- [ ] Generate production `API_KEY_SALT` (64-char random: `python -c "import secrets; print(secrets.token_urlsafe(48))"`)
- [ ] Generate production `HMAC_SECRET` (same method)
- [ ] Set `DEBUG=false` in production
- [ ] Restrict CORS origins from `["*"]` to your actual frontend domain(s)
- [ ] Consider upgrading API key hashing from SHA-256 to Argon2id (`argon2-cffi` package)
- [ ] Add IP allowlist enforcement middleware for enterprise accounts (model exists, middleware not wired)
- [ ] Review all error responses — ensure no stack traces or internal details leak in production mode

### 0.4 — Backend Deployment
- [ ] Choose hosting: Railway, Render, Fly.io, AWS ECS, or GCP Cloud Run
- [ ] Create production Dockerfile (multi-stage build, no dev deps, no `--reload`):
  ```dockerfile
  FROM python:3.12-slim AS builder
  RUN pip install uv
  COPY pyproject.toml ./
  RUN uv pip install --system .

  FROM python:3.12-slim
  COPY --from=builder /usr/local/lib/python3.12 /usr/local/lib/python3.12
  COPY --from=builder /usr/local/bin /usr/local/bin
  COPY . /app
  WORKDIR /app
  CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
  ```
- [ ] Deploy API behind a custom domain (e.g., `api.uap.dev`)
- [ ] Set up SSL/TLS (automatic with most platforms)
- [ ] Deploy the arq background worker as a **separate process/container**:
  `arq app.jobs.worker.WorkerSettings`
- [ ] Remove `mock_connectors` service from production compose/deployment
- [ ] Verify all 8 background jobs are running (health check, metrics rollup, cache cleanup, daily spend reset, stale payment cleanup, settlement calculation, SLA monitor, canary monitor)

### 0.5 — Frontend Deployment
- [ ] Connect Vercel to GitHub repo (root directory: `web`)
- [ ] Set `NEXT_PUBLIC_API_URL` env var to production API URL
- [ ] Update `web/vercel.json` rewrite destination to production API
- [ ] Verify API proxy works from Vercel → backend
- [ ] Set up custom domain (e.g., `uap.dev` or `app.uap.dev`)

### 0.6 — Monitoring & Observability
- [ ] Create Sentry project, set `SENTRY_DSN` env var
- [ ] Set up uptime monitoring (Better Uptime, UptimeRobot) on `/health` endpoint
- [ ] Set up log aggregation (Datadog, Logtail, or platform-native logs)
- [ ] Add alerting for: API errors > 1%, latency p95 > 2s, background job failures
- [ ] Monitor database connection pool utilization

---

## Phase 1: Payments (Week 2)
> Get money flowing in and out.

### 1.1 — Stripe (Live)
- [ ] Create Stripe production account and complete identity verification
- [ ] Replace `STRIPE_SECRET_KEY` with `sk_live_...`
- [ ] Set up Stripe webhook endpoint:
  - Create `POST /api/webhooks/stripe` route in backend
  - Handle events: `payment_intent.succeeded`, `payment_intent.payment_failed`, `payment_intent.canceled`
  - Verify webhook signatures with `STRIPE_WEBHOOK_SECRET`
- [ ] Register webhook URL in Stripe Dashboard → Developers → Webhooks
- [ ] Test the full payment flow: hold → execute → capture (or cancel on failure)
- [ ] Set up Stripe billing portal for users to manage payment methods
- [ ] Configure Stripe Connect for partner payouts (see Phase 3)

### 1.2 — USDC On-Chain Payments (Optional — defer if not critical for launch)
- [ ] Get Infura or Alchemy API key for Ethereum/Polygon RPC
- [ ] Set `USDC_RPC_URL` to real RPC endpoint
- [ ] Implement real verification in `app/services/payments.py`:
  - Query RPC for transaction receipt
  - Verify: correct recipient address, correct token contract (USDC), sufficient amount, enough confirmations
- [ ] Set up a dedicated wallet address for receiving USDC payments
- [ ] Implement withdrawal/treasury management process
- [ ] **Alternative:** Skip USDC for launch, offer Stripe-only, add crypto later

### 1.3 — Pricing & Billing Design
- [ ] Define your platform fee structure (markup on connector cost, or flat %)
- [ ] Implement platform fee calculation in the execute pipeline
- [ ] Create a billing/invoice system (or integrate Stripe Billing)
- [ ] Set up Stripe customer creation on account signup
- [ ] Add payment method management (add card, set default) to dashboard
- [ ] Implement prepaid credit/balance system (optional, simpler than per-call auth)

---

## Phase 2: Real Connectors (Weeks 2–4)
> Replace mock endpoints with actual AI services.

### 2.1 — First-Party Connectors (You operate these)
- [ ] Choose 3-5 high-value capabilities to launch with (e.g., text-generation, web-search, image-generation)
- [ ] For each capability, integrate 2-3 real upstream APIs:

  **Text Generation:**
  - [ ] OpenAI (GPT-4o) — get API key, implement adapter
  - [ ] Anthropic (Claude) — get API key, implement adapter
  - [ ] Google (Gemini) — get API key, implement adapter

  **Image Generation:**
  - [ ] OpenAI (DALL-E 3)
  - [ ] Stability AI (Stable Diffusion)
  - [ ] Replicate

  **Web Search:**
  - [ ] Tavily
  - [ ] Serper
  - [ ] Brave Search API

  **Code Completion:**
  - [ ] OpenAI
  - [ ] Anthropic

- [ ] For each connector:
  - [ ] Sign up for upstream API and get production credentials
  - [ ] Define input/output schema mapping in seed script
  - [ ] Set production `endpoint_url` and `health_check_url`
  - [ ] Set accurate `cost_per_call` (your cost + margin)
  - [ ] Deploy and verify through the execute pipeline
  - [ ] Let metrics rollup job calibrate latency/reliability scores
- [ ] Update `scripts/seed.py` to seed production connectors instead of mock URLs
- [ ] Run seed script against production DB

### 2.2 — Connector Adapter Pattern
- [ ] Create a standardized adapter interface for normalizing upstream responses:
  - Each upstream API has different request/response formats
  - Adapter maps UAP's generic `{ tool, params }` → upstream-specific format
  - Adapter maps upstream response → UAP's standardized response
- [ ] Store adapter logic per connector (could be config-driven or code per provider)
- [ ] Handle upstream API errors gracefully (map to UAP error codes)
- [ ] Implement upstream API key management (secure storage, rotation)

### 2.3 — Health Monitoring
- [ ] Verify `health_check` background job is correctly pinging real connector endpoints
- [ ] Set `health_check_url` for every production connector
- [ ] Configure alerting when connectors go unhealthy
- [ ] Implement automatic traffic shifting away from unhealthy connectors (routing engine already does this via `health_status` filter)

---

## Phase 3: Partner Program — BYOC (Weeks 4–6)
> Let third parties publish their own connectors (like RapidAPI's model).

### 3.1 — Partner Onboarding Flow
- [ ] Build partner application review process:
  - Manual review queue (admin dashboard or internal tool)
  - Verify partner identity, domain ownership
  - Approve/reject partners
- [ ] Send welcome email with partner credentials and docs
- [ ] Create partner-specific API documentation (how to build a connector)

### 3.2 — Connector Submission & Review
- [ ] Define connector submission requirements:
  - Valid endpoint URL (must be HTTPS in production)
  - Health check endpoint
  - Input/output schema (JSON Schema)
  - Pricing declaration
  - Description and category
- [ ] Build connector testing pipeline:
  - Automated smoke test: hit endpoint with sample request, verify response shape
  - Latency measurement during review
  - Schema validation
- [ ] Implement review status workflow: submitted → in_review → approved/rejected
- [ ] Add admin endpoints or internal tool for reviewing submissions
- [ ] Auto-run health checks on newly approved connectors

### 3.3 — Partner Payouts
- [ ] Set up Stripe Connect:
  - Partners create Connected Accounts
  - UAP acts as the platform
  - Enable automatic payouts or manual transfers
- [ ] Configure `revenue_share_pct` per partner (default: 70/30 or 80/20)
- [ ] The `settlement_calculation` job already runs weekly — verify it calculates correctly
- [ ] Implement payout execution:
  - After settlement is calculated, trigger Stripe Transfer to partner's Connected Account
  - Update settlement `status` from "pending" to "paid"
- [ ] Build partner payout reporting (settlement history is already in the API)
- [ ] Handle partner tax requirements (1099 for US, W-8BEN for international)

### 3.4 — Partner Dashboard Enhancements
- [ ] Add real-time analytics: calls/day, revenue/day charts
- [ ] Add connector-level metrics detail view
- [ ] Show SLA compliance status
- [ ] Add connector version management UI (canary deployments already supported in backend)

---

## Phase 4: Trust & Safety (Weeks 3–5)
> Protect the platform from abuse.

### 4.1 — Content Filtering Expansion
- [ ] Add email pattern detection to content filter
- [ ] Add phone number pattern detection
- [ ] Implement configurable filter rules from `content_filter_rules` DB table (model exists)
- [ ] Add admin UI or API for managing filter rules
- [ ] Consider adding response filtering (scan connector responses for PII leakage)
- [ ] Add opt-in/opt-out per account (some enterprise users may handle their own PII)

### 4.2 — Abuse Prevention
- [ ] Implement tiered rate limiting:
  - Free tier: 10 req/min
  - Paid tier: 100 req/min
  - Enterprise: custom (already in EnterpriseAccount model)
- [ ] Add request size limits
- [ ] Implement spend velocity checks (flag accounts spending abnormally fast)
- [ ] Block accounts with failed payment methods
- [ ] Add account suspension/ban capability
- [ ] Implement CAPTCHA or email verification on account creation (prevent bot signups)

### 4.3 — Trust Tier System
- [ ] Define tier progression rules:
  - Tier 1: New account (limited capabilities, lower spend limit)
  - Tier 2: Verified email + first successful payment
  - Tier 3: 30+ days, 100+ successful transactions
  - Tier 4: Enterprise (manual approval)
- [ ] Implement automatic tier upgrades based on account history
- [ ] Gate expensive/sensitive capabilities behind higher tiers

---

## Phase 5: Legal & Compliance (Weeks 2–4, parallel)
> The paperwork that makes money flow legally.

### 5.1 — Business Entity
- [ ] Incorporate (LLC or C-Corp depending on VC plans)
- [ ] Get EIN from IRS
- [ ] Open business bank account
- [ ] Register for state sales tax if applicable

### 5.2 — Terms & Policies
- [ ] Draft Terms of Service (cover: API usage, payment terms, liability limits, acceptable use)
- [ ] Draft Privacy Policy (data collected, how it's used, GDPR/CCPA compliance)
- [ ] Draft Acceptable Use Policy (prohibited content, abuse policy)
- [ ] Draft Partner Agreement (revenue share, SLA obligations, termination)
- [ ] Draft Data Processing Agreement (DPA) for enterprise customers
- [ ] Add these pages to the frontend (`/terms`, `/privacy`, `/acceptable-use`)
- [ ] Add consent checkbox on account creation

### 5.3 — Compliance
- [ ] GDPR: Implement data export and deletion endpoints for user accounts
- [ ] CCPA: Same as above for California users
- [ ] SOC 2 Type 1 readiness assessment (if targeting enterprise)
- [ ] PCI compliance: Stripe handles card data, but review that no card numbers touch your servers
- [ ] Implement audit logging for all sensitive operations (the `audit_logs` table exists, verify it's being populated)

---

## Phase 6: Growth & Operations (Weeks 6–8)
> Get users and keep them.

### 6.1 — Developer Experience
- [ ] Publish an official Python SDK: `pip install uap-client`
  - Typed methods for all endpoints
  - Auto-retry, error handling
  - API key management
- [ ] Publish an official TypeScript/JavaScript SDK: `npm install @uap/client`
- [ ] Create interactive API playground (Swagger UI is already at `/docs` from FastAPI)
- [ ] Write integration tutorials:
  - "Add AI search to your app in 5 minutes"
  - "Build an AI agent with UAP routing"
  - "Compare AI providers automatically"
- [ ] Set up a developer Discord or community forum

### 6.2 — Landing Page & Marketing
- [ ] Add real metrics to landing page (replace hardcoded demo data):
  - Actual connector count from `/api/capabilities`
  - Real uptime percentage
  - Real average latency
- [ ] Add customer logos / testimonials (once you have them)
- [ ] Write launch blog post explaining the value prop
- [ ] Submit to Product Hunt, Hacker News, AI directories
- [ ] Set up analytics (Plausible, PostHog, or Vercel Analytics)

### 6.3 — Operational Processes
- [ ] Set up on-call rotation for production incidents
- [ ] Create runbook for common issues:
  - Connector goes unhealthy
  - Payment failures spike
  - Database connection exhaustion
  - Rate limit tuning
- [ ] Define SLA for your own platform uptime (separate from connector SLAs)
- [ ] Implement status page (Instatus, Statuspage, or Openstatus)
- [ ] Set up automated database migrations on deploy

---

## Phase 7: Scale & Optimize (Weeks 8+)
> Performance, multi-region, advanced features.

### 7.1 — Performance
- [ ] Add database indexes for common query patterns:
  - Transactions by account_id + created_at
  - Connectors by capability_id + health_status
  - Marketplace by category + reliability_score
- [ ] Implement connection pooling tuning (pool_size, max_overflow)
- [ ] Add response caching headers for marketplace/capabilities (CDN-friendly)
- [ ] Profile slow endpoints and optimize N+1 queries
- [ ] Load test with realistic traffic patterns

### 7.2 — Multi-Region (Deferred)
- [ ] `ConnectorRegion` model already exists — wire it into routing
- [ ] Deploy API to multiple regions (Fly.io regions, Cloudflare Workers, etc.)
- [ ] Route to nearest connector by region
- [ ] Implement global Redis (Upstash Global) for shared state

### 7.3 — Advanced Features
- [ ] Streaming support for text-generation connectors (SSE or WebSocket)
- [ ] Batch execution endpoint (submit N calls, get results async)
- [ ] Usage-based alerting (notify users approaching spend limits)
- [ ] Webhook notifications for async operations
- [ ] API versioning strategy (v1, v2)
- [ ] Connector response caching with smart invalidation

---

## Environment Variables Checklist (Production)

| Variable | Dev Value | Production Action |
|----------|-----------|-------------------|
| `DEBUG` | `true` | Set to `false` |
| `DATABASE_URL` | Local Docker | Managed PostgreSQL URL |
| `REDIS_URL` | `localhost:6379` | Managed Redis URL |
| `STRIPE_SECRET_KEY` | `sk_test_xxx` | `sk_live_...` from Stripe Dashboard |
| `STRIPE_WEBHOOK_SECRET` | `whsec_xxx` | From Stripe webhook config |
| `API_KEY_SALT` | `dev-salt-change-in-production` | `python -c "import secrets; print(secrets.token_urlsafe(48))"` |
| `HMAC_SECRET` | `dev-hmac-change-in-production` | Same generation method |
| `USDC_RPC_URL` | `xxx` | Infura/Alchemy endpoint (or remove USDC support) |
| `SENTRY_DSN` | empty | From Sentry project settings |
| `RATE_LIMIT_PER_MINUTE` | `100` | Adjust per tier |
| `CACHE_DISCOUNT_PCT` | `0.50` | Business decision |
| `CORS_ORIGINS` | `["*"]` | `["https://uap.dev", "https://app.uap.dev"]` |

---

## Cost Estimates (Monthly, at Launch Scale)

| Service | Provider | Estimated Cost |
|---------|----------|---------------|
| PostgreSQL | Neon (Pro) or Supabase | $25–50/mo |
| Redis | Upstash (Pay-as-you-go) | $10–30/mo |
| API Hosting | Railway or Render | $20–50/mo |
| Frontend | Vercel (Pro) | $20/mo |
| Monitoring | Sentry (Team) | $26/mo |
| Domain + SSL | Cloudflare | $10–15/yr |
| Stripe | 2.9% + 30¢ per transaction | Variable |
| Upstream APIs | OpenAI, etc. | Variable (pass-through + margin) |
| **Total fixed** | | **~$110–175/mo** |

---

## Launch Readiness Checklist

Before announcing publicly:

- [ ] Production DB running with migrations applied
- [ ] Redis running (cache + rate limit)
- [ ] API deployed with production secrets
- [ ] Background worker running all 8 jobs
- [ ] Stripe live keys configured with webhook
- [ ] At least 3 capabilities with 2+ real connectors each
- [ ] Frontend deployed on Vercel with working API proxy
- [ ] Custom domain with SSL
- [ ] Sentry error tracking active
- [ ] Uptime monitoring active
- [ ] Terms of Service and Privacy Policy published
- [ ] Account creation → execute → view transaction flow tested end-to-end
- [ ] Partner registration → submit connector → approval flow tested
- [ ] Rate limiting tested under load
- [ ] No secrets or debug info in API responses
- [ ] Backups configured and tested
