from abc import ABC, abstractmethod

from langchain_core.language_models import (
    BaseChatModel,
)


class BaseLLMProvider(ABC):

    @abstractmethod
    def create_model(
        self,
    ) -> BaseChatModel:

        raise NotImplementedError

    @abstractmethod
    def get_provider_name(
        self,
    ) -> str:

        raise NotImplementedError