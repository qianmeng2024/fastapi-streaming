import logging

from fastapi import FastAPI, Request
from fastapi.openapi.docs import (
    get_redoc_html,
    get_swagger_ui_html,
    get_swagger_ui_oauth2_redirect_html,
)
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.config import (
    APP_NAME,
    APP_VERSION,
    STATIC_DIR,
)

from app.routers import chat


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    ),
)


OPENAPI_PATH = "/openapi.json"
SWAGGER_OAUTH_REDIRECT_PATH = "/docs/oauth2-redirect"
DOCS_ASSET_PATH = "/static/vendor"


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=(
        "An asynchronous streaming API "
        "adapted from a multimodal LangGraph Agent."
    ),
    openapi_url=OPENAPI_PATH,
    docs_url=None,
    redoc_url=None,
    swagger_ui_oauth2_redirect_url=SWAGGER_OAUTH_REDIRECT_PATH,
)


app.include_router(
    chat.router,
    prefix="/api",
    tags=["Chat"],
)


app.mount(
    "/static",
    StaticFiles(
        directory=STATIC_DIR,
    ),
    name="static",
)


async def swagger_docs(request: Request) -> HTMLResponse:
    root_path = request.scope.get("root_path", "").rstrip("/")
    assets = root_path + DOCS_ASSET_PATH
    return get_swagger_ui_html(
        openapi_url=root_path + OPENAPI_PATH,
        title=f"{app.title} - Swagger UI",
        swagger_js_url=f"{assets}/swagger-ui-bundle.js",
        swagger_css_url=f"{assets}/swagger-ui.css",
        swagger_favicon_url=f"{assets}/swagger-favicon.png",
        oauth2_redirect_url=root_path + SWAGGER_OAUTH_REDIRECT_PATH,
        swagger_ui_parameters={"validatorUrl": None},
    )


async def swagger_oauth_redirect(request: Request) -> HTMLResponse:
    return get_swagger_ui_oauth2_redirect_html()


async def redoc_docs(request: Request) -> HTMLResponse:
    root_path = request.scope.get("root_path", "").rstrip("/")
    assets = root_path + DOCS_ASSET_PATH
    return get_redoc_html(
        openapi_url=root_path + OPENAPI_PATH,
        title=f"{app.title} - ReDoc",
        redoc_js_url=f"{assets}/redoc.standalone.js",
        redoc_favicon_url=f"{assets}/swagger-favicon.png",
        with_google_fonts=False,
    )


app.add_route("/docs", swagger_docs, include_in_schema=False)
app.add_route(SWAGGER_OAUTH_REDIRECT_PATH, swagger_oauth_redirect, include_in_schema=False)
app.add_route("/redoc", redoc_docs, include_in_schema=False)


@app.get(
    "/",
    include_in_schema=False,
)
async def index():

    return FileResponse(
        STATIC_DIR / "index.html"
    )


@app.get(
    "/api/health",
    tags=["Health"],
)
async def health():

    return {
        "status": "ok",
        "service": APP_NAME,
        "version": APP_VERSION,
        "modes": [
            "offline",
            "live",
        ],
    }
