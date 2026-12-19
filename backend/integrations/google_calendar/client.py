
import httpx


class GoogleCalendarClient:

    BASE_URL = "https://www.googleapis.com/calendar/v3"

    def __init__(self, access_token: str):
        if not access_token:
            raise ValueError("Google Calendar access token mavjud emas.")

        self.access_token = access_token

        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Accept": "application/json"
        }

        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            headers=self.headers,
            timeout=30.0
        )

    async def _request(
        self,
        method: str,
        endpoint: str,
        params: dict | None = None,
        data: dict | None = None
    ) -> dict | list:

        try:
            response = await self.client.request(
                method=method,
                url=endpoint,
                params=params,
                json=data
            )

            response.raise_for_status()

            if response.status_code == 204:
                return {}

            return response.json()

        except httpx.HTTPStatusError as error:
            raise RuntimeError(
                f"Google Calendar API xatosi: "
                f"{error.response.status_code} - {error.response.text}"
            ) from error

        except httpx.HTTPError as error:
            raise RuntimeError(
                f"Google Calendar bilan aloqa xatosi: {error}"
            ) from error

    async def get_calendars(self) -> dict:
        return await self._request(
            method="GET",
            endpoint="/users/me/calendarList"
        )

    async def get_events(
        self,
        calendar_id: str = "primary",
        time_min: str | None = None,
        time_max: str | None = None,
        max_results: int = 20,
        page_token: str | None = None
    ) -> dict:

        return await self._request(
            method="GET",
            endpoint=f"/calendars/{calendar_id}/events",
            params={
                "timeMin": time_min,
                "timeMax": time_max,
                "maxResults": max_results,
                "pageToken": page_token,
                "singleEvents": True,
                "orderBy": "startTime"
            }
        )

    async def get_event(
        self,
        event_id: str,
        calendar_id: str = "primary"
    ) -> dict:

        if not event_id:
            raise ValueError("Event ID mavjud emas.")

        return await self._request(
            method="GET",
            endpoint=f"/calendars/{calendar_id}/events/{event_id}"
        )

    async def create_event(
        self,
        event_data: dict,
        calendar_id: str = "primary"
    ) -> dict:

        if not event_data:
            raise ValueError("Tadbir ma'lumotlari mavjud emas.")

        return await self._request(
            method="POST",
            endpoint=f"/calendars/{calendar_id}/events",
            data=event_data
        )

    async def update_event(
        self,
        event_id: str,
        event_data: dict,
        calendar_id: str = "primary"
    ) -> dict:

        if not event_id:
            raise ValueError("Event ID mavjud emas.")

        if not event_data:
            raise ValueError("Yangilash uchun ma'lumot mavjud emas.")

        return await self._request(
            method="PATCH",
            endpoint=f"/calendars/{calendar_id}/events/{event_id}",
            data=event_data
        )

    async def delete_event(
        self,
        event_id: str,
        calendar_id: str = "primary"
    ) -> dict:

        if not event_id:
            raise ValueError("O'chiriladigan Event ID kerak.")

        return await self._request(
            method="DELETE",
            endpoint=f"/calendars/{calendar_id}/events/{event_id}"
        )

    async def search_events(
        self,
        query: str,
        calendar_id: str = "primary",
        max_results: int = 20
    ) -> dict:

        if not query or not query.strip():
            raise ValueError("Qidiruv so'rovi bo'sh bo'lishi mumkin emas.")

        return await self._request(
            method="GET",
            endpoint=f"/calendars/{calendar_id}/events",
            params={
                "q": query,
                "maxResults": max_results,
                "singleEvents": True,
                "orderBy": "startTime"
            }
        )

    async def quick_add_event(
        self,
        text: str,
        calendar_id: str = "primary"
    ) -> dict:

        if not text or not text.strip():
            raise ValueError("Tadbir matni bo'sh bo'lishi mumkin emas.")

        return await self._request(
            method="POST",
            endpoint=f"/calendars/{calendar_id}/events/quickAdd",
            params={"text": text}
        )

    async def close(self):
        await self.client.aclose()
