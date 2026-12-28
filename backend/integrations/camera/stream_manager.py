import asyncio

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4
from backend.database.connection import SessionLocal
from backend.database.repositories.camera_repository import CameraRepository
from backend.integrations.camera.camera_manager import CameraManager


StreamSourceType = Literal[
    "browser_webrtc",
    "ip_rtsp"
]

StreamStatus = Literal[
    "starting",
    "live",
    "stopping",
    "stopped",
    "error"
]


@dataclass
class StreamSession:

    id: UUID
    user_id: UUID
    camera_id: UUID
    source_type: StreamSourceType
    stream_path: str
    status: StreamStatus
    created_at: datetime
    updated_at: datetime
    error_message: str | None = None


class StreamManager:

    def __init__(self,camera_manager: CameraManager):

        self.camera_manager = camera_manager

        self._streams: dict[UUID, StreamSession] = {}

        self._camera_streams: dict[UUID, UUID] = {}

        self._lock = asyncio.Lock()


    @staticmethod
    def _serialize_stream(stream: StreamSession) -> dict:

        return {
            "id": str(stream.id),
            "user_id": str(stream.user_id),
            "camera_id": str(stream.camera_id),
            "source_type": stream.source_type,
            "stream_path": stream.stream_path,
            "status": stream.status,
            "created_at": stream.created_at.isoformat(),
            "updated_at": stream.updated_at.isoformat(),
            "error_message": stream.error_message
        }

    async def start_stream(
        self,
        user_id: UUID,
        camera_id: UUID
    ) -> dict:

        camera =  self.camera_manager.get_camera(
            user_id=user_id,
            camera_id=camera_id
        )

        if camera["camera_type"] == "ip":
            source_type = "ip_rtsp"
        else:
            source_type = "browser_webrtc"

        async with self._lock:

            existing_stream_id = self._camera_streams.get(
                camera_id
            )

            if existing_stream_id:

                existing_stream = self._streams.get(
                    existing_stream_id
                )

                if existing_stream and existing_stream.status in {
                    "starting",
                    "live",
                    "stopping"
                }:
                    raise ValueError(
                        "Bu kamera uchun allaqachon oqim mavjud."
                    )

            now = datetime.now(timezone.utc)

            stream_id = uuid4()

            stream = StreamSession(
                id=stream_id,
                user_id=user_id,
                camera_id=camera_id,
                source_type=source_type,
                stream_path=(
                    f"cameras/{user_id}/{camera_id}"
                ),
                status="starting",
                created_at=now,
                updated_at=now
            )

            self._streams[stream_id] = stream

            self._camera_streams[camera_id] = stream_id

            return self._serialize_stream(stream)


    async def stop_stream(
        self,
        user_id: UUID,
        camera_id: UUID
    ) -> dict:

        async with self._lock:

            stream_id = self._camera_streams.get(camera_id)

            if stream_id is None:
                raise ValueError(
                    "Bu kamera uchun faol video oqimi mavjud emas."
                )

            stream = self._streams.get(stream_id)

            if stream is None:
                raise ValueError(
                    "Video oqimi topilmadi."
                )

            if stream.user_id != user_id:
                raise ValueError(
                    "Bu video oqimi sizga tegishli emas."
                )

            if stream.status not in {"starting", "live"}:
                raise ValueError(
                    "Video oqimini to'xtatib bo'lmaydi."
                )

            now = datetime.now(timezone.utc)

            stream.status = "stopping"
            stream.updated_at = now


            stream.status = "stopped"
            stream.updated_at = datetime.now(timezone.utc)

            del self._camera_streams[camera_id]

            return self._serialize_stream(stream)

    async def get_stream(
            self,
            user_id: UUID,
            camera_id: UUID
    ) -> dict:

        async with self._lock:

            stream_id = self._camera_streams.get(camera_id)

            if stream_id is None:
                raise ValueError(
                    "Bu kamera uchun video oqimi mavjud emas."
                )

            stream = self._streams.get(stream_id)

            if stream is None:
                raise ValueError(
                    "Video oqimi topilmadi."
                )

            if stream.user_id != user_id:
                raise ValueError(
                    "Bu video oqimi sizga tegishli emas."
                )

            return self._serialize_stream(stream)


class DatabaseCameraLookup:

    def get_camera(self, user_id: UUID, camera_id:UUID) -> dict:

        db = SessionLocal()

        try:
            repository = CameraRepository(db)
            manager = CameraManager(repository)

            return manager.get_camera(
                user_id=user_id,
                camera_id=camera_id
            )

        finally:
            db.close()