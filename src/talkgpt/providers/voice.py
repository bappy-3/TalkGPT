"""Microphone capture and Google Web Speech recognition."""

from typing import Optional

from talkgpt.errors import ConfigError, ProviderError
from talkgpt.providers.base import AudioClip, AudioSource, Listener, SpeechToText

INSTALL_HINT = 'Voice support is not installed. Run: pip install -e ".[voice]"'


def _speech_recognition():
    try:
        import speech_recognition
    except ImportError as error:
        raise ConfigError(INSTALL_HINT) from error
    return speech_recognition


class MicrophoneSource(AudioSource):
    def __init__(self, listen_timeout: float, phrase_time_limit: float) -> None:
        self._sr = _speech_recognition()
        self._recognizer = self._sr.Recognizer()
        self._listen_timeout = listen_timeout
        self._phrase_time_limit = phrase_time_limit
        self._calibrated = False
        try:
            self._microphone = self._sr.Microphone()
        except (AttributeError, OSError) as error:  # no PyAudio, or no input device
            raise ConfigError(f"Cannot open the microphone: {error}") from error

    def record(self) -> Optional[AudioClip]:
        with self._microphone as source:
            if not self._calibrated:
                self._recognizer.adjust_for_ambient_noise(source, duration=0.5)
                self._calibrated = True
            print("Listening...")
            try:
                audio = self._recognizer.listen(
                    source,
                    timeout=self._listen_timeout,
                    phrase_time_limit=self._phrase_time_limit,
                )
            except self._sr.WaitTimeoutError:
                return None
        return AudioClip(audio.frame_data, audio.sample_rate, audio.sample_width)


class GoogleSpeechToText(SpeechToText):
    """Uses the free Google Web Speech endpoint. Suitable for development only."""

    def __init__(self, language: str) -> None:
        self._sr = _speech_recognition()
        self._recognizer = self._sr.Recognizer()
        self._language = language

    def transcribe(self, audio: AudioClip) -> Optional[str]:
        data = self._sr.AudioData(audio.data, audio.sample_rate, audio.sample_width)
        try:
            return self._recognizer.recognize_google(data, language=self._language)
        except self._sr.UnknownValueError:
            return None
        except self._sr.RequestError as error:
            raise ProviderError(f"Speech recognition failed: {error}") from error


class VoiceListener(Listener):
    def __init__(self, source: AudioSource, stt: SpeechToText) -> None:
        self._source = source
        self._stt = stt

    def listen(self) -> Optional[str]:
        audio = self._source.record()
        if audio is None:
            return None
        text = self._stt.transcribe(audio)
        if text:
            print(f"You: {text}")
        return text
