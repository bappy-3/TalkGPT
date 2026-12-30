import pytest

from talkgpt.conversation import Conversation
from talkgpt.errors import EndOfInput, ProviderError
from talkgpt.pipeline import VoiceAssistant
from talkgpt.providers.base import AudioClip, LanguageModel, Listener, Speaker
from talkgpt.providers.voice import VoiceListener


class ScriptedListener(Listener):
    def __init__(self, *utterances):
        self.utterances = list(utterances)

    def listen(self):
        if not self.utterances:
            raise EndOfInput
        return self.utterances.pop(0)


class FakeModel(LanguageModel):
    def __init__(self, *replies):
        self.replies = list(replies)
        self.requests = []

    def stream_reply(self, messages):
        self.requests.append([m.content for m in messages])
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        yield from reply


class RecordingSpeaker(Speaker):
    def __init__(self):
        self.spoken = []

    def speak(self, text):
        self.spoken.append(text)


def assistant(listener, model, speaker):
    return VoiceAssistant(listener, model, speaker, Conversation("sys"), log=lambda _: None)


def test_joins_chunks_and_remembers_turns():
    model, speaker = FakeModel(["Hel", "lo"], ["Bye"]), RecordingSpeaker()
    assistant(ScriptedListener("hi", None, "again"), model, speaker).run()
    assert speaker.spoken == ["Hello", "Bye"]
    assert model.requests[1] == ["sys", "hi", "Hello", "again"]


def test_speaks_each_sentence_and_remembers_the_whole_reply():
    model, speaker = FakeModel(["One. Tw", "o."], ["ok"]), RecordingSpeaker()
    assistant(ScriptedListener("a", "b"), model, speaker).run()
    assert speaker.spoken == ["One.", "Two.", "ok"]
    assert model.requests[1] == ["sys", "a", "One. Two.", "b"]


def test_exit_phrase_stops_without_calling_model():
    model = FakeModel()
    assistant(ScriptedListener("Goodbye.", "hi"), model, RecordingSpeaker()).run()
    assert model.requests == []


@pytest.mark.parametrize("phrase", ["reset", "Start over.", "New conversation!"])
def test_reset_phrase_clears_history(phrase):
    model = FakeModel(["1"], ["2"])
    assistant(ScriptedListener("a", phrase, "b"), model, RecordingSpeaker()).run()
    assert model.requests[1] == ["sys", "b"]


def test_once_handles_a_single_utterance():
    speaker = RecordingSpeaker()
    assistant(ScriptedListener("a", "b"), FakeModel(["1"]), speaker).run(once=True)
    assert speaker.spoken == ["1"]


def test_failed_turn_is_not_remembered():
    model = FakeModel(ProviderError("down"), ["ok"])
    assistant(ScriptedListener("first", "second"), model, RecordingSpeaker()).run()
    assert model.requests[1] == ["sys", "second"]


def test_once_propagates_provider_errors():
    model = FakeModel(ProviderError("down"))
    with pytest.raises(ProviderError):
        assistant(ScriptedListener("a"), model, RecordingSpeaker()).run(once=True)


def test_voice_listener_skips_recognition_on_silence():
    class Silent:
        def record(self):
            return None

    assert VoiceListener(Silent(), stt=None).listen() is None


def test_voice_listener_transcribes_audio():
    class Source:
        def record(self):
            return AudioClip(b"\0\0", 16000, 2)

    class Stt:
        def transcribe(self, audio):
            return "hello"

    assert VoiceListener(Source(), Stt()).listen() == "hello"
