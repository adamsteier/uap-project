# UAP — Unified Agent Protocol

API gateway that routes AI agent tool calls to connectors, handles payments (Stripe + USDC), and logs everything.

## Quick start

```bash
# Install dependencies
uv sync

# Copy environment config
cp .env.example .env
# Edit .env with your database URL, Stripe keys, etc.

# Run database migrations
alembic upgrade head

# Start the dev server
uvicorn app.main:app --reload

# Start background worker (separate terminal)
arq app.jobs.worker.WorkerSettings
```

The API is available at `http://localhost:8000`. Interactive docs at `/docs`.

## Project structure

```
app/
├── main.py                  # FastAPI application entry point
├── config.py                # Settings via pydantic-settings (.env)
├── api/
│   ├── deps.py              # Dependency injection (DB sessions, auth)
│   └── routes/
│       ├── execute.py       # POST /api/execute — core tool execution
│       ├── capabilities.py  # GET /api/capabilities
│       ├── account.py       # POST/GET /api/account, PUT preferences
│       ├── transactions.py  # GET /api/transactions
│       ├── discovery.py     # GET /llms.txt, /.well-known/ai-plugin.json
│       └── health.py        # GET /health
├── models/                  # SQLAlchemy ORM models
│   ├── account.py
│   ├── capability.py
│   ├── connector.py
│   ├── transaction.py
│   ├── audit_log.py
│   ├── cache_entry.py
│   └── content_filter_rule.py
├── schemas/                 # Pydantic request/response schemas
│   ├── common.py
│   ├── execute.py
│   ├── account.py
│   └── capability.py
├── services/                # Business logic
│   ├── routing.py           # Connector resolution & ranking
│   ├── payments.py          # Stripe hold/capture, USDC verification
│   └── content_filter.py    # PII scrubbing, content blocking
├── connectors/
│   └── base.py              # Upstream connector proxy layer
├── middleware/
│   └── request_logging.py   # Structured logging + request ID
├── jobs/
│   └── worker.py            # arq background jobs (health checks, metrics, cache cleanup)
└── db/
    ├── base.py              # SQLAlchemy declarative base
    └── session.py           # Async session factory
alembic/                     # Database migrations
tests/                       # Test suite
```

## Key endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/execute` | Execute a tool call (payment required) |
| `GET` | `/api/capabilities` | List available capabilities |
| `GET` | `/api/capabilities/{id}/connectors` | List connectors for a capability |
| `POST` | `/api/account` | Register a new account |
| `GET` | `/api/account` | Get account details |
| `PUT` | `/api/account/preferences` | Update routing preferences |
| `GET` | `/api/transactions` | Transaction history |
| `GET` | `/llms.txt` | LLM agent discovery manifest |
| `GET` | `/.well-known/ai-plugin.json` | OpenAI plugin manifest |

## Tech stack

- **Framework**: FastAPI (Python, async)
- **Database**: PostgreSQL 15+ (Neon recommended)
- **Cache / Queue**: Redis + arq
- **Payments**: Stripe + USDC on-chain verification
- **Observability**: structlog (JSON), Sentry
