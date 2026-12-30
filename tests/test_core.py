from types import SimpleNamespace

import pytest

from talkgpt import cli, registry
from talkgpt.config import Settings
from talkgpt.conversation import Conversation, Message
from talkgpt.errors import ConfigError
from talkgpt.providers.openai_llm import OpenAIChatModel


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
    with pytest.raises(ConfigError, match="openai"):
        registry.create("llm", "nope", Settings())


@pytest.mark.parametrize("effort", ["none", ""])
def test_openai_request_shape(effort):
    seen = {}

    def create(**kwargs):
        seen.update(kwargs)
        message = SimpleNamespace(content="hey")
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    model = OpenAIChatModel("m", effort, client=client)
    assert list(model.stream_reply([Message("user", "hi")])) == ["hey"]
    assert seen["messages"] == [{"role": "user", "content": "hi"}]
    assert seen.get("reasoning_effort", "") == effort


def test_missing_api_key_exits_cleanly(monkeypatch, capsys):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(cli, "_load_dotenv", lambda: None)
    assert cli.main(["--text"]) == 1
    assert "OPENAI_API_KEY" in capsys.readouterr().err
