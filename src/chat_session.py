"""Conversation state: the message history shared between GUI and client."""
from __future__ import annotations

from dataclasses import dataclass, field

from .safety import is_suspicious


@dataclass
class ChatSession:
    """Holds the running conversation in OpenAI message format.

    The system prompt is stored separately and always re-emitted first, so user
    text can never *replace* it (a small, deliberate injection-hardening step).
    """

    system_prompt: str
    max_turns: int = 50  # trim old turns to bound the local context window
    _history: list[dict] = field(default_factory=list)
    flagged: list[str] = field(default_factory=list)

    def add_user(self, text: str) -> bool:
        """Append a user message. Returns False if it looks like an injection.

        The message is still added (we don't silently drop user input), but the
        caller/GUI can surface a warning. Detection is recorded in ``flagged``.
        """
        clean = True
        if is_suspicious(text):
            self.flagged.append(text)
            clean = False
        self._history.append({"role": "user", "content": text})
        self._trim()
        return clean

    def add_assistant(self, text: str) -> None:
        self._history.append({"role": "assistant", "content": text})
        self._trim()

    def to_messages(self) -> list[dict]:
        """Full message list to send to the model (system prompt first)."""
        return [{"role": "system", "content": self.system_prompt}, *self._history]

    @property
    def history(self) -> list[dict]:
        return list(self._history)

    def reset(self) -> None:
        self._history.clear()
        self.flagged.clear()

    def _trim(self) -> None:
        # Keep only the most recent ``max_turns`` messages (system prompt is
        # added separately and never trimmed).
        if len(self._history) > self.max_turns:
            self._history = self._history[-self.max_turns:]
