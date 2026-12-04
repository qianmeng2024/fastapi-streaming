import os
import logging

from langchain_core.language_models import (
    BaseChatModel,
)

from app.llm.base import BaseLLMProvider

from app.llm.volcano import (
    VolcanoLLMProvider,
)

from app.llm.siliconflow import (
    SiliconFlowLLMProvider,
)


logger = logging.getLogger(__name__)


PROVIDERS = {
    "volcano": VolcanoLLMProvider,
    "siliconflow": SiliconFlowLLMProvider,
}


def create_llm(
    provider: str | None = None,
) -> BaseChatModel:

    provider = (
        provider
        or os.getenv(
            "LLM_PROVIDER",
            "volcano",
        )
    ).lower().strip()

    provider_class = PROVIDERS.get(
        provider
    )

    if provider_class is None:

        raise ValueError(
            f"Unsupported LLM provider: {provider}"
        )

    instance: BaseLLMProvider = (
        provider_class()
    )

    model = instance.create_model()

    logger.info(
        "LLM created: %s",
        instance.get_provider_name(),
    )

    return model