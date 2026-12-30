"""Contract for native speech-to-speech models. EXPERIMENTAL, not implemented.

A realtime provider replaces the whole Listener -> LanguageModel -> Speaker
chain with one bidirectional audio session. Nothing in TalkGPT calls this yet;
see docs/roadmap.md. The interface may change before the first implementation.
"""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Optional

from talkgpt.providers.base import AudioClip


@dataclass(frozen=True)
class RealtimeEvent:
    type: str  # "audio", "transcript", "speech_started" or "turn_done"
    audio: Optional[AudioClip] = None
    text: Optional[str] = None


class RealtimeSession(ABC):
    @abstractmethod
    async def send_audio(self, chunk: AudioClip) -> None:
        """Stream microphone audio to the model."""

    @abstractmethod
    def events(self) -> AsyncIterator[RealtimeEvent]:
        """Yield audio and transcript events as they arrive."""

    @abstractmethod
    async def interrupt(self) -> None:
        """Cancel the response in progress."""

    @abstractmethod
    async def close(self) -> None:
        """End the session and release resources."""
