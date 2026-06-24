"""Configuration loading for the local-LLM chat app.

Reads settings from environment variables and an optional ``.env`` file.
No third-party dependency (``python-dotenv``) is required — we parse ``.env``
ourselves so the project runs on a clean ``venv`` with only the stdlib.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

# Project root = parent of this file's directory (src/ -> project root)
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def load_env_file(path: Path | None = None) -> dict[str, str]:
    """Parse a simple ``KEY=value`` ``.env`` file into a dict.

    Lines that are blank or start with ``#`` are ignored. Surrounding quotes
    on the value are stripped. Returns an empty dict if the file is absent.
    """
    path = path or (PROJECT_ROOT / ".env")
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        val = val.strip().strip('"').strip("'")
        values[key.strip()] = val
    return values


@dataclass(frozen=True)
class Config:
    """Resolved runtime configuration.

    The OpenAI-compatible Ollama endpoint is used (``/v1/chat/completions``)
    so that every request carries an ``Authorization: Bearer <api_key>`` header
    — satisfying the assignment's "API-Key based calls" requirement. Locally
    Ollama ignores the key's value, but the same code works unchanged against
    Ollama Turbo / a remote gateway that *does* enforce the key.
    """

    base_url: str = "http://localhost:11434/v1"
    api_key: str = "ollama"
    model: str = "qwen2:0.5b"
    timeout: float = 60.0
    mock: bool = False
    temperature: float = 0.7
    system_prompt: str = (
        "You are a helpful, concise assistant running fully on the user's "
        "local machine via Ollama. Answer clearly."
    )

    @classmethod
    def from_env(cls, env: dict[str, str] | None = None) -> "Config":
        """Build a Config from os.environ overlaid with the .env file.

        Precedence: real environment variables win over ``.env`` entries.
        """
        merged = {**load_env_file(), **(env if env is not None else os.environ)}

        def get(key: str, default: str) -> str:
            return str(merged.get(key, default))

        return cls(
            base_url=get("OLLAMA_BASE_URL", cls.base_url),
            api_key=get("OLLAMA_API_KEY", cls.api_key),
            model=get("OLLAMA_MODEL", cls.model),
            timeout=float(get("OLLAMA_TIMEOUT", str(cls.timeout))),
            mock=get("OLLAMA_MOCK", "0").lower() in ("1", "true", "yes", "on"),
            temperature=float(get("OLLAMA_TEMPERATURE", str(cls.temperature))),
            system_prompt=get("OLLAMA_SYSTEM_PROMPT", cls.system_prompt),
        )
