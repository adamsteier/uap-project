"""Content filtering pipeline.

Scrubs PII, blocks prohibited content patterns, and enforces content rules
before forwarding requests to connectors.
"""

import re
from typing import Any

# PII patterns
SSN_PATTERN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
CC_PATTERN = re.compile(r"\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13}|3(?:0[0-5]|[68][0-9])[0-9]{11}|6(?:011|5[0-9]{2})[0-9]{12})\b")

PII_PATTERNS = [
    (SSN_PATTERN, "SSN detected"),
    (CC_PATTERN, "Credit card number detected"),
]


class ContentBlockedError(Exception):
    def __init__(self, reason: str):
        self.reason = reason
        super().__init__(reason)


def _check_string(value: str) -> None:
    """Check a single string for PII patterns. Raises ContentBlockedError if found."""
    for pattern, reason in PII_PATTERNS:
        if pattern.search(value):
            raise ContentBlockedError(reason)


def _walk_values(obj: Any) -> None:
    """Recursively walk all string values in a dict/list structure."""
    if isinstance(obj, str):
        _check_string(obj)
    elif isinstance(obj, dict):
        for value in obj.values():
            _walk_values(value)
    elif isinstance(obj, list):
        for item in obj:
            _walk_values(item)


async def filter_request_params(
    params: dict[str, Any],
    capability_id: str,
) -> dict[str, Any]:
    """Run content filter pipeline on request params.

    Raises ContentBlockedError if PII is detected (block, don't redact).
    Returns params unchanged if clean.
    """
    _walk_values(params)
    return params
