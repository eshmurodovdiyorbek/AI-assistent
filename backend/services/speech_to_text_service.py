from pathlib import Path
from groq import AsyncGroq

from backend.config.settings import settings

class SpeechToTextService:
    def __init__(self):
        self.client = AsyncGroq(
            api_key=settings.GROQ_API_TOKEN
        )

    async def transcribe_audio(self, audio_bytes: bytes, filename: str) -> str:
        transcription = await self.client.audio.transcriptions.create(
            file=(filename, audio_bytes),
            model="whisper-large-v3",
            response_format="text"
        )

        return transcription