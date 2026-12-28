from backend.database.connection import SessionLocal
from backend.database.repositories.camera_repository import CameraRepository
from backend.integrations.camera.camera_manager import CameraManager


class DatabaseCameraLookup:

    def get_camera(self, user_id, camera_id):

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