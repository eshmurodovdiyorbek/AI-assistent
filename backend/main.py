from fastapi.staticfiles import StaticFiles
from fastapi.openapi.docs import get_swagger_ui_html,get_swagger_ui_oauth2_redirect_html
from swagger_ui_bundle import swagger_ui_path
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
from backend.api.v1.elevenlabs import router as elevenlabs_router

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG,
    docs_url=None,
    redoc_url=None,
)


API_V1_PREFIX = "/api/v1"

app.mount(
    "/swagger-ui",
    StaticFiles(directory=str(swagger_ui_path)),
    name="swagger-ui"
)
@app.get(
    "/docs",
    include_in_schema=False
)
async def custom_swagger_ui():

    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=f"{settings.APP_NAME} - Swagger UI",
        oauth2_redirect_url=app.swagger_ui_oauth2_redirect_url,
        swagger_js_url="/swagger-ui/swagger-ui-bundle.js",
        swagger_css_url="/swagger-ui/swagger-ui.css"
    )

@app.get(
    app.swagger_ui_oauth2_redirect_url,
    include_in_schema=False
)
async def swagger_ui_redirect():

    return get_swagger_ui_oauth2_redirect_html()

app.include_router(
    auth_router,
    prefix=API_V1_PREFIX
)


app.include_router(
    users_router,
    prefix=API_V1_PREFIX
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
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
    elevenlabs_router,
    prefix="/api/v1"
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
