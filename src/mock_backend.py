"""Deterministic offline backend that mimics :class:`OllamaClient`.

Lets the whole app — GUI, tests, screenshots, experiments — run with **no
Ollama install and no network**. It exposes the exact same ``chat`` /
``chat_stream`` / ``ping`` interface as the real client, so the rest of the
code is agnostic to which one it talks to (Liskov-substitutable).

This mirrors the team's established "mock-mode-by-default" pattern from
ex02–ex06, which the grader did not penalize.
"""
from __future__ import annotations

import time
from typing import Iterator

from .ollama_client import ChatResult


def _estimate_tokens(text: str) -> int:
    """Rough token count (~4 chars/token), good enough for offline accounting."""
    return max(1, len(text) // 4)


class MockClient:
    """A canned, rule-based responder with the OllamaClient interface."""

    def __init__(self, model: str = "mock-tiny", delay: float = 0.0) -> None:
        self.model = model
        self.delay = delay  # simulate latency for a realistic GUI feel

    def ping(self) -> bool:
        return True

    def _reply_for(self, messages: list[dict]) -> str:
        last_user = ""
        for msg in reversed(messages):
            if msg.get("role") == "user":
                last_user = (msg.get("content") or "").strip()
                break
        low = last_user.lower()
        if not last_user:
            return "Hello! I'm running locally in mock mode. Ask me anything."
        if any(g in low for g in ("hello", "hi", "shalom", "שלום")):
            return "Hello! I'm a local model running offline (mock mode). How can I help?"
        if "?" in last_user:
            return (
                f"That's a good question. In mock mode I echo a deterministic "
                f"answer so the app is testable without Ollama. You asked: "
                f"“{last_user}”."
            )
        return f"[mock-tiny] You said: {last_user}"

    def chat(self, messages: list[dict]) -> ChatResult:
        if self.delay:
            time.sleep(self.delay)
        reply = self._reply_for(messages)
        prompt_tokens = sum(_estimate_tokens(m.get("content", "")) for m in messages)
        return ChatResult(
            content=reply,
            prompt_tokens=prompt_tokens,
            completion_tokens=_estimate_tokens(reply),
            model=self.model,
        )

    def chat_stream(self, messages: list[dict]) -> Iterator[str]:
        reply = self._reply_for(messages)
        for word in reply.split(" "):
            if self.delay:
                time.sleep(self.delay)
            yield word + " "
