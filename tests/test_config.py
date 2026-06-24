"""Tests for configuration loading and .env parsing."""
from src.config import Config, load_env_file


def test_defaults():
    cfg = Config()
    assert cfg.base_url.endswith("/v1")
    assert cfg.model
    assert cfg.mock is False


def test_from_env_overrides():
    env = {
        "OLLAMA_MODEL": "llama3.2:1b",
        "OLLAMA_API_KEY": "secret-123",
        "OLLAMA_MOCK": "true",
        "OLLAMA_TEMPERATURE": "0.2",
    }
    cfg = Config.from_env(env)
    assert cfg.model == "llama3.2:1b"
    assert cfg.api_key == "secret-123"
    assert cfg.mock is True
    assert cfg.temperature == 0.2


def test_mock_flag_parsing():
    for truthy in ("1", "true", "YES", "on"):
        assert Config.from_env({"OLLAMA_MOCK": truthy}).mock is True
    for falsy in ("0", "false", "no", ""):
        assert Config.from_env({"OLLAMA_MOCK": falsy}).mock is False


def test_load_env_file(tmp_path):
    f = tmp_path / ".env"
    f.write_text(
        '# comment\nOLLAMA_MODEL="qwen2:0.5b"\nOLLAMA_API_KEY=abc\n\nBAD LINE\n',
        encoding="utf-8",
    )
    vals = load_env_file(f)
    assert vals["OLLAMA_MODEL"] == "qwen2:0.5b"
    assert vals["OLLAMA_API_KEY"] == "abc"
    assert "BAD LINE" not in vals


def test_load_env_file_missing(tmp_path):
    assert load_env_file(tmp_path / "nope.env") == {}
