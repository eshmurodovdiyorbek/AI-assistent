from backend.integrations.google_calendar.client import GoogleCalendarClient

class GoogleCalendarService:

    def __init__(self,client: GoogleCalendarClient):
        self.client = client


    async def get_calendars(self) -> dict:
        return await self.client.get_calendars()

    async def get_events(
        self,
        calendar_id: str = "primary",
        time_min: str | None = None,
        time_max: str | None = None,
        max_results: int = 20,
        page_token: str | None = None
    ) -> dict:

        return await self.client.get_events(
            calendar_id=calendar_id,
            time_min=time_min,
            time_max=time_max,
            max_results=max_results,
            page_token=page_token
        )

    async def get_event(
        self,
        event_id: str,
        calendar_id: str = "primary"
    ) -> dict:

        if not event_id or not event_id.strip():
            raise ValueError("Event ID mavjud emas.")

        return await self.client.get_event(
            event_id=event_id,
            calendar_id=calendar_id
        )

    async def create_event(
        self,
        event_data: dict,
        calendar_id: str = "primary"
    ) -> dict:

        if not event_data:
            raise ValueError("Tadbir ma'lumotlari mavjud emas.")

        return await self.client.create_event(
            event_data=event_data,
            calendar_id=calendar_id
        )

    async def update_event(
        self,
        event_id: str,
        event_data: dict,
        calendar_id: str = "primary"
    ) -> dict:

        if not event_id or not event_id.strip():
            raise ValueError("Event ID mavjud emas.")

        if not event_data:
            raise ValueError("Yangilash uchun ma'lumot mavjud emas.")

        return await self.client.update_event(
            event_id=event_id,
            event_data=event_data,
            calendar_id=calendar_id
        )

    async def delete_event(
        self,
        event_id: str,
        calendar_id: str = "primary"
    ) -> dict:

        if not event_id or not event_id.strip():
            raise ValueError("O'chiriladigan Event ID kerak.")

        return await self.client.delete_event(
            event_id=event_id,
            calendar_id=calendar_id
        )

    async def search_events(
        self,
        query: str,
        calendar_id: str = "primary",
        max_results: int = 20
    ) -> dict:

        if not query or not query.strip():
            raise ValueError("Qidiruv so'rovi bo'sh bo'lishi mumkin emas.")

        return await self.client.search_events(
            query=query,
            calendar_id=calendar_id,
            max_results=max_results
        )

    async def quick_add_event(
        self,
        text: str,
        calendar_id: str = "primary"
    ) -> dict:

        if not text or not text.strip():
            raise ValueError("Tadbir matni bo'sh bo'lishi mumkin emas.")

        return await self.client.quick_add_event(
            text=text,
            calendar_id=calendar_id
        )

    async def close(self):
        await self.client.close()
