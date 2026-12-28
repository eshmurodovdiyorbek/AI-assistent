
from fastapi import FastAPI

from backend.config.settings import settings


from backend.api.v1.auth import router as auth_router
from backend.api.v1.users import router as users_router
from backend.api.v1.tasks import router as tasks_router
from backend.api.v1.calendar import router as calendar_router
from backend.api.v1.notes import router as notes_router
from backend.api.v1.notifications import router as notifications_router
from backend.api.v1.integrations import router as integrations_router


from backend.api.v1.camera import router as camera_router

from backend.api.v1.assistant import router as assistant_router


app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG
)


API_V1_PREFIX = "/api/v1"


app.include_router(
    auth_router,
    prefix=API_V1_PREFIX
)


app.include_router(
    users_router,
    prefix=API_V1_PREFIX
)


app.include_router(
    tasks_router,
    prefix=API_V1_PREFIX
)


app.include_router(
    calendar_router,
    prefix=API_V1_PREFIX
)


app.include_router(
    notes_router,
    prefix=API_V1_PREFIX
)


app.include_router(
    notifications_router,
    prefix=API_V1_PREFIX
)


app.include_router(
    integrations_router,
    prefix=API_V1_PREFIX
)


app.include_router(
    camera_router,
    prefix=API_V1_PREFIX
)


app.include_router(
    assistant_router,
    prefix=API_V1_PREFIX
)


@app.get(
    "/health",
    tags=["Health"]
)
def health_check():

    return {
        "status": "healthy",
        "app": settings.APP_NAME
    }
