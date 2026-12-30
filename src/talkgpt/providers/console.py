"""Keyboard and screen stand-ins, so TalkGPT runs without audio hardware."""

from typing import Optional

from talkgpt.errors import EndOfInput
from talkgpt.providers.base import Listener, Speaker


class ConsoleListener(Listener):
    def listen(self) -> Optional[str]:
        try:
            text = input("You: ").strip()
        except EOFError as error:
            raise EndOfInput from error
        return text or None


class SilentSpeaker(Speaker):
    """The pipeline already prints every reply, so there is nothing to do."""

    def speak(self, text: str) -> None:
        pass
