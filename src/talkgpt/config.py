"""Settings, read from environment variables."""

import os
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Optional

from talkgpt.errors import ConfigError

DEFAULT_SYSTEM_PROMPT = (
    "You are TalkGPT, a voice assistant. Your replies are read aloud, so answer "
    "in short, natural sentences without markdown, lists or code blocks."
)


@dataclass(frozen=True)
class Settings:
    stt: str = "whisper"
    llm: str = "local"
    tts: str = "system"
    model: str = "llama3.2"
    base_url: str = "http://localhost:11434/v1"
    api_key: str = ""
    stt_model: str = "base"
    system_prompt: str = DEFAULT_SYSTEM_PROMPT
    language: str = "en-US"
    speech_rate: int = 180
    max_history_turns: int = 10
    listen_timeout: float = 10.0
    phrase_time_limit: float = 30.0

    @classmethod
    def from_env(cls, env: Optional[Mapping[str, str]] = None) -> "Settings":
        env = os.environ if env is None else env
        values = {}
        for name, field in cls.__dataclass_fields__.items():
            key = f"TALKGPT_{name.upper()}"
            if key not in env:
                continue
            try:
                values[name] = field.type(env[key])
            except ValueError as error:
                raise ConfigError(f"{key} must be a number, got {env[key]!r}") from error
        return cls(**values)
