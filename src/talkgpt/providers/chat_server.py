"""Replies from an open model served on your machine or network.

Works with any server that offers a ``/chat/completions`` endpoint, such as
Ollama, llama.cpp, vLLM or LocalAI.
"""

import http.client
import json
import urllib.error
import urllib.request
from collections.abc import Iterator, Sequence

from talkgpt.conversation import Message
from talkgpt.errors import ProviderError
from talkgpt.providers.base import LanguageModel


class ChatServerModel(LanguageModel):
    def __init__(self, model: str, base_url: str, api_key: str = "", timeout: float = 120) -> None:
        self._model = model
        self._url = f"{base_url.rstrip('/')}/chat/completions"
        self._api_key = api_key
        self._timeout = timeout

    def stream_reply(self, messages: Sequence[Message]) -> Iterator[str]:
        body = {
            "model": self._model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "stream": True,
        }
        headers = {"Content-Type": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        request = urllib.request.Request(self._url, json.dumps(body).encode(), headers)
        try:
            with urllib.request.urlopen(request, timeout=self._timeout) as response:
                yield from _read_events(response)
        except urllib.error.HTTPError as error:
            detail = error.read().decode(errors="replace")[:300]
            raise ProviderError(f"Model server returned {error.code}: {detail}") from error
        except (OSError, http.client.HTTPException) as error:
            raise ProviderError(
                f"Cannot reach the model server at {self._url}. Is it running? ({error})"
            ) from error
        except (ValueError, KeyError, IndexError, TypeError) as error:
            raise ProviderError("The model server sent an unexpected response") from error


def _read_events(lines) -> Iterator[str]:
    """Yield the text in a server-sent event stream of chat completion chunks."""
    finished = False
    for line in lines:
        if not line.startswith(b"data:"):
            continue
        data = line[len(b"data:") :].strip()
        if data == b"[DONE]":
            return
        choices = json.loads(data)["choices"]
        if not choices:  # e.g. a usage report
            continue
        content = choices[0].get("delta", {}).get("content")
        if content:
            yield content
        finished = finished or bool(choices[0].get("finish_reason"))
    if not finished:
        raise ProviderError("The model server sent an unexpected response: incomplete stream")
