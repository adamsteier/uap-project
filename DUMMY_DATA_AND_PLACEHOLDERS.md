# DUMMY DATA AND PLACEHOLDERS

Everything in this file must be addressed before production launch.

---

## Critical (Security / Money)

| Item | Location | Current Value | Production Action |
|------|----------|---------------|-------------------|
| API_KEY_SALT | `.env` | `dev-salt-change-in-production` | Generate cryptographically random 64-char salt |
| HMAC_SECRET | `.env` | `dev-hmac-change-in-production` | Generate cryptographically random 64-char secret |
| STRIPE_SECRET_KEY | `.env` | `sk_test_xxx` | Replace with live Stripe secret key (`sk_live_...`) |
| STRIPE_WEBHOOK_SECRET | `.env` | `whsec_xxx` | Replace with live webhook signing secret |
| DATABASE_URL | `.env` | Docker local Postgres | Replace with production Postgres (RDS, Neon, Supabase) |
| CORS origins | `app/main.py` | `allow_origins=["*"]` | Restrict to production domains only |
| Stripe test mode | `app/services/payments.py` | Test mode API calls | Verify live mode behavior, add idempotency keys |
| API key hashing | `app/auth.py` | SHA-256 + salt | Consider Argon2id for enhanced security |
| USDC verification | `app/services/payments.py` | Mock mode (any valid-looking tx hash) | Implement real on-chain verification via RPC |

---

## Connector URLs (Mock → Real)

### Phase 1 Connectors

| Connector ID | Current URL | Production Action |
|--------------|-------------|-------------------|
| `geocoding-basic` | `http://localhost:9100/geocode` | Replace with real geocoding API (Google Maps, Mapbox, etc.) + add API key |
| `geocoding-premium` | `http://localhost:9100/geocode-premium` | Replace with premium geocoding provider + add API key |
| `stock-basic` | `http://localhost:9100/stock` | Replace with real market data API (Alpha Vantage, Polygon, etc.) + add API key |
| `stock-premium` | `http://localhost:9100/stock-premium` | Replace with premium market data provider + add API key |
| `qr-basic` | `http://localhost:9100/qr` | Replace with real QR generation service |
| `qr-premium` | `http://localhost:9100/qr-premium` | Replace with premium QR service |

### Phase 2 Connectors

| Connector ID | Current URL | Production Action |
|--------------|-------------|-------------------|
| `sms-basic` | `http://localhost:9100/sms` | Replace with real SMS API (Twilio, Vonage, Sinch) + add API key |
| `sms-premium` | `http://localhost:9100/sms-premium` | Replace with premium SMS provider + add API key |
| `email-basic` | `http://localhost:9100/email` | Replace with real email API (SendGrid, Postmark, Mailgun) + add API key |
| `email-premium` | `http://localhost:9100/email-premium` | Replace with premium email provider + add API key |
| `image-gen-basic` | `http://localhost:9100/image-gen` | Replace with real image gen API (DALL-E, Stable Diffusion) + add API key |
| `image-gen-premium` | `http://localhost:9100/image-gen-premium` | Replace with premium image gen provider + add API key |
| `proxy-basic` | `http://localhost:9100/proxy` | Replace with real web proxy service (ScrapingBee, Browserless) + add API key |
| `proxy-premium` | `http://localhost:9100/proxy-premium` | Replace with premium proxy service + add API key |
| `tts-basic` | `http://localhost:9100/tts` | Replace with real TTS API (ElevenLabs, Google TTS, Amazon Polly) + add API key |
| `tts-premium` | `http://localhost:9100/tts-premium` | Replace with premium TTS provider + add API key |

Each connector will need:
- Real endpoint URL
- Authentication credentials (API keys, OAuth tokens)
- Updated `input_schema` / `output_schema` to match real API contracts
- Updated `timeout_ms`, `retry_max` based on real provider SLAs

---

## Seed Data

| Item | Location | Current Value | Production Action |
|------|----------|---------------|-------------------|
| Pricing | `scripts/seed.py` | $0.0005–$0.05/call | Set real pricing based on upstream costs + margin |
| Latency metrics | `scripts/seed.py` | Estimated values (40–3500ms) | Replace with real measured latency after integration |
| Reliability scores | `scripts/seed.py` | 98.0–99.9 | Replace with real uptime data |
| Capability descriptions | `scripts/seed.py` | Generic descriptions | Write production copy |
| Connector schemas | `scripts/seed.py` | Simplified schemas | Match exact real API request/response contracts |
| Health check URLs | `scripts/seed.py` | `http://localhost:9100/health` | Set to real provider health endpoints |

---

## Implemented Features (not deferred)

All background jobs are fully implemented:
- `health_check` — connector health pinging
- `metrics_rollup` — latency/error/uptime computation from transactions
- `cache_cleanup` — expired cache removal
- `daily_spend_reset` — daily spend counter reset
- `stale_payment_cleanup` — stale Stripe payment cancellation
- `settlement_calculation` — weekly partner payout calculation
- `sla_monitor` — SLA compliance checking with badge upgrades
- `canary_monitor` — auto-rollback of bad canary deployments

Other implemented features:
- Response caching (in-memory with TTL and cache discount)
- Rate limiting middleware (in-memory sliding window)
- USDC payments (mock verification mode for dev)
- Content filtering (SSN + credit card patterns)

---

## Remaining Deferred Items

| Feature | Current State | Files | Notes |
|---------|--------------|-------|-------|
| Real USDC verification | Mock mode (accepts valid-looking hashes) | `app/services/payments.py` | Need on-chain RPC verification |
| Advanced content filter | SSN + CC patterns only | `app/services/content_filter.py` | Add email, phone, DB-driven rules |
| Stripe webhooks | Not implemented | — | Webhook endpoint for async payment events |
| Redis-backed caching | In-memory only | `app/services/cache.py` | Move to Redis for multi-instance deployment |
| Redis-backed rate limiting | In-memory only | `app/middleware/rate_limit.py` | Move to Redis for multi-instance deployment |
| IP allowlist enforcement | Model only | `app/models/enterprise_account.py` | Add middleware to check IP against allowlist |
| Multi-region routing | Model only | `app/models/connector_region.py` | Add region-aware routing logic |

---

## Infrastructure

| Item | Current State | Production Action |
|------|--------------|-------------------|
| Docker Compose | Development only | Deploy with Kubernetes, ECS, or similar |
| Postgres | Docker container | Managed Postgres (RDS, Cloud SQL, Neon) |
| Redis | Docker container | Managed Redis (ElastiCache, Upstash) |
| SSL/TLS | None (HTTP) | Terminate TLS at load balancer or reverse proxy |
| Domain | `localhost:8000` | Configure `api.uap.dev` with DNS + certificates |
| SENTRY_DSN | Empty | Set real Sentry project DSN |
| Log aggregation | Console/stdout | Ship to Datadog, CloudWatch, or similar |
| Secrets management | `.env` file | Use Vault, AWS Secrets Manager, or similar |
| CI/CD | None | Set up GitHub Actions / GitLab CI pipeline |
| Backups | None | Configure Postgres automated backups |

---

## Discovery Docs

| Item | Location | Current Value | Production Action |
|------|----------|---------------|-------------------|
| Base URL | `app/api/routes/discovery.py` | `https://api.uap.dev/v1` | Confirm production domain |
| OpenAPI URL | `app/api/routes/discovery.py` | `https://api.uap.dev/v1/openapi.json` | Confirm production OpenAPI endpoint |
| Plugin auth | `app/api/routes/discovery.py` | `bearer` type | Configure OAuth flow if needed |

---

## Mock Connector Data

| Item | Location | Notes |
|------|----------|-------|
| Geocoding addresses | `mock_connectors/geocoding.py` | 10 hardcoded cities with deterministic fallback |
| Stock tickers | `mock_connectors/stock.py` | 10 hardcoded tickers with random jitter |
| QR image URLs | `mock_connectors/qr_code.py` | Deterministic MD5-based mock URLs |
| SMS responses | `mock_connectors/sms.py` | UUID-based message IDs, mock segment counting |
| Email responses | `mock_connectors/email_connector.py` | UUID-based message IDs, mock tracking IDs |
| Image gen URLs | `mock_connectors/image_gen.py` | MD5-based deterministic mock image URLs |
| Web proxy content | `mock_connectors/web_proxy.py` | 2 hardcoded pages, generic fallback |
| TTS audio URLs | `mock_connectors/tts.py` | MD5-based deterministic mock audio URLs |
| Simulated latency | All mock endpoints | 50–400ms random delay |
