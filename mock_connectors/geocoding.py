"""Mock geocoding connector endpoints."""

import asyncio
import random

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()

GEOCODE_DB = {
    "new york": {
        "latitude": 40.7128,
        "longitude": -74.0060,
        "formatted_address": "New York, NY, USA",
        "country": "US",
        "city": "New York",
        "timezone": "America/New_York",
        "postal_code": "10001",
    },
    "london": {
        "latitude": 51.5074,
        "longitude": -0.1278,
        "formatted_address": "London, UK",
        "country": "GB",
        "city": "London",
        "timezone": "Europe/London",
        "postal_code": "EC1A 1BB",
    },
    "tokyo": {
        "latitude": 35.6762,
        "longitude": 139.6503,
        "formatted_address": "Tokyo, Japan",
        "country": "JP",
        "city": "Tokyo",
        "timezone": "Asia/Tokyo",
        "postal_code": "100-0001",
    },
    "paris": {
        "latitude": 48.8566,
        "longitude": 2.3522,
        "formatted_address": "Paris, France",
        "country": "FR",
        "city": "Paris",
        "timezone": "Europe/Paris",
        "postal_code": "75001",
    },
    "sydney": {
        "latitude": -33.8688,
        "longitude": 151.2093,
        "formatted_address": "Sydney, NSW, Australia",
        "country": "AU",
        "city": "Sydney",
        "timezone": "Australia/Sydney",
        "postal_code": "2000",
    },
    "san francisco": {
        "latitude": 37.7749,
        "longitude": -122.4194,
        "formatted_address": "San Francisco, CA, USA",
        "country": "US",
        "city": "San Francisco",
        "timezone": "America/Los_Angeles",
        "postal_code": "94102",
    },
    "berlin": {
        "latitude": 52.5200,
        "longitude": 13.4050,
        "formatted_address": "Berlin, Germany",
        "country": "DE",
        "city": "Berlin",
        "timezone": "Europe/Berlin",
        "postal_code": "10115",
    },
    "singapore": {
        "latitude": 1.3521,
        "longitude": 103.8198,
        "formatted_address": "Singapore",
        "country": "SG",
        "city": "Singapore",
        "timezone": "Asia/Singapore",
        "postal_code": "018956",
    },
    "mumbai": {
        "latitude": 19.0760,
        "longitude": 72.8777,
        "formatted_address": "Mumbai, Maharashtra, India",
        "country": "IN",
        "city": "Mumbai",
        "timezone": "Asia/Kolkata",
        "postal_code": "400001",
    },
    "sao paulo": {
        "latitude": -23.5505,
        "longitude": -46.6333,
        "formatted_address": "Sao Paulo, Brazil",
        "country": "BR",
        "city": "Sao Paulo",
        "timezone": "America/Sao_Paulo",
        "postal_code": "01000-000",
    },
}


class GeocodeRequest(BaseModel):
    address: str


class GeocodePremiumRequest(BaseModel):
    address: str
    include_timezone: bool = False


def _lookup(address: str) -> dict:
    key = address.lower().strip()
    for db_key, data in GEOCODE_DB.items():
        if db_key in key:
            return data
    # Deterministic fallback for unknown addresses
    hash_val = sum(ord(c) for c in key)
    return {
        "latitude": (hash_val % 18000 - 9000) / 100.0,
        "longitude": (hash_val % 36000 - 18000) / 100.0,
        "formatted_address": address,
        "country": "XX",
        "city": "Unknown",
        "timezone": "UTC",
        "postal_code": "00000",
    }


@router.post("/geocode")
async def geocode(req: GeocodeRequest) -> dict:
    await asyncio.sleep(random.uniform(0.05, 0.12))
    data = _lookup(req.address)
    return {
        "latitude": data["latitude"],
        "longitude": data["longitude"],
        "formatted_address": data["formatted_address"],
    }


@router.post("/geocode-premium")
async def geocode_premium(req: GeocodePremiumRequest) -> dict:
    await asyncio.sleep(random.uniform(0.08, 0.18))
    data = _lookup(req.address)
    result = {
        "latitude": data["latitude"],
        "longitude": data["longitude"],
        "formatted_address": data["formatted_address"],
        "country": data["country"],
        "city": data["city"],
        "postal_code": data["postal_code"],
    }
    if req.include_timezone:
        result["timezone"] = data["timezone"]
    return result
