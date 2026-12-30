"""Offline speech recognition with Whisper, through faster-whisper."""

import io
import wave
from typing import Optional

from talkgpt.errors import ConfigError, ProviderError
from talkgpt.providers.base import AudioClip, SpeechToText
from talkgpt.providers.voice import INSTALL_HINT


class WhisperSpeechToText(SpeechToText):
    def __init__(self, model_size: str, language: str) -> None:
        try:
            from faster_whisper import WhisperModel
        except ImportError as error:
            raise ConfigError(INSTALL_HINT) from error
        print(f"Loading Whisper '{model_size}' (downloaded on first use)...")
        try:
            self._model = WhisperModel(model_size, compute_type="int8")
        except Exception as error:  # download and backend errors have no common base
            raise ConfigError(f"Cannot load the speech model: {error}") from error
        self._language = language.split("-")[0].lower()  # "en-US" -> "en"

    def transcribe(self, audio: AudioClip) -> Optional[str]:
        wav = io.BytesIO()
        with wave.open(wav, "wb") as writer:
            writer.setnchannels(1)
            writer.setsampwidth(audio.sample_width)
            writer.setframerate(audio.sample_rate)
            writer.writeframes(audio.data)
        wav.seek(0)
        try:
            segments, _ = self._model.transcribe(wav, language=self._language, vad_filter=True)
            text = " ".join(segment.text.strip() for segment in segments).strip()
        except (RuntimeError, ValueError) as error:
            raise ProviderError(f"Speech recognition failed: {error}") from error
        return text or None
