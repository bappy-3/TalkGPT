"""Short-term conversation memory."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Message:
    role: str  # "system", "user" or "assistant"
    content: str


class Conversation:
    """Keeps the system prompt plus the most recent ``max_turns`` exchanges."""

    def __init__(self, system_prompt: str, max_turns: int = 10) -> None:
        self._system = Message("system", system_prompt)
        self._max_turns = max(max_turns, 0)
        self._history: list[Message] = []

    def messages_with(self, user_text: str) -> list[Message]:
        """Messages to send for a new user turn, without recording it yet."""
        return [self._system, *self._history, Message("user", user_text)]

    def add_turn(self, user_text: str, reply: str) -> None:
        """Record a completed exchange and drop the oldest ones over the limit."""
        self._history += [Message("user", user_text), Message("assistant", reply)]
        excess = len(self._history) - 2 * self._max_turns
        if excess > 0:
            del self._history[:excess]

    def clear(self) -> None:
        self._history.clear()
