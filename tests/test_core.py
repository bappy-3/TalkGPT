import io
import json
import urllib.error
import urllib.request

import pytest

from talkgpt import cli, registry
from talkgpt.config import Settings
from talkgpt.conversation import Conversation, Message
from talkgpt.errors import ConfigError, ProviderError
from talkgpt.providers.chat_server import ChatServerModel


def test_settings_from_env_converts_types():
    settings = Settings.from_env({"TALKGPT_SPEECH_RATE": "150", "TALKGPT_MODEL": "m"})
    assert (settings.speech_rate, settings.model) == (150, "m")


def test_settings_rejects_bad_number():
    with pytest.raises(ConfigError, match="TALKGPT_SPEECH_RATE"):
        Settings.from_env({"TALKGPT_SPEECH_RATE": "fast"})


@pytest.mark.parametrize("limit, expected", [(0, 2), (1, 4), (5, 6)])
def test_history_is_trimmed(limit, expected):
    conversation = Conversation("sys", max_turns=limit)
    conversation.add_turn("a", "b")
    conversation.add_turn("c", "d")
    assert len(conversation.messages_with("e")) == expected


def test_unknown_provider_lists_available_ones():
    with pytest.raises(ConfigError, match="local"):
        registry.create("llm", "nope", Settings())


@pytest.mark.parametrize("api_key", ["", "secret"])
def test_chat_server_request_and_reply(monkeypatch, api_key):
    seen = []

    def urlopen(request, timeout):
        seen.append(request)
        return io.BytesIO(
            b'data: {"choices": [{"delta": {"role": "assistant"}}]}\n\n'
            b'data: {"choices": [{"delta": {"content": "he"}}]}\n\n'
            b'data: {"choices": [{"delta": {"content": "y"}, "finish_reason": "stop"}]}\n\n'
            b'data: {"choices": []}\n\n'
            b"data: [DONE]\n\n"
        )

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    model = ChatServerModel("m", "http://host/v1/", api_key)
    assert list(model.stream_reply([Message("user", "hi")])) == ["he", "y"]
    assert seen[0].full_url == "http://host/v1/chat/completions"
    assert json.loads(seen[0].data)["messages"] == [{"role": "user", "content": "hi"}]
    assert seen[0].get_header("Authorization") == (f"Bearer {api_key}" if api_key else None)


@pytest.mark.parametrize(
    "outcome, message",
    [
        (urllib.error.URLError("refused"), "Is it running"),
        (urllib.error.HTTPError("u", 404, "", {}, io.BytesIO(b"no model")), "404: no model"),
        (b"not an event stream", "unexpected response"),
        (b"data: not json\n", "unexpected response"),
        (b'data: {"choices": [{"delta": {"content": "cut"}}]}\n', "incomplete stream"),
    ],
)
def test_chat_server_errors(monkeypatch, outcome, message):
    def urlopen(request, timeout):
        if isinstance(outcome, Exception):
            raise outcome
        return io.BytesIO(outcome)

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    with pytest.raises(ProviderError, match=message):
        list(ChatServerModel("m", "http://host/v1").stream_reply([]))


def test_setup_errors_exit_cleanly(monkeypatch, capsys):
    monkeypatch.setenv("TALKGPT_LLM", "nope")
    monkeypatch.setattr(cli, "_load_dotenv", lambda: None)
    assert cli.main(["--text"]) == 1
    assert "Unknown llm provider" in capsys.readouterr().err
