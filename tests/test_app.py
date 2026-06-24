"""Tests for the app.py entry point and the backend factory (web, version 3)."""
from src.backend import build_client
from src.config import Config
from src.mock_backend import MockClient
from src.ollama_client import OllamaClient


def test_mock_flag_forces_mock():
    cfg = Config.from_env({"OLLAMA_MOCK": "1"})
    assert isinstance(build_client(cfg), MockClient)


def test_unreachable_server_falls_back_to_mock(monkeypatch):
    monkeypatch.setattr(OllamaClient, "ping", lambda self: False)
    cfg = Config.from_env({"OLLAMA_MOCK": "0"})
    assert isinstance(build_client(cfg, auto_fallback=True), MockClient)


def test_live_client_when_reachable(monkeypatch):
    monkeypatch.setattr(OllamaClient, "ping", lambda self: True)
    cfg = Config.from_env({"OLLAMA_MOCK": "0"})
    assert isinstance(build_client(cfg, auto_fallback=True), OllamaClient)


def test_smoke_runs_offline(monkeypatch, capsys):
    monkeypatch.setenv("OLLAMA_MOCK", "1")
    import app

    rc = app.smoke()
    out = capsys.readouterr().out
    assert rc == 0
    assert "Assistant:" in out
    assert "injection_flagged=False" in out


def test_main_smoke_entrypoint(monkeypatch):
    monkeypatch.setenv("OLLAMA_MOCK", "1")
    import app

    assert app.main(["--smoke"]) == 0


def test_describe_mentions_backend(monkeypatch):
    monkeypatch.setenv("OLLAMA_MOCK", "1")
    import app

    cfg = Config.from_env({"OLLAMA_MOCK": "1"})
    label = app._describe(cfg)
    assert "mock" in label


def test_serve_starts_and_stops_on_keyboardinterrupt(monkeypatch, capsys):
    """Drive the blocking serve() path: serve_forever is stubbed to raise
    KeyboardInterrupt so the function prints the banner, handles the interrupt,
    and closes the server cleanly — returning 0."""
    import app

    cfg = Config.from_env({"OLLAMA_MOCK": "1"})

    def fake_serve_forever(self):
        raise KeyboardInterrupt

    monkeypatch.setattr(
        "http.server.ThreadingHTTPServer.serve_forever", fake_serve_forever
    )
    rc = app.serve(cfg, port=0)
    out = capsys.readouterr().out
    assert rc == 0
    assert "serving on" in out
    assert "shutting down" in out
