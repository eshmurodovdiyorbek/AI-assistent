from fastapi import FastAPI

from backend.config.settings import settings
from backend.api.v1.auth import router as auth_router


app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG
)

app.include_router(
    auth_router,
    prefix="/api/v1"
)
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME
    }
