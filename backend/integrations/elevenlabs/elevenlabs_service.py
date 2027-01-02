
import httpx

from fastapi import HTTPException, status

from backend.config.settings import settings


class ElevenLabsService:

    BASE_URL = "https://api.elevenlabs.io/v1"

    def __init__(self):
        self.api_key = settings.ELEVENLABS_API_KEY
        self.agent_id = settings.ELEVENLABS_AGENT_ID

    async def get_signed_url(self) -> str:
        url = (
            f"{self.BASE_URL}/convai/conversation/"
            f"get-signed-url"
        )

        headers = {
            "xi-api-key": self.api_key
        }

        params = {
            "agent_id": self.agent_id
        }

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                response = await client.get(
                    url,
                    headers=headers,
                    params=params
                )

                response.raise_for_status()

                data = response.json()

                signed_url = data.get("signed_url")

                if not signed_url:
                    raise HTTPException(
                        status_code=status.HTTP_502_BAD_GATEWAY,
                        detail="ElevenLabs signed URL qaytarmadi."
                    )

                return signed_url

        except httpx.HTTPStatusError as error:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="ElevenLabs API so'rovni rad etdi."
            ) from error

        except httpx.RequestError as error:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="ElevenLabs xizmatiga ulanib bo'lmadi."
            ) from error
