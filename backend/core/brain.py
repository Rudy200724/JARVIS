import logging
from collections.abc import Iterator, Sequence
from time import perf_counter

from llm.llm_provider import (
    LLMProvider,
    LLMProviderError,
    Message,
)

logger = logging.getLogger(__name__)


class Brain:

    def __init__(
        self,
        providers: Sequence[LLMProvider],
        initial_messages: Sequence[Message] = (),
        max_tokens: int = 1024,
    ) -> None:

        if not providers:
            raise ValueError(
                "At least one LLM provider is required"
            )

        self.providers = list(providers)
        self.current_provider = 0

        self.messages: list[Message] = [
            message.copy()
            for message in initial_messages
        ]

        self.max_tokens = max_tokens
        self.total_tokens = 0

        logger.debug(
            "Brain initialized with %d providers",
            len(self.providers),
        )

    def switch_provider(self) -> None:

        self.current_provider = (
            self.current_provider + 1
        ) % len(self.providers)

        logger.debug(
            "Switched to provider index %d",
            self.current_provider,
        )

    def get_response(
        self,
        user_input: str,
    ) -> Iterator[str]:

        user_message: Message = {
            "role": "user",
            "content": user_input,
        }

        request_messages = [
            *self.messages,
            user_message,
        ]

        for _ in range(len(self.providers)):

            provider = self.providers[self.current_provider]

            full_response: list[str] = []
            request_tokens = 0

            start_time = perf_counter()

            logger.debug(
                "Attempting provider %d (%s)",
                self.current_provider,
                type(provider).__name__,
            )

            try:

                for chunk in provider.stream(
                    request_messages,
                    max_tokens=self.max_tokens,
                ):

                    if chunk.total_tokens is not None:
                        request_tokens = chunk.total_tokens

                    if chunk.text:

                        if not full_response:
                            logger.debug(
                                "Time to first text: %.3fs",
                                perf_counter() - start_time,
                            )

                        full_response.append(chunk.text)

                        yield chunk.text

                reply = "".join(full_response)

                self.messages.extend([
                    user_message,
                    {
                        "role": "assistant",
                        "content": reply,
                    },
                ])

                self.total_tokens += request_tokens

                logger.debug(
                    "Generation completed in %.3fs",
                    perf_counter() - start_time,
                )

                logger.debug(
                    "Request tokens: %d | Total tokens: %d",
                    request_tokens,
                    self.total_tokens,
                )

                return

            except LLMProviderError as exc:

                self.total_tokens += request_tokens

                logger.warning(
                    "Provider %d failed: %s",
                    self.current_provider,
                    exc,
                )

                self.switch_provider()

                if full_response:
                    yield "\n[Response interrupted.]"
                    return

        logger.error("All LLM providers failed")

        yield "All models failed."
