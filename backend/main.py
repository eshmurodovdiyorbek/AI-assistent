from fastapi import FastAPI

from backend.config.settings import settings


app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME
    }
