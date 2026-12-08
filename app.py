from __future__ import annotations

import asyncio
import logging
from pathlib import Path

import edge_tts
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("khmer-tts")
BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="សំឡេងខ្មែរ · Khmer TTS", docs_url=None, redoc_url=None)
# Keep upstream requests bounded so a free Render instance cannot be overwhelmed.
_generation_slots = asyncio.Semaphore(2)

VOICES = [
    {
        "id": "km-KH-SreymomNeural",
        "name": "ស្រីមុំ",
        "english": "Sreymom",
        "gender": "Female",
        "description": "សំឡេងស្ត្រី · ទន់ភ្លន់ និងច្បាស់",
    },
    {
        "id": "km-KH-PisethNeural",
        "name": "ពិសិដ្ឋ",
        "english": "Piseth",
        "gender": "Male",
        "description": "សំឡេងបុរស · ធម្មជាតិ និងច្បាស់",
    },
]
ALLOWED_VOICES = {voice["id"] for voice in VOICES}


class SpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
    voice: str = Field(default="km-KH-SreymomNeural")
    rate: int = Field(default=0, ge=-50, le=50)
    pitch: int = Field(default=0, ge=-50, le=50)


@app.get("/")
async def home() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/voices")
async def voices() -> dict[str, list[dict[str, str]]]:
    return {"voices": VOICES}


@app.post("/api/speech")
async def speech(request: SpeechRequest) -> Response:
    text = request.text.strip()
    if not text:
        raise HTTPException(status_code=422, detail="សូមបញ្ចូលអត្ថបទជាមុនសិន។")
    if request.voice not in ALLOWED_VOICES:
        raise HTTPException(status_code=400, detail="សំឡេងដែលបានជ្រើសរើសមិនត្រឹមត្រូវទេ។")

    rate = f"{request.rate:+d}%"
    pitch = f"{request.pitch:+d}Hz"
    try:
        async with _generation_slots:
            communicate = edge_tts.Communicate(
                text=text,
                voice=request.voice,
                rate=rate,
                pitch=pitch,
            )
            chunks: list[bytes] = []
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    chunks.append(chunk["data"])
            audio = b"".join(chunks)
        if not audio:
            raise RuntimeError("The speech service returned no audio")
        return Response(
            content=audio,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": 'inline; filename="khmer-speech.mp3"',
                "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff",
            },
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Speech generation failed")
        raise HTTPException(
            status_code=502,
            detail="មិនអាចបង្កើតសំឡេងបានទេ។ សូមព្យាយាមម្ដងទៀត។",
        ) from exc
