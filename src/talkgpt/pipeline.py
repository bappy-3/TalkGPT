"""The turn loop. It depends only on the interfaces in ``providers.base``."""

from typing import Callable, Optional

from talkgpt.conversation import Conversation
from talkgpt.errors import EndOfInput, ProviderError
from talkgpt.providers.base import LanguageModel, Listener, Speaker

EXIT_PHRASES = frozenset({"exit", "quit", "stop", "goodbye", "good bye"})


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
        """Generate, speak and remember the reply to one user utterance."""
        messages = self._conversation.messages_with(user_text)
        reply = "".join(self._model.stream_reply(messages)).strip()
        if not reply:
            self._log("The model returned an empty reply.")
            return None
        self._log(f"AI: {reply}")
        self._conversation.add_turn(user_text, reply)
        self._speaker.speak(reply)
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
                elif text.strip().lower().rstrip(".!") in EXIT_PHRASES:
                    return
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
