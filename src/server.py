"""Minimal stdlib HTTP server — the Python backend for the web GUI (version 3).

Design goals
------------
* **Standard library only** (``http.server`` / ``ThreadingHTTPServer``). No
  Flask/FastAPI, so it installs and runs on a bare ``venv`` even on Python 3.14
  (where third-party web-framework wheels may not exist yet).
* The backend is the component that holds the **API key** and makes the genuine
  ``Authorization: Bearer <key>`` call to Ollama. **The browser never sees the
  key** — it only ever talks to this local backend over ``/api/chat``.
* The same UI-agnostic core engine as v1/v2 is reused server-side: a
  :class:`~src.chat_session.ChatSession` is rebuilt from the posted messages
  (system prompt injected from config), the injection guard (``safety``) is
  applied, and ``build_client()`` returns the live :class:`OllamaClient` or the
  offline :class:`MockClient`.

Endpoints
---------
``GET  /``           → ``web/index.html``
``GET  /<static>``   → files under ``web/`` (css, js, png …)
``POST /api/chat``   → ``{"messages":[...]}`` → ``{"content","tokens",
                       "injection_flagged","model","backend"}``

The factory functions ``make_handler(config)`` and ``create_server(config,
port)`` let tests start the server on an ephemeral port (``port=0``).
"""
from __future__ import annotations

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .backend import build_client
from .chat_session import ChatSession
from .config import Config
from .mock_backend import MockClient

# Static assets live in ``<project_root>/web``.
WEB_ROOT = Path(__file__).resolve().parent.parent / "web"

# Conservative content-type table for the few asset kinds we ship.
_CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".png": "image/png",
    ".svg": "image/svg+xml",
    ".ico": "image/x-icon",
}


def chat_once(config: Config, client, messages: list[dict]) -> dict:
    """Run one chat turn through the shared core engine. Pure & testable.

    ``messages`` is the browser-supplied OpenAI-style history (user/assistant
    turns, *no* system prompt — the backend owns that). We rebuild a
    :class:`ChatSession` so the system prompt is injected first and every user
    turn is screened by the injection guard. Returns a JSON-ready dict.
    """
    session = ChatSession(system_prompt=config.system_prompt)
    injection_flagged = False
    for msg in messages:
        role = msg.get("role")
        content = msg.get("content", "")
        if role == "user":
            clean = session.add_user(content)
            injection_flagged = injection_flagged or (not clean)
        elif role == "assistant":
            session.add_assistant(content)
        # system / unknown roles from the client are ignored — the backend's
        # own system prompt is authoritative (a small injection-hardening step).

    result = client.chat(session.to_messages())
    return {
        "content": result.content,
        "tokens": result.total_tokens,
        "prompt_tokens": result.prompt_tokens,
        "completion_tokens": result.completion_tokens,
        "model": result.model,
        "backend": "mock" if isinstance(client, MockClient) else "live",
        "injection_flagged": injection_flagged,
    }


def make_handler(config: Config):
    """Build a request-handler class bound to ``config`` (and one shared client).

    The client is built **once** (so we ping Ollama only at startup, not per
    request) and closed over by the handler class.
    """
    client = build_client(config)
    backend_kind = "mock" if isinstance(client, MockClient) else "live"

    class ChatHandler(BaseHTTPRequestHandler):
        server_version = "noastein-ex07-web/1.0"

        # -- helpers --------------------------------------------------------
        def _send_json(self, status: int, payload: dict) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _send_bytes(self, status: int, body: bytes, content_type: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _serve_static(self, url_path: str) -> None:
            # Map "/" to index.html; strip query string and leading slash.
            rel = url_path.split("?", 1)[0].lstrip("/") or "index.html"
            target = (WEB_ROOT / rel).resolve()
            # Path-traversal guard: the resolved path must stay under WEB_ROOT.
            if WEB_ROOT not in target.parents and target != WEB_ROOT:
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "forbidden"})
                return
            if not target.is_file():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": f"not found: {rel}"})
                return
            content_type = _CONTENT_TYPES.get(target.suffix.lower(), "application/octet-stream")
            self._send_bytes(HTTPStatus.OK, target.read_bytes(), content_type)

        # -- routes ---------------------------------------------------------
        def do_GET(self) -> None:  # noqa: N802  (http.server naming)
            if self.path.split("?", 1)[0] == "/api/health":
                self._send_json(HTTPStatus.OK, {"status": "ok", "backend": backend_kind,
                                                "model": config.model})
                return
            self._serve_static(self.path)

        def do_POST(self) -> None:  # noqa: N802
            if self.path.split("?", 1)[0] != "/api/chat":
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "unknown endpoint"})
                return

            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length) if length else b""
            try:
                data = json.loads(raw.decode("utf-8")) if raw else {}
            except (json.JSONDecodeError, UnicodeDecodeError):
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "invalid JSON body"})
                return

            messages = data.get("messages")
            if not isinstance(messages, list) or not messages:
                self._send_json(
                    HTTPStatus.BAD_REQUEST,
                    {"error": "body must be {'messages': [ ... ]} with >=1 message"},
                )
                return

            try:
                payload = chat_once(config, client, messages)
            except Exception as exc:  # never leak a stack trace to the browser
                self._send_json(HTTPStatus.BAD_GATEWAY, {"error": f"backend error: {exc}"})
                return
            self._send_json(HTTPStatus.OK, payload)

        # Quieter logging (the default prints every request to stderr).
        def log_message(self, fmt: str, *args) -> None:  # noqa: A003
            return

    return ChatHandler


def create_server(config: Config, port: int = 8000):
    """Return a ``ThreadingHTTPServer`` serving the app (not yet started).

    Pass ``port=0`` to bind an ephemeral port (tests read it from
    ``server.server_address[1]``).
    """
    handler = make_handler(config)
    return ThreadingHTTPServer(("127.0.0.1", port), handler)
