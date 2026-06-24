"""Factory that picks the real Ollama client or the offline mock.

Keeps the selection logic in one place so the GUI never has to care which
backend it is talking to.
"""
from __future__ import annotations

from .config import Config
from .mock_backend import MockClient
from .ollama_client import OllamaClient


def build_client(config: Config, auto_fallback: bool = True):
    """Return a chat client matching ``config``.

    * ``OLLAMA_MOCK=1`` → always the offline :class:`MockClient`.
    * otherwise a real :class:`OllamaClient`; if ``auto_fallback`` is set and
      the server does not answer ``ping()``, we transparently fall back to the
      mock so the app still launches (with a status note in the GUI).
    """
    if config.mock:
        return MockClient(model=f"mock:{config.model}")

    client = OllamaClient(
        base_url=config.base_url,
        api_key=config.api_key,
        model=config.model,
        timeout=config.timeout,
        temperature=config.temperature,
    )
    if auto_fallback and not client.ping():
        return MockClient(model=f"mock:{config.model}")
    return client
