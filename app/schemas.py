from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    field_validator,
)

from app.config import (
    MAX_HISTORY_MESSAGES,
    MAX_MESSAGE_LENGTH,
)


class ChatMessage(BaseModel):

    role: Literal[
        "user",
        "assistant",
    ]

    content: str = Field(
        max_length=MAX_MESSAGE_LENGTH,
    )


class ChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=MAX_MESSAGE_LENGTH,
    )

    messages: list[ChatMessage] = Field(
        default_factory=list,
        max_length=MAX_HISTORY_MESSAGES,
    )

    session_id: str | None = Field(
        default=None,
        max_length=100,
    )

    mode: Literal[
        "offline",
        "live",
    ] = "offline"

    delay_ms: int = Field(
        default=40,
        ge=0,
        le=500,
    )

    @field_validator("message")
    @classmethod
    def validate_message(
        cls,
        value: str,
    ) -> str:

        value = value.strip()

        if not value:
            raise ValueError(
                "Message must not be empty"
            )

        return value