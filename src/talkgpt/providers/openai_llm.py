"""Replies from OpenAI, or any server with a compatible Chat Completions API."""

from collections.abc import Iterator, Sequence

from talkgpt.conversation import Message
from talkgpt.errors import ConfigError, ProviderError
from talkgpt.providers.base import LanguageModel


class OpenAIChatModel(LanguageModel):
    def __init__(self, model: str, reasoning_effort: str = "", client=None) -> None:
        import openai

        self._api_error = openai.OpenAIError
        if client is None:
            try:
                client = openai.OpenAI()  # reads OPENAI_API_KEY and OPENAI_BASE_URL
            except openai.OpenAIError as error:
                raise ConfigError("Set OPENAI_API_KEY in your environment or .env") from error
        self._client = client
        self._model = model
        self._reasoning_effort = reasoning_effort

    def stream_reply(self, messages: Sequence[Message]) -> Iterator[str]:
        request = {
            "model": self._model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
        }
        if self._reasoning_effort:
            request["reasoning_effort"] = self._reasoning_effort
        try:
            response = self._client.chat.completions.create(**request)
        except self._api_error as error:
            raise ProviderError(f"Language model request failed: {error}") from error
        yield response.choices[0].message.content or ""
