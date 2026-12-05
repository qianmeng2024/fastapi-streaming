import logging
import os
from pathlib import Path

from dotenv import load_dotenv


logger = logging.getLogger(__name__)
DEFAULT_RECURSION_LIMIT = 25


def _load_recursion_limit() -> int:
    setting = os.getenv("RECURSION_LIMIT", "").strip()
    if not setting:
        return DEFAULT_RECURSION_LIMIT

    try:
        limit = int(setting)
    except ValueError:
        pass
    else:
        if limit > 0:
            return limit

    logger.warning(
        "RECURSION_LIMIT must be a positive integer. Using %d.",
        DEFAULT_RECURSION_LIMIT,
    )
    return DEFAULT_RECURSION_LIMIT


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

RECURSION_LIMIT = _load_recursion_limit()

MAX_HISTORY_MESSAGES = 20

MAX_MESSAGE_LENGTH = 4000
