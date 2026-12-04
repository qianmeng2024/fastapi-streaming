import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent

STATIC_DIR = BASE_DIR / "static"

load_dotenv(
    BASE_DIR / ".env",
    override=False,
)


APP_NAME = "FastAPI Streaming Agent"

APP_VERSION = "1.0.0"

LLM_PROVIDER = os.getenv(
    "LLM_PROVIDER",
    "volcano",
)

RECURSION_LIMIT = int(
    os.getenv(
        "RECURSION_LIMIT",
        "25",
    )
)

MAX_HISTORY_MESSAGES = 20

MAX_MESSAGE_LENGTH = 4000