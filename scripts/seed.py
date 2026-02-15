"""Idempotent seed script for UAP development data.

Inserts 8 capabilities and 16 connectors (2 per capability).
Safe to run multiple times — uses merge (upsert) semantics.
"""

import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import async_session_factory
from app.models.capability import Capability
from app.models.connector import Connector

MOCK_BASE = "http://localhost:9100"

CAPABILITIES = [
    # Phase 1 capabilities
    {
        "id": "geocoding",
        "name": "Geocoding",
        "description": "Convert addresses to coordinates and vice versa. Returns latitude, longitude, and structured address components.",
        "category": "location",
        "required_output": {"latitude": "number", "longitude": "number"},
        "optional_output": {"formatted_address": "string", "country": "string", "city": "string"},
        "min_trust_tier": 0,
    },
    {
        "id": "stock_price",
        "name": "Stock Price",
        "description": "Get real-time and historical stock prices. Returns current price, change, volume, and market cap.",
        "category": "finance",
        "required_output": {"symbol": "string", "price": "number", "currency": "string"},
        "optional_output": {"change_pct": "number", "volume": "number", "market_cap": "number"},
        "min_trust_tier": 0,
    },
    {
        "id": "qr_code",
        "name": "QR Code Generator",
        "description": "Generate QR codes from text, URLs, or structured data. Returns image URL and metadata.",
        "category": "utility",
        "required_output": {"image_url": "string", "format": "string"},
        "optional_output": {"size_px": "number", "error_correction": "string"},
        "min_trust_tier": 0,
    },
    # Phase 2 capabilities
    {
        "id": "sms",
        "name": "SMS Messaging",
        "description": "Send SMS messages to phone numbers worldwide. Returns delivery status and cost.",
        "category": "communication",
        "required_output": {"message_id": "string", "status": "string"},
        "optional_output": {"segments": "number", "cost_usd": "number"},
        "min_trust_tier": 1,
    },
    {
        "id": "email",
        "name": "Email Delivery",
        "description": "Send transactional and marketing emails. Supports HTML, attachments, and tracking.",
        "category": "communication",
        "required_output": {"message_id": "string", "status": "string"},
        "optional_output": {"recipients": "number", "tracking": "object"},
        "min_trust_tier": 0,
    },
    {
        "id": "image_generation",
        "name": "Image Generation",
        "description": "Generate images from text prompts using AI models. Returns image URL and metadata.",
        "category": "ai",
        "required_output": {"image_url": "string", "format": "string"},
        "optional_output": {"size": "string", "generation_time_ms": "number"},
        "min_trust_tier": 0,
    },
    {
        "id": "web_proxy",
        "name": "Web Page Fetch",
        "description": "Fetch and parse web pages. Returns extracted text, title, and metadata.",
        "category": "utility",
        "required_output": {"url": "string", "content": "string", "status_code": "number"},
        "optional_output": {"title": "string", "word_count": "number"},
        "min_trust_tier": 0,
    },
    {
        "id": "tts",
        "name": "Text-to-Speech",
        "description": "Convert text to spoken audio. Returns audio URL and duration.",
        "category": "ai",
        "required_output": {"audio_url": "string", "format": "string", "duration_seconds": "number"},
        "optional_output": {"voice": "string", "sample_rate": "number"},
        "min_trust_tier": 0,
    },
]

CONNECTORS = [
    # --- Phase 1 connectors ---
    # Geocoding
    {
        "id": "geocoding-basic",
        "capability_id": "geocoding",
        "name": "Geocoding Basic",
        "version": "1.0.0",
        "endpoint_url": f"{MOCK_BASE}/geocode",
        "price_per_call": 0.001,
        "latency_class": "fast",
        "avg_latency_ms": 85,
        "p95_latency_ms": 150,
        "reliability_score": 99.5,
        "uptime_30d": 99.9,
        "error_rate_7d": 0.002,
        "health_check_url": f"{MOCK_BASE}/health",
        "health_status": "healthy",
        "input_schema": {
            "type": "object",
            "required": ["address"],
            "properties": {
                "address": {"type": "string", "description": "Street address or place name"},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "latitude": {"type": "number"},
                "longitude": {"type": "number"},
                "formatted_address": {"type": "string"},
            },
        },
        "extra_output_fields": [],
    },
    {
        "id": "geocoding-premium",
        "capability_id": "geocoding",
        "name": "Geocoding Premium",
        "version": "2.0.0",
        "endpoint_url": f"{MOCK_BASE}/geocode-premium",
        "price_per_call": 0.005,
        "latency_class": "fast",
        "avg_latency_ms": 120,
        "p95_latency_ms": 200,
        "reliability_score": 99.8,
        "uptime_30d": 99.95,
        "error_rate_7d": 0.001,
        "health_check_url": f"{MOCK_BASE}/health",
        "health_status": "healthy",
        "input_schema": {
            "type": "object",
            "required": ["address"],
            "properties": {
                "address": {"type": "string", "description": "Street address or place name"},
                "include_timezone": {"type": "boolean", "default": False},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "latitude": {"type": "number"},
                "longitude": {"type": "number"},
                "formatted_address": {"type": "string"},
                "country": {"type": "string"},
                "city": {"type": "string"},
                "timezone": {"type": "string"},
                "postal_code": {"type": "string"},
            },
        },
        "extra_output_fields": ["country", "city", "timezone", "postal_code"],
    },
    # Stock price
    {
        "id": "stock-basic",
        "capability_id": "stock_price",
        "name": "Stock Price Basic",
        "version": "1.0.0",
        "endpoint_url": f"{MOCK_BASE}/stock",
        "price_per_call": 0.002,
        "latency_class": "fast",
        "avg_latency_ms": 60,
        "p95_latency_ms": 120,
        "reliability_score": 99.2,
        "uptime_30d": 99.8,
        "error_rate_7d": 0.005,
        "health_check_url": f"{MOCK_BASE}/health",
        "health_status": "healthy",
        "input_schema": {
            "type": "object",
            "required": ["symbol"],
            "properties": {
                "symbol": {"type": "string", "description": "Stock ticker symbol (e.g., AAPL)"},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string"},
                "price": {"type": "number"},
                "currency": {"type": "string"},
            },
        },
        "extra_output_fields": [],
    },
    {
        "id": "stock-premium",
        "capability_id": "stock_price",
        "name": "Stock Price Premium",
        "version": "2.0.0",
        "endpoint_url": f"{MOCK_BASE}/stock-premium",
        "price_per_call": 0.01,
        "latency_class": "fast",
        "avg_latency_ms": 95,
        "p95_latency_ms": 180,
        "reliability_score": 99.7,
        "uptime_30d": 99.92,
        "error_rate_7d": 0.002,
        "health_check_url": f"{MOCK_BASE}/health",
        "health_status": "healthy",
        "input_schema": {
            "type": "object",
            "required": ["symbol"],
            "properties": {
                "symbol": {"type": "string", "description": "Stock ticker symbol"},
                "include_history": {"type": "boolean", "default": False},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string"},
                "price": {"type": "number"},
                "currency": {"type": "string"},
                "change_pct": {"type": "number"},
                "volume": {"type": "number"},
                "market_cap": {"type": "number"},
                "day_high": {"type": "number"},
                "day_low": {"type": "number"},
            },
        },
        "extra_output_fields": ["change_pct", "volume", "market_cap", "day_high", "day_low"],
    },
    # QR code
    {
        "id": "qr-basic",
        "capability_id": "qr_code",
        "name": "QR Code Basic",
        "version": "1.0.0",
        "endpoint_url": f"{MOCK_BASE}/qr",
        "price_per_call": 0.0005,
        "latency_class": "fast",
        "avg_latency_ms": 40,
        "p95_latency_ms": 80,
        "reliability_score": 99.9,
        "uptime_30d": 99.99,
        "error_rate_7d": 0.0005,
        "health_check_url": f"{MOCK_BASE}/health",
        "health_status": "healthy",
        "input_schema": {
            "type": "object",
            "required": ["data"],
            "properties": {
                "data": {"type": "string", "description": "Text or URL to encode"},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "image_url": {"type": "string"},
                "format": {"type": "string"},
            },
        },
        "extra_output_fields": [],
    },
    {
        "id": "qr-premium",
        "capability_id": "qr_code",
        "name": "QR Code Premium",
        "version": "2.0.0",
        "endpoint_url": f"{MOCK_BASE}/qr-premium",
        "price_per_call": 0.003,
        "latency_class": "fast",
        "avg_latency_ms": 75,
        "p95_latency_ms": 140,
        "reliability_score": 99.85,
        "uptime_30d": 99.95,
        "error_rate_7d": 0.001,
        "health_check_url": f"{MOCK_BASE}/health",
        "health_status": "healthy",
        "input_schema": {
            "type": "object",
            "required": ["data"],
            "properties": {
                "data": {"type": "string", "description": "Text or URL to encode"},
                "size": {"type": "integer", "default": 256, "description": "Image size in pixels"},
                "color": {"type": "string", "default": "#000000", "description": "QR code color"},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "image_url": {"type": "string"},
                "format": {"type": "string"},
                "size_px": {"type": "integer"},
                "error_correction": {"type": "string"},
            },
        },
        "extra_output_fields": ["size_px", "error_correction"],
    },
    # --- Phase 2 connectors ---
    # SMS
    {
        "id": "sms-basic",
        "capability_id": "sms",
        "name": "SMS Basic",
        "version": "1.0.0",
        "endpoint_url": f"{MOCK_BASE}/sms",
        "price_per_call": 0.0075,
        "latency_class": "fast",
        "avg_latency_ms": 100,
        "p95_latency_ms": 200,
        "reliability_score": 98.5,
        "uptime_30d": 99.7,
        "error_rate_7d": 0.01,
        "trust_tier_required": 1,
        "health_check_url": f"{MOCK_BASE}/health",
        "health_status": "healthy",
        "input_schema": {
            "type": "object",
            "required": ["to", "message"],
            "properties": {
                "to": {"type": "string", "description": "Phone number with country code"},
                "message": {"type": "string", "description": "SMS message text"},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "message_id": {"type": "string"},
                "status": {"type": "string"},
                "segments": {"type": "integer"},
            },
        },
        "extra_output_fields": [],
    },
    {
        "id": "sms-premium",
        "capability_id": "sms",
        "name": "SMS Premium",
        "version": "2.0.0",
        "endpoint_url": f"{MOCK_BASE}/sms-premium",
        "price_per_call": 0.005,
        "latency_class": "fast",
        "avg_latency_ms": 80,
        "p95_latency_ms": 150,
        "reliability_score": 99.5,
        "uptime_30d": 99.9,
        "error_rate_7d": 0.003,
        "trust_tier_required": 1,
        "health_check_url": f"{MOCK_BASE}/health",
        "health_status": "healthy",
        "input_schema": {
            "type": "object",
            "required": ["to", "message"],
            "properties": {
                "to": {"type": "string"},
                "message": {"type": "string"},
                "priority": {"type": "string", "enum": ["normal", "high"]},
                "schedule_at": {"type": "string", "format": "date-time"},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "message_id": {"type": "string"},
                "status": {"type": "string"},
                "segments": {"type": "integer"},
                "priority": {"type": "string"},
                "delivery_estimate_ms": {"type": "number"},
            },
        },
        "extra_output_fields": ["priority", "delivery_estimate_ms", "scheduled_at"],
    },
    # Email
    {
        "id": "email-basic",
        "capability_id": "email",
        "name": "Email Basic",
        "version": "1.0.0",
        "endpoint_url": f"{MOCK_BASE}/email",
        "price_per_call": 0.001,
        "latency_class": "fast",
        "avg_latency_ms": 130,
        "p95_latency_ms": 250,
        "reliability_score": 99.0,
        "uptime_30d": 99.8,
        "error_rate_7d": 0.005,
        "health_check_url": f"{MOCK_BASE}/health",
        "health_status": "healthy",
        "input_schema": {
            "type": "object",
            "required": ["to", "subject", "body"],
            "properties": {
                "to": {"type": "string", "description": "Recipient email"},
                "subject": {"type": "string"},
                "body": {"type": "string"},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "message_id": {"type": "string"},
                "status": {"type": "string"},
            },
        },
        "extra_output_fields": [],
    },
    {
        "id": "email-premium",
        "capability_id": "email",
        "name": "Email Premium",
        "version": "2.0.0",
        "endpoint_url": f"{MOCK_BASE}/email-premium",
        "price_per_call": 0.003,
        "latency_class": "fast",
        "avg_latency_ms": 100,
        "p95_latency_ms": 180,
        "reliability_score": 99.6,
        "uptime_30d": 99.9,
        "error_rate_7d": 0.002,
        "health_check_url": f"{MOCK_BASE}/health",
        "health_status": "healthy",
        "input_schema": {
            "type": "object",
            "required": ["to", "subject", "body"],
            "properties": {
                "to": {"type": "string"},
                "subject": {"type": "string"},
                "body": {"type": "string"},
                "html_body": {"type": "string"},
                "cc": {"type": "array", "items": {"type": "string"}},
                "track_opens": {"type": "boolean", "default": True},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "message_id": {"type": "string"},
                "status": {"type": "string"},
                "recipients": {"type": "integer"},
                "tracking": {"type": "object"},
            },
        },
        "extra_output_fields": ["recipients", "tracking", "has_html"],
    },
    # Image generation
    {
        "id": "image-gen-basic",
        "capability_id": "image_generation",
        "name": "Image Gen Basic",
        "version": "1.0.0",
        "endpoint_url": f"{MOCK_BASE}/image-gen",
        "price_per_call": 0.02,
        "latency_class": "slow",
        "avg_latency_ms": 2000,
        "p95_latency_ms": 4000,
        "reliability_score": 98.0,
        "uptime_30d": 99.5,
        "error_rate_7d": 0.015,
        "health_check_url": f"{MOCK_BASE}/health",
        "health_status": "healthy",
        "input_schema": {
            "type": "object",
            "required": ["prompt"],
            "properties": {
                "prompt": {"type": "string", "description": "Text description of desired image"},
                "size": {"type": "string", "default": "512x512"},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "image_url": {"type": "string"},
                "format": {"type": "string"},
                "size": {"type": "string"},
            },
        },
        "extra_output_fields": [],
    },
    {
        "id": "image-gen-premium",
        "capability_id": "image_generation",
        "name": "Image Gen Premium",
        "version": "2.0.0",
        "endpoint_url": f"{MOCK_BASE}/image-gen-premium",
        "price_per_call": 0.05,
        "latency_class": "slow",
        "avg_latency_ms": 3500,
        "p95_latency_ms": 6000,
        "reliability_score": 99.0,
        "uptime_30d": 99.7,
        "error_rate_7d": 0.008,
        "health_check_url": f"{MOCK_BASE}/health",
        "health_status": "healthy",
        "input_schema": {
            "type": "object",
            "required": ["prompt"],
            "properties": {
                "prompt": {"type": "string"},
                "size": {"type": "string", "default": "1024x1024"},
                "style": {"type": "string", "enum": ["realistic", "artistic", "cartoon", "abstract"]},
                "negative_prompt": {"type": "string"},
                "seed": {"type": "integer"},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "image_url": {"type": "string"},
                "format": {"type": "string"},
                "size": {"type": "string"},
                "style": {"type": "string"},
                "seed": {"type": "integer"},
                "model": {"type": "string"},
            },
        },
        "extra_output_fields": ["style", "seed", "model", "nsfw_detected"],
    },
    # Web proxy
    {
        "id": "proxy-basic",
        "capability_id": "web_proxy",
        "name": "Web Proxy Basic",
        "version": "1.0.0",
        "endpoint_url": f"{MOCK_BASE}/proxy",
        "price_per_call": 0.002,
        "latency_class": "medium",
        "avg_latency_ms": 500,
        "p95_latency_ms": 1500,
        "reliability_score": 98.5,
        "uptime_30d": 99.6,
        "error_rate_7d": 0.01,
        "health_check_url": f"{MOCK_BASE}/health",
        "health_status": "healthy",
        "input_schema": {
            "type": "object",
            "required": ["url"],
            "properties": {
                "url": {"type": "string", "description": "URL to fetch"},
                "format": {"type": "string", "default": "text"},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string"},
                "content": {"type": "string"},
                "status_code": {"type": "integer"},
            },
        },
        "extra_output_fields": [],
    },
    {
        "id": "proxy-premium",
        "capability_id": "web_proxy",
        "name": "Web Proxy Premium",
        "version": "2.0.0",
        "endpoint_url": f"{MOCK_BASE}/proxy-premium",
        "price_per_call": 0.008,
        "latency_class": "medium",
        "avg_latency_ms": 800,
        "p95_latency_ms": 2500,
        "reliability_score": 99.2,
        "uptime_30d": 99.8,
        "error_rate_7d": 0.005,
        "health_check_url": f"{MOCK_BASE}/health",
        "health_status": "healthy",
        "input_schema": {
            "type": "object",
            "required": ["url"],
            "properties": {
                "url": {"type": "string"},
                "format": {"type": "string", "default": "text"},
                "javascript": {"type": "boolean", "default": False},
                "selector": {"type": "string"},
                "screenshot": {"type": "boolean", "default": False},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string"},
                "content": {"type": "string"},
                "status_code": {"type": "integer"},
                "javascript_rendered": {"type": "boolean"},
                "load_time_ms": {"type": "integer"},
            },
        },
        "extra_output_fields": ["javascript_rendered", "load_time_ms", "screenshot_url"],
    },
    # Text-to-speech
    {
        "id": "tts-basic",
        "capability_id": "tts",
        "name": "TTS Basic",
        "version": "1.0.0",
        "endpoint_url": f"{MOCK_BASE}/tts",
        "price_per_call": 0.004,
        "latency_class": "medium",
        "avg_latency_ms": 300,
        "p95_latency_ms": 600,
        "reliability_score": 99.0,
        "uptime_30d": 99.8,
        "error_rate_7d": 0.005,
        "health_check_url": f"{MOCK_BASE}/health",
        "health_status": "healthy",
        "input_schema": {
            "type": "object",
            "required": ["text"],
            "properties": {
                "text": {"type": "string", "description": "Text to convert to speech"},
                "language": {"type": "string", "default": "en"},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "audio_url": {"type": "string"},
                "format": {"type": "string"},
                "duration_seconds": {"type": "number"},
            },
        },
        "extra_output_fields": [],
    },
    {
        "id": "tts-premium",
        "capability_id": "tts",
        "name": "TTS Premium",
        "version": "2.0.0",
        "endpoint_url": f"{MOCK_BASE}/tts-premium",
        "price_per_call": 0.01,
        "latency_class": "medium",
        "avg_latency_ms": 400,
        "p95_latency_ms": 800,
        "reliability_score": 99.5,
        "uptime_30d": 99.9,
        "error_rate_7d": 0.002,
        "health_check_url": f"{MOCK_BASE}/health",
        "health_status": "healthy",
        "input_schema": {
            "type": "object",
            "required": ["text"],
            "properties": {
                "text": {"type": "string"},
                "language": {"type": "string", "default": "en"},
                "voice": {"type": "string", "enum": ["default", "male", "female", "child"]},
                "speed": {"type": "number", "default": 1.0},
                "format": {"type": "string", "default": "mp3"},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {
                "audio_url": {"type": "string"},
                "format": {"type": "string"},
                "duration_seconds": {"type": "number"},
                "voice": {"type": "string"},
                "sample_rate": {"type": "integer"},
            },
        },
        "extra_output_fields": ["voice", "speed", "sample_rate", "bitrate_kbps"],
    },
]


async def seed() -> None:
    async with async_session_factory() as session:
        # Upsert capabilities
        for cap_data in CAPABILITIES:
            existing = await session.get(Capability, cap_data["id"])
            if existing:
                for key, value in cap_data.items():
                    setattr(existing, key, value)
                print(f"  Updated capability: {cap_data['id']}")
            else:
                session.add(Capability(**cap_data))
                print(f"  Created capability: {cap_data['id']}")

        await session.flush()

        # Upsert connectors
        for conn_data in CONNECTORS:
            existing = await session.get(Connector, conn_data["id"])
            if existing:
                for key, value in conn_data.items():
                    setattr(existing, key, value)
                print(f"  Updated connector: {conn_data['id']}")
            else:
                session.add(Connector(**conn_data))
                print(f"  Created connector: {conn_data['id']}")

        await session.commit()
        print(f"\nSeed complete! {len(CAPABILITIES)} capabilities, {len(CONNECTORS)} connectors.")


if __name__ == "__main__":
    print("Seeding UAP database...")
    asyncio.run(seed())
