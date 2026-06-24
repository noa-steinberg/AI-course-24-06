"""Direct, API-key-based HTTP client for a locally running Ollama server.

Uses the **OpenAI-compatible** endpoint that Ollama exposes at
``/v1/chat/completions``. Every call sends an ``Authorization: Bearer <key>``
header (the assignment's hard requirement). Implemented with the standard
library only (``urllib``) — no ``requests``/``openai`` dependency — so it
installs and runs on a bare ``venv``.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Iterator


class OllamaError(RuntimeError):
    """Raised when the local Ollama server cannot be reached or errors out."""


@dataclass
class ChatResult:
    """A single assistant reply plus token accounting."""

    content: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    model: str = ""

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens


class OllamaClient:
    """Minimal OpenAI-compatible chat client for local Ollama."""

    def __init__(
        self,
        base_url: str = "http://localhost:11434/v1",
        api_key: str = "ollama",
        model: str = "qwen2:0.5b",
        timeout: float = 60.0,
        temperature: float = 0.7,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.temperature = temperature

    # -- internal helpers ---------------------------------------------------
    def _headers(self) -> dict[str, str]:
        # The Bearer token is the key-based auth the assignment requires.
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }

    def _post(self, path: str, payload: dict) -> urllib.request.addinfourl:
        url = f"{self.base_url}{path}"
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers=self._headers(), method="POST")
        try:
            return urllib.request.urlopen(req, timeout=self.timeout)
        except urllib.error.URLError as exc:  # connection refused, DNS, etc.
            raise OllamaError(
                f"Could not reach Ollama at {url}: {exc}. "
                "Is `ollama serve` running? Or set OLLAMA_MOCK=1 to run offline."
            ) from exc

    # -- public API ---------------------------------------------------------
    def ping(self) -> bool:
        """Return True if the local Ollama server answers, else False."""
        # /v1/models is the OpenAI-compatible listing endpoint.
        url = f"{self.base_url}/models"
        req = urllib.request.Request(url, headers=self._headers(), method="GET")
        try:
            with urllib.request.urlopen(req, timeout=min(self.timeout, 5)) as resp:
                return resp.status == 200
        except Exception:
            return False

    def chat(self, messages: list[dict]) -> ChatResult:
        """Send the conversation and return the assistant's reply.

        ``messages`` is a list of ``{"role": ..., "content": ...}`` dicts in
        OpenAI format.
        """
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "temperature": self.temperature,
        }
        with self._post("/chat/completions", payload) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        try:
            content = body["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as exc:
            raise OllamaError(f"Unexpected response shape from Ollama: {body}") from exc
        usage = body.get("usage", {}) or {}
        return ChatResult(
            content=content,
            prompt_tokens=int(usage.get("prompt_tokens", 0)),
            completion_tokens=int(usage.get("completion_tokens", 0)),
            model=body.get("model", self.model),
        )

    def chat_stream(self, messages: list[dict]) -> Iterator[str]:
        """Yield assistant tokens as they arrive (Server-Sent Events)."""
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": True,
            "temperature": self.temperature,
        }
        with self._post("/chat/completions", payload) as resp:
            for raw in resp:
                line = raw.decode("utf-8").strip()
                if not line or not line.startswith("data:"):
                    continue
                data = line[len("data:"):].strip()
                if data == "[DONE]":
                    break
                try:
                    chunk = json.loads(data)
                    delta = chunk["choices"][0]["delta"].get("content", "")
                except (KeyError, IndexError, json.JSONDecodeError):
                    continue
                if delta:
                    yield delta
