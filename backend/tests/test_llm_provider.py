from config import openrouter_key, MODELS
from llm.openai_compatible import OpenAICompatibleProvider


def main():
    provider = OpenAICompatibleProvider(
        model=MODELS[0],
        base_url="https://openrouter.ai/api/v1",
        api_key=openrouter_key,
        include_usage=True,
    )

    for chunk in provider.stream([
        {"role": "user", "content": "Hello JARVIS!"}
    ]):
        print(chunk.text, end="", flush=True)

    print()


if __name__ == "__main__":
    main()
