"""Mock text-to-speech connector — simulates TTS generation."""

import asyncio
import hashlib
import random

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()


class TTSRequest(BaseModel):
    text: str
    language: str = "en"


class TTSPremiumRequest(TTSRequest):
    voice: str = "default"  # default, male, female, child
    speed: float = 1.0
    format: str = "mp3"  # mp3, wav, ogg
    ssml: bool = False


@router.post("/tts")
async def text_to_speech(request: TTSRequest):
    await asyncio.sleep(random.uniform(0.1, 0.25))

    if not request.text or len(request.text) < 2:
        raise HTTPException(status_code=400, detail="Text too short")
    if len(request.text) > 5000:
        raise HTTPException(status_code=400, detail="Text exceeds 5000 character limit")

    text_hash = hashlib.md5(request.text.encode()).hexdigest()[:12]
    duration_seconds = len(request.text) * 0.06  # ~60ms per character

    return {
        "audio_url": f"https://mock-audio.uap.dev/tts/{text_hash}_{request.language}.mp3",
        "format": "mp3",
        "duration_seconds": round(duration_seconds, 1),
        "character_count": len(request.text),
    }


@router.post("/tts-premium")
async def text_to_speech_premium(request: TTSPremiumRequest):
    await asyncio.sleep(random.uniform(0.12, 0.3))

    if not request.text or len(request.text) < 2:
        raise HTTPException(status_code=400, detail="Text too short")
    if len(request.text) > 10000:
        raise HTTPException(status_code=400, detail="Text exceeds 10000 character limit")

    text_hash = hashlib.md5(f"{request.text}:{request.voice}".encode()).hexdigest()[:12]
    duration_seconds = len(request.text) * 0.06 / request.speed

    return {
        "audio_url": f"https://mock-audio.uap.dev/tts/{text_hash}_{request.language}_{request.voice}.{request.format}",
        "format": request.format,
        "duration_seconds": round(duration_seconds, 1),
        "character_count": len(request.text),
        "voice": request.voice,
        "speed": request.speed,
        "sample_rate": 44100 if request.format == "wav" else 22050,
        "bitrate_kbps": 192 if request.format != "ogg" else 128,
    }
