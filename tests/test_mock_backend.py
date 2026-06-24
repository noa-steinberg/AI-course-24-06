"""Tests for the deterministic offline mock backend."""
from src.mock_backend import MockClient
from src.ollama_client import ChatResult


def test_mock_is_pingable():
    assert MockClient().ping() is True


def test_mock_returns_chatresult_with_tokens():
    c = MockClient()
    res = c.chat([{"role": "user", "content": "What is 2+2?"}])
    assert isinstance(res, ChatResult)
    assert res.content
    assert res.completion_tokens > 0
    assert res.prompt_tokens > 0


def test_mock_is_deterministic():
    msgs = [{"role": "user", "content": "Tell me a joke"}]
    a = MockClient().chat(msgs).content
    b = MockClient().chat(msgs).content
    assert a == b


def test_mock_greeting_branch():
    res = MockClient().chat([{"role": "user", "content": "Hello there"}])
    assert "Hello" in res.content


def test_mock_empty_user():
    res = MockClient().chat([{"role": "system", "content": "sys"}])
    assert res.content  # graceful default


def test_mock_stream_reconstructs_reply():
    msgs = [{"role": "user", "content": "Hi"}]
    streamed = "".join(MockClient().chat_stream(msgs)).strip()
    full = MockClient().chat(msgs).content
    assert streamed == full
