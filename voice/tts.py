import edge_tts
import asyncio
import tempfile
import os
from typing import Optional
from config.settings import TTS_VOICE


async def text_to_speech(text: str, output_path: Optional[str] = None) -> str:
    """
    Convert text to speech using Edge TTS (Microsoft, free).
    Returns path to the generated MP3 file.
    """
    if output_path is None:
        tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False, dir="./data")
        output_path = tmp.name
        tmp.close()

    communicate = edge_tts.Communicate(text, TTS_VOICE)
    await communicate.save(output_path)
    return output_path


async def text_to_speech_bytes(text: str) -> bytes:
    """
    Convert text to speech and return raw bytes.
    """
    path = await text_to_speech(text)
    with open(path, "rb") as f:
        audio_bytes = f.read()
    os.unlink(path)
    return audio_bytes


# ── Available voices for reference ──────────────────────
# en-US-GuyNeural       → Natural American male
# en-US-JennyNeural     → Natural American female
# en-US-AriaNeural      → Professional American female
# en-GB-RyanNeural      → British male
# en-IN-NeerjaNeural    → Indian female
# en-IN-PrabhatNeural   → Indian male