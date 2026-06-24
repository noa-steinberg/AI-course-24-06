# 02 — Stdlib Python backend

**Intent:** the web transport surface, key-based, testable offline.

> Implement `src/server.py` with `http.server.ThreadingHTTPServer` (stdlib only).
> Provide a `make_handler(config)` factory and a `create_server(config, port)`
> returning the server (so tests can bind `port=0`). The handler must:
> serve static files from `web/` (`GET /` → `index.html`), and expose
> `POST /api/chat` accepting `{"messages":[...]}`. On `/api/chat`, rebuild a
> `ChatSession` from the posted messages (system prompt from config), run the
> injection guard on each user turn, call the shared `build_client()` engine, and
> return `{"content","tokens","injection_flagged", ...}` as JSON. The backend is
> the component that makes the **key-based Bearer call** to Ollama — the browser
> never sees the key. Handle errors as JSON with proper status codes (400 for a
> bad body, 404 for unknown routes, 502 if the backend itself errors), and guard
> against path traversal when serving static files.

**Result:** a dependency-free backend. `chat_once(config, client, messages)` is
factored out as a pure function so it is unit-testable without HTTP, and the
handler closes over a single client built once at startup (so Ollama is pinged
once, not per request).
