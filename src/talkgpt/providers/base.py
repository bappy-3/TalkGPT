"""Interfaces that every provider implements.

The pipeline is ``Listener -> LanguageModel -> Speaker``. A voice listener is
composed from an ``AudioSource`` and a ``SpeechToText`` engine, so capture and
recognition can be replaced independently.
"""

from abc import ABC, abstractmethod
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from typing import Optional

from talkgpt.conversation import Message


@dataclass(frozen=True)
class AudioClip:
    """Mono PCM audio."""

    data: bytes
    sample_rate: int
    sample_width: int  # bytes per sample


class AudioSource(ABC):
    @abstractmethod
    def record(self) -> Optional[AudioClip]:
        """Capture one utterance, or return None if nobody spoke."""


class SpeechToText(ABC):
    @abstractmethod
    def transcribe(self, audio: AudioClip) -> Optional[str]:
        """Return the spoken text, or None if it was unintelligible."""


class Listener(ABC):
    @abstractmethod
    def listen(self) -> Optional[str]:
        """Return the next utterance, or None if nothing usable was heard.

        Raise ``EndOfInput`` when the input is exhausted.
        """


class LanguageModel(ABC):
    @abstractmethod
    def stream_reply(self, messages: Sequence[Message]) -> Iterator[str]:
        """Yield the reply in one or more text chunks."""


class Speaker(ABC):
    @abstractmethod
    def speak(self, text: str) -> None:
        """Say the text and return once playback has finished."""

    def stop(self) -> None:  # noqa: B027 - optional, not abstract
        """Interrupt playback. Used for barge-in; optional for providers."""
