"""Offline text-to-speech using the operating system's voices."""

from talkgpt.errors import ConfigError
from talkgpt.providers.base import Speaker


class SystemSpeaker(Speaker):
    def __init__(self, rate: int) -> None:
        try:
            import pyttsx3
        except ImportError as error:
            from talkgpt.providers.voice import INSTALL_HINT

            raise ConfigError(INSTALL_HINT) from error
        try:
            self._engine = pyttsx3.init()
        except (OSError, RuntimeError) as error:  # e.g. eSpeak missing on Linux
            raise ConfigError(f"Cannot start text-to-speech: {error}") from error
        self._engine.setProperty("rate", rate)

    def speak(self, text: str) -> None:
        self._engine.say(text)
        self._engine.runAndWait()

    def stop(self) -> None:
        self._engine.stop()
