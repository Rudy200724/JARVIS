from abc import ABC, abstractmethod
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from typing import TypedDict


class Message(TypedDict):
    role: str
    content: str


@dataclass(frozen=True, slots=True)
class LLMChunk:
    text: str = ""
    total_tokens: int | None = None


class LLMProviderError(Exception):
    """Raised when an LLM provider fails to generate a response."""


class LLMProvider(ABC):
    """
    Common interface for local and cloud LLM providers.
    """

    @abstractmethod
    def stream(
        self,
        messages: Sequence[Message],
        *,
        max_tokens: int = 1024,
    ) -> Iterator[LLMChunk]:
        """
        Generate and stream a response.

        Providers must convert their native response
        format into LLMChunk objects.

        total_tokens represents cumulative usage for
        the current request, when available.

        Raises:
            LLMProviderError: If the provider fails.
        """
        raise NotImplementedError
