from collections.abc import Iterator, Sequence
from openai import OpenAI
from llm.llm_provider import LLMProvider, LLMChunk, Message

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
        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def stream(
        self,
        messages: Sequence[Message],
        *,
        max_tokens: int = 1024,
    ) -> Iterator[LLMChunk]:

        with self.client.chat.completions.create(
            model=self.model,
            messages=list(messages),
            max_tokens=max_tokens,
            stream=True,
            stream_options=(
                {"include_usage": True}
                if self.include_usage
                else None
            ),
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
