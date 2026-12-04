import logging

from fastapi import FastAPI

from fastapi.staticfiles import StaticFiles

from fastapi.responses import FileResponse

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


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=(
        "An asynchronous streaming API "
        "adapted from a multimodal LangGraph Agent."
    ),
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