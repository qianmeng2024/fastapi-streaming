import os

from langchain_openai import ChatOpenAI

from app.llm.base import BaseLLMProvider


class VolcanoLLMProvider(BaseLLMProvider):

    def __init__(self):

        self.api_key = os.getenv(
            "VOLCANO_API_KEY",
            "",
        ).strip()

        self.base_url = os.getenv(
            "VOLCANO_BASE_URL",
            "https://ark.cn-beijing.volces.com/api/v3",
        ).strip()

        self.model_name = os.getenv(
            "VOLCANO_MODEL_NAME",
            "doubao-seed-1-6-251015",
        ).strip()

        self.thinking_enabled = (
            os.getenv(
                "VOLCANO_THINKING_ENABLED",
                "false",
            ).lower() == "true"
        )

        if not self.api_key:

            raise RuntimeError(
                "VOLCANO_API_KEY is not configured."
            )

    def create_model(self) -> ChatOpenAI:

        thinking_type = (
            "enabled"
            if self.thinking_enabled
            else "disabled"
        )

        return ChatOpenAI(
            model=self.model_name,
            api_key=self.api_key,
            base_url=self.base_url,
            temperature=0.7,
            streaming=True,
            max_tokens=2048,
            timeout=60,
            max_retries=2,
            model_kwargs={
                "parallel_tool_calls": False,
            },
            extra_body={
                "thinking": {
                    "type": thinking_type,
                }
            },
        )

    def get_provider_name(self) -> str:

        return "volcano"