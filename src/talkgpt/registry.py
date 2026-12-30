"""Maps provider names to factories.

Third-party packages can add providers without changing TalkGPT by declaring an
entry point in the group ``talkgpt.stt``, ``talkgpt.llm`` or ``talkgpt.tts``.
Each factory takes a ``Settings`` object and returns the matching interface.
"""

from importlib.metadata import entry_points
from typing import Any, Callable

from talkgpt.config import Settings
from talkgpt.errors import ConfigError

Factory = Callable[[Settings], Any]


def _whisper_stt(settings: Settings):
    from talkgpt.providers.whisper_stt import WhisperSpeechToText

    return WhisperSpeechToText(settings.stt_model, settings.language)


def _local_llm(settings: Settings):
    from talkgpt.providers.chat_server import ChatServerModel

    return ChatServerModel(settings.model, settings.base_url, settings.api_key)


def _system_tts(settings: Settings):
    from talkgpt.providers.system_tts import SystemSpeaker

    return SystemSpeaker(settings.speech_rate)


BUILTIN: dict[str, dict[str, Factory]] = {
    "stt": {"whisper": _whisper_stt},
    "llm": {"local": _local_llm},
    "tts": {"system": _system_tts},
}


def _plugins(kind: str):
    group = f"talkgpt.{kind}"
    found = entry_points()
    if hasattr(found, "select"):  # Python 3.10+
        return found.select(group=group)
    return found.get(group, [])


def create(kind: str, name: str, settings: Settings) -> Any:
    """Build the provider called ``name`` of the given kind."""
    if name in BUILTIN[kind]:
        return BUILTIN[kind][name](settings)
    plugins = {entry.name: entry for entry in _plugins(kind)}
    if name in plugins:
        return plugins[name].load()(settings)
    available = ", ".join(sorted({*BUILTIN[kind], *plugins}))
    raise ConfigError(f"Unknown {kind} provider {name!r}. Available: {available}")
