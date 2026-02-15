"""Mock web proxy connector — simulates fetching/scraping web pages."""

import asyncio
import hashlib
import random

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()

MOCK_PAGES = {
    "https://example.com": {
        "title": "Example Domain",
        "text": "This domain is for use in illustrative examples in documents.",
        "word_count": 11,
    },
    "https://httpbin.org/json": {
        "title": "httpbin JSON",
        "text": '{"slideshow": {"title": "Sample Slide Show"}}',
        "word_count": 5,
    },
}


class ProxyRequest(BaseModel):
    url: str
    format: str = "text"  # text, html, markdown


class ProxyPremiumRequest(ProxyRequest):
    javascript: bool = False
    wait_ms: int = 0
    selector: str | None = None
    screenshot: bool = False


@router.post("/proxy")
async def fetch_page(request: ProxyRequest):
    await asyncio.sleep(random.uniform(0.1, 0.25))

    if not request.url.startswith("http"):
        raise HTTPException(status_code=400, detail="URL must start with http")

    page = MOCK_PAGES.get(request.url)
    if page:
        return {
            "url": request.url,
            "status_code": 200,
            "title": page["title"],
            "content": page["text"],
            "word_count": page["word_count"],
            "format": request.format,
        }

    url_hash = hashlib.md5(request.url.encode()).hexdigest()[:8]
    return {
        "url": request.url,
        "status_code": 200,
        "title": f"Page {url_hash}",
        "content": f"Mock content for {request.url}. This is simulated page data.",
        "word_count": random.randint(100, 5000),
        "format": request.format,
    }


@router.post("/proxy-premium")
async def fetch_page_premium(request: ProxyPremiumRequest):
    await asyncio.sleep(random.uniform(0.15, 0.4))

    if not request.url.startswith("http"):
        raise HTTPException(status_code=400, detail="URL must start with http")

    url_hash = hashlib.md5(request.url.encode()).hexdigest()[:8]
    page = MOCK_PAGES.get(request.url, {
        "title": f"Page {url_hash}",
        "text": f"Mock content for {request.url}.",
        "word_count": random.randint(100, 5000),
    })

    result = {
        "url": request.url,
        "status_code": 200,
        "title": page["title"],
        "content": page["text"],
        "word_count": page["word_count"],
        "format": request.format,
        "javascript_rendered": request.javascript,
        "load_time_ms": random.randint(200, 2000),
    }

    if request.selector:
        result["selected_content"] = f"<div>{page['text'][:100]}</div>"

    if request.screenshot:
        result["screenshot_url"] = f"https://mock-images.uap.dev/screenshot/{url_hash}.png"

    return result
