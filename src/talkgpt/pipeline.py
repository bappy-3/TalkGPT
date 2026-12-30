"""The turn loop. It depends only on the interfaces in ``providers.base``."""

from collections.abc import Iterable, Iterator
from typing import Callable, Optional

from talkgpt.conversation import Conversation
from talkgpt.errors import EndOfInput, ProviderError
from talkgpt.providers.base import LanguageModel, Listener, Speaker
from talkgpt.sentences import split_sentences

EXIT_PHRASES = frozenset({"exit", "quit", "stop", "goodbye", "good bye"})
RESET_PHRASES = frozenset({"reset", "new conversation", "start over"})


def _collect(chunks: Iterable[str], into: list[str]) -> Iterator[str]:
    for chunk in chunks:
        into.append(chunk)
        yield chunk


class VoiceAssistant:
    def __init__(
        self,
        listener: Listener,
        model: LanguageModel,
        speaker: Speaker,
        conversation: Conversation,
        log: Callable[[str], None] = print,
    ) -> None:
        self._listener = listener
        self._model = model
        self._speaker = speaker
        self._conversation = conversation
        self._log = log

    def respond(self, user_text: str) -> Optional[str]:
        """Answer one utterance, speaking each sentence as soon as it is complete.

        The exchange is remembered only if the whole reply arrives.
        """
        messages = self._conversation.messages_with(user_text)
        chunks: list[str] = []
        prefix = "AI: "
        for sentence in split_sentences(_collect(self._model.stream_reply(messages), chunks)):
            self._log(prefix + sentence)
            prefix = "    "
            self._speaker.speak(sentence)
        reply = "".join(chunks).strip()
        if not reply:
            self._log("The model returned an empty reply.")
            return None
        self._conversation.add_turn(user_text, reply)
        return reply

    def run(self, once: bool = False) -> None:
        """Converse until an exit phrase or end of input.

        Provider errors are reported and the loop continues, except with ``once``.
        """
        while True:
            try:
                text = self._listener.listen()
                if text is None:
                    self._log("Sorry, I didn't catch that.")
                else:
                    command = text.strip().lower().rstrip(".!")
                    if command in EXIT_PHRASES:
                        return
                    if command in RESET_PHRASES:
                        self._conversation.clear()
                        self._log("Conversation cleared.")
                    else:
                        self.respond(text)
            except EndOfInput:
                return
            except ProviderError as error:
                if once:
                    raise
                self._log(f"Error: {error}")
            if once:
                return
