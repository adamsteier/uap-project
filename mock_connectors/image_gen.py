"""Mock image generation connector — simulates AI image generation."""

import asyncio
import hashlib
import random

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()


class ImageGenRequest(BaseModel):
    prompt: str
    size: str = "512x512"


class ImageGenPremiumRequest(ImageGenRequest):
    style: str = "realistic"  # realistic, artistic, cartoon, abstract
    negative_prompt: str | None = None
    seed: int | None = None
    steps: int = 30


@router.post("/image-gen")
async def generate_image(request: ImageGenRequest):
    await asyncio.sleep(random.uniform(0.1, 0.3))

    if not request.prompt or len(request.prompt) < 3:
        raise HTTPException(status_code=400, detail="Prompt too short")

    prompt_hash = hashlib.md5(request.prompt.encode()).hexdigest()[:12]

    return {
        "image_url": f"https://mock-images.uap.dev/gen/{prompt_hash}_{request.size}.png",
        "format": "png",
        "size": request.size,
        "generation_time_ms": random.randint(1200, 3000),
    }


@router.post("/image-gen-premium")
async def generate_image_premium(request: ImageGenPremiumRequest):
    await asyncio.sleep(random.uniform(0.15, 0.4))

    if not request.prompt or len(request.prompt) < 3:
        raise HTTPException(status_code=400, detail="Prompt too short")

    seed = request.seed or random.randint(1, 999999)
    prompt_hash = hashlib.md5(f"{request.prompt}:{seed}".encode()).hexdigest()[:12]

    return {
        "image_url": f"https://mock-images.uap.dev/gen/{prompt_hash}_{request.size}_{request.style}.png",
        "format": "png",
        "size": request.size,
        "style": request.style,
        "seed": seed,
        "steps": request.steps,
        "generation_time_ms": random.randint(2000, 5000),
        "model": "stable-diffusion-xl",
        "nsfw_detected": False,
    }
