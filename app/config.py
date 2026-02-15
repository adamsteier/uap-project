from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    # App
    app_name: str = "UAP"
    debug: bool = False
    api_v1_prefix: str = "/api"

    # Database
    database_url: str = "postgresql+asyncpg://localhost/uap"

    # Redis
    redis_url: str = "redis://localhost:6379"

    # Stripe
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""

    # USDC
    usdc_contract_address: str = ""
    usdc_rpc_url: str = ""
    usdc_treasury_wallet: str = ""

    # Security
    api_key_salt: str = "change-me-in-production"
    hmac_secret: str = "change-me-in-production"

    # Monitoring
    sentry_dsn: str = ""

    # Rate limiting
    rate_limit_per_minute: int = 100

    # Cache
    cache_discount_pct: float = 0.50


settings = Settings()
