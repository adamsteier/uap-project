"""Tests for content filter service."""

import pytest

from app.services.content_filter import ContentBlockedError, filter_request_params


@pytest.mark.asyncio
async def test_clean_params():
    result = await filter_request_params(
        {"address": "123 Main St, New York, NY 10001"}, "geocoding"
    )
    assert result["address"] == "123 Main St, New York, NY 10001"


@pytest.mark.asyncio
async def test_ssn_blocked():
    with pytest.raises(ContentBlockedError, match="SSN"):
        await filter_request_params(
            {"address": "My SSN is 123-45-6789"}, "geocoding"
        )


@pytest.mark.asyncio
async def test_credit_card_blocked():
    with pytest.raises(ContentBlockedError, match="Credit card"):
        await filter_request_params(
            {"notes": "Pay with 4111111111111111"}, "geocoding"
        )


@pytest.mark.asyncio
async def test_nested_pii_blocked():
    with pytest.raises(ContentBlockedError, match="SSN"):
        await filter_request_params(
            {"data": {"nested": {"deep": "SSN: 123-45-6789"}}}, "geocoding"
        )
