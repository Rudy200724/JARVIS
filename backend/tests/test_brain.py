import logging
import unittest
from collections.abc import Iterator, Sequence

from core.brain import Brain

from llm.llm_provider import (
    LLMProvider,
    LLMChunk,
    LLMProviderError,
    Message,
)

DEBUG = True


class MockProvider(LLMProvider):

    def __init__(
        self,
        fail: bool = False,
        fail_after_text: bool = False,
    ):

        self.fail = fail
        self.fail_after_text = fail_after_text
        self.calls = 0

    def stream(
        self,
        messages: Sequence[Message],
        *,
        max_tokens: int = 1024,
    ) -> Iterator[LLMChunk]:

        self.calls += 1

        if self.fail:
            raise LLMProviderError("Simulated failure")

        yield LLMChunk(text="Hello, ")

        if self.fail_after_text:
            raise LLMProviderError("Interrupted stream")

        yield LLMChunk(text="I am RUBI!")

        yield LLMChunk(total_tokens=10)
        yield LLMChunk(total_tokens=15)


class TestBrain(unittest.TestCase):

    def test_normal_response(self):

        brain = Brain(
            providers=[MockProvider()]
        )

        reply = "".join(
            brain.get_response("Hello")
        )

        self.assertEqual(
            reply,
            "Hello, I am RUBI!",
        )

    def test_token_tracking(self):

        brain = Brain(
            providers=[MockProvider()]
        )

        list(brain.get_response("Hello"))

        self.assertEqual(brain.total_tokens, 15)

        list(brain.get_response("Hello again"))

        self.assertEqual(brain.total_tokens, 30)

    def test_conversation_history(self):

        brain = Brain(
            providers=[MockProvider()]
        )

        list(brain.get_response("Hello"))

        self.assertEqual(len(brain.messages), 2)

        self.assertEqual(
            brain.messages[0],
            {
                "role": "user",
                "content": "Hello",
            },
        )

        self.assertEqual(
            brain.messages[1],
            {
                "role": "assistant",
                "content": "Hello, I am RUBI!",
            },
        )

    def test_provider_fallback(self):

        brain = Brain(
            providers=[
                MockProvider(fail=True),
                MockProvider(),
            ]
        )

        reply = "".join(
            brain.get_response("Hello")
        )

        self.assertEqual(
            reply,
            "Hello, I am RUBI!",
        )

        self.assertEqual(brain.current_provider, 1)

    def test_all_providers_fail(self):

        brain = Brain(
            providers=[
                MockProvider(fail=True),
                MockProvider(fail=True),
            ]
        )

        reply = "".join(
            brain.get_response("Hello")
        )

        self.assertEqual(
            reply,
            "All models failed.",
        )

        self.assertEqual(brain.messages, [])

    def test_interrupted_stream(self):

        fallback = MockProvider()

        brain = Brain(
            providers=[
                MockProvider(fail_after_text=True),
                fallback,
            ]
        )

        reply = "".join(
            brain.get_response("Hello")
        )

        self.assertEqual(
            reply,
            "Hello, \n[Response interrupted.]",
        )

        self.assertEqual(brain.messages, [])
        self.assertEqual(fallback.calls, 0)

    def test_empty_providers(self):

        with self.assertRaises(ValueError):
            Brain(providers=[])


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.DEBUG if DEBUG else logging.WARNING,
        format=(
            "%(levelname)s | "
            "%(name)s | "
            "%(message)s"
        ),
    )

    unittest.main(verbosity=2)
