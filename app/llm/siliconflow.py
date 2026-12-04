import os

from langchain_openai import ChatOpenAI

from app.llm.base import BaseLLMProvider


class SiliconFlowLLMProvider(BaseLLMProvider):

    def __init__(self):

        self.api_key = os.getenv(
            "OPENAI_API_KEY",
            "",
        ).strip()

        self.base_url = os.getenv(
            "OPENAI_BASE_URL",
            "https://api.siliconflow.cn/v1",
        ).strip()

        self.model_name = os.getenv(
            "MODEL_NAME",
            "deepseek-ai/DeepSeek-V3.1-Terminus",
        ).strip()

        if not self.api_key:

            raise RuntimeError(
                "OPENAI_API_KEY is not configured."
            )

    def create_model(self) -> ChatOpenAI:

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
        )

    def get_provider_name(self) -> str:

        return "siliconflow"