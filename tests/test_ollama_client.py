"""Tests for the OpenAI-compatible Ollama HTTP client.

Network is faked by monkeypatching ``urllib.request.urlopen`` so the tests run
fully offline and deterministically.
"""
import io
import json

import pytest

from src import ollama_client
from src.ollama_client import ChatResult, OllamaClient, OllamaError


class _FakeResponse(io.BytesIO):
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()
        return False


def _ok_body(content="Hello!", model="qwen2:0.5b"):
    return {
        "model": model,
        "choices": [{"message": {"role": "assistant", "content": content}}],
        "usage": {"prompt_tokens": 5, "completion_tokens": 3},
    }


def test_headers_carry_bearer_key():
    c = OllamaClient(api_key="my-key")
    h = c._headers()
    assert h["Authorization"] == "Bearer my-key"
    assert h["Content-Type"] == "application/json"


def test_chat_parses_response(monkeypatch):
    def fake_urlopen(req, timeout=None):
        # Assert the request really went to the chat-completions endpoint.
        assert req.full_url.endswith("/v1/chat/completions")
        assert req.get_header("Authorization") == "Bearer ollama"
        return _FakeResponse(json.dumps(_ok_body("Bonjour")).encode())

    monkeypatch.setattr(ollama_client.urllib.request, "urlopen", fake_urlopen)
    c = OllamaClient()
    res = c.chat([{"role": "user", "content": "hi"}])
    assert isinstance(res, ChatResult)
    assert res.content == "Bonjour"
    assert res.prompt_tokens == 5
    assert res.completion_tokens == 3
    assert res.total_tokens == 8


def test_chat_bad_shape_raises(monkeypatch):
    def fake_urlopen(req, timeout=None):
        return _FakeResponse(json.dumps({"unexpected": True}).encode())

    monkeypatch.setattr(ollama_client.urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(OllamaError):
        OllamaClient().chat([{"role": "user", "content": "hi"}])


def test_connection_refused_raises_ollamaerror(monkeypatch):
    def boom(req, timeout=None):
        raise ollama_client.urllib.error.URLError("refused")

    monkeypatch.setattr(ollama_client.urllib.request, "urlopen", boom)
    with pytest.raises(OllamaError):
        OllamaClient().chat([{"role": "user", "content": "hi"}])


def test_ping_false_when_unreachable(monkeypatch):
    def boom(req, timeout=None):
        raise OSError("no server")

    monkeypatch.setattr(ollama_client.urllib.request, "urlopen", boom)
    assert OllamaClient().ping() is False


def test_chat_stream_yields_tokens(monkeypatch):
    sse = (
        'data: {"choices":[{"delta":{"content":"Hel"}}]}\n'
        'data: {"choices":[{"delta":{"content":"lo"}}]}\n'
        "data: [DONE]\n"
    ).encode()

    def fake_urlopen(req, timeout=None):
        return _FakeResponse(sse)

    monkeypatch.setattr(ollama_client.urllib.request, "urlopen", fake_urlopen)
    tokens = list(OllamaClient().chat_stream([{"role": "user", "content": "hi"}]))
    assert "".join(tokens) == "Hello"
