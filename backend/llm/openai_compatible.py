
import logging
from collections.abc import Iterator, Sequence

from openai import OpenAI, APIError

from llm.llm_provider import (
    LLMProvider,
    LLMChunk,
    Message,
    LLMProviderError,
)

logger = logging.getLogger(__name__)


class OpenAICompatibleProvider(LLMProvider):

    def __init__(
        self,
        model: str,
        base_url: str,
        api_key: str,
        include_usage: bool = False,
    ) -> None:

        self.model = model
        self.include_usage = include_usage

        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
        )

    def stream(
        self,
        messages: Sequence[Message],
        *,
        max_tokens: int = 1024,
    ) -> Iterator[LLMChunk]:

        logger.debug("Requesting model: %s", self.model)

        options = {}

        if self.include_usage:
            options["stream_options"] = {
                "include_usage": True
            }

        try:
            with self.client.chat.completions.create(
                model=self.model,
                messages=list(messages),
                max_tokens=max_tokens,
                stream=True,
                **options,
            ) as response:

                for chunk in response:

                    if chunk.choices:
                        delta = chunk.choices[0].delta.content

                        if delta:
                            yield LLMChunk(text=delta)

                    if chunk.usage is not None:
                        yield LLMChunk(
                            total_tokens=chunk.usage.total_tokens
                        )

        except APIError as exc:

            logger.debug(
                "Model %s failed with %s",
                self.model,
                type(exc).__name__,
            )

            raise LLMProviderError(
                f"Generation failed for {self.model}"
            ) from exc
