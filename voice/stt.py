import asyncio
import httpx
from config.settings import DEEPGRAM_API_KEY


async def transcribe_audio(audio_url: str) -> str:
    """
    Transcribe audio from a URL using Deepgram.
    Used for Twilio call recordings.
    """
    headers = {
        "Authorization": f"Token {DEEPGRAM_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "url": audio_url,
    }
    params = {
        "model": "nova-2",
        "smart_format": "true",
        "punctuate": "true",
        "diarize": "true",       # Separate speakers
        "language": "en-US",
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.deepgram.com/v1/listen",
            headers=headers,
            json=payload,
            params=params,
            timeout=60.0,
        )
        response.raise_for_status()
        data = response.json()

    transcript = data["results"]["channels"][0]["alternatives"][0]["transcript"]
    return transcript


async def transcribe_audio_bytes(audio_bytes: bytes, mimetype: str = "audio/wav") -> str:
    """
    Transcribe raw audio bytes (for real-time streaming).
    """
    headers = {
        "Authorization": f"Token {DEEPGRAM_API_KEY}",
        "Content-Type": mimetype,
    }
    params = {
        "model": "nova-2",
        "smart_format": "true",
        "punctuate": "true",
        "language": "en-US",
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.deepgram.com/v1/listen",
            headers=headers,
            content=audio_bytes,
            params=params,
            timeout=60.0,
        )
        response.raise_for_status()
        data = response.json()

    transcript = data["results"]["channels"][0]["alternatives"][0]["transcript"]
    return transcript