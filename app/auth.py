"""API key generation, hashing, and verification."""

import hashlib
import hmac
import secrets

from app.config import settings

PREFIX = "uap_"
KEY_LENGTH = 48
PREFIX_DISPLAY_LENGTH = 8  # characters after "uap_" stored for lookup


def generate_api_key() -> str:
    """Generate a new API key: uap_ + 48 random alphanumeric chars."""
    random_part = secrets.token_urlsafe(KEY_LENGTH)[:KEY_LENGTH]
    return f"{PREFIX}{random_part}"


def get_api_key_prefix(api_key: str) -> str:
    """Extract the lookup prefix from an API key (uap_ + first 8 chars)."""
    return api_key[: len(PREFIX) + PREFIX_DISPLAY_LENGTH]


def hash_api_key(api_key: str) -> str:
    """SHA-256 hash of the API key with salt."""
    salted = f"{settings.api_key_salt}:{api_key}"
    return hashlib.sha256(salted.encode()).hexdigest()


def verify_api_key(provided_key: str, stored_hash: str) -> bool:
    """Constant-time comparison of provided key against stored hash."""
    provided_hash = hash_api_key(provided_key)
    return hmac.compare_digest(provided_hash, stored_hash)
