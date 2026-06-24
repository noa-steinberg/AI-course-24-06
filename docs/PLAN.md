# PLAN — build order & milestones (v3 Web + Python backend)

The plan mirrors the PRD and was followed top-to-bottom. Each milestone left the
test suite green before the next began. The **core engine is shared verbatim**
with v1/v2 (it is UI-agnostic and already tested), so the new work is the backend
server and the web front-end.

## M1 — Reuse the core engine (no UI)
- `config.py`, `ollama_client.py`, `mock_backend.py`, `backend.py`,
  `chat_session.py`, `safety.py` — copied unchanged from v1 (Bearer auth,
  mock/live factory, system-prompt isolation, injection guard).
- Their tests come along unchanged and stay green.

## M2 — Python backend (the new transport surface)
- `server.py` — a `ThreadingHTTPServer` (stdlib) with `make_handler(config)` and
  `create_server(config, port)`. Serves static files from `web/`; exposes
  `POST /api/chat` and `GET /api/health`.
- `chat_once(config, client, messages)` — pure function that rebuilds a
  `ChatSession` from posted messages, injects the system prompt, screens for
  injection, calls the client, returns `{content, tokens, injection_flagged}`.
- The backend is where the **key-based Bearer call** happens (browser never sees it).

## M3 — Web front-end
- `web/index.html` — header (title + model + live/mock badge), scrollable message
  list, textarea + Send, New-chat button, typing indicator.
- `web/style.css` — ChatGPT-style light theme, user/assistant bubbles.
- `web/app.js` — `fetch('/api/chat', …)`, Enter-to-send, auto-grow textarea,
  auto-scroll, `?demo=1` seeding for screenshots, health badge.
- `app.py` — entry point: `serve` (default port 8000) / `--port N` / `--smoke`.

## M4 — Evidence & docs
- `tests/test_server.py` — start the server on port 0, drive it over real HTTP:
  reply + tokens, injection flag, static `/`, 4xx JSON errors, path-traversal.
- `experiments/run_experiments.py` — injection quality, context trimming, latency
  (unchanged; CSV + PNG).
- PRD / PLAN / TODO / ARCHITECTURE, report, README (rubric-mapped), prompt log.
- Screenshot of the running web UI via **Edge/Chrome headless** (`--screenshot`).

## Risks & mitigations
| Risk | Mitigation |
|---|---|
| Ollama not installed on the grader's machine | Mock mode + auto-fallback; server always serves. |
| Python 3.14 wheels missing for a web framework | **Stdlib `http.server`** — zero web-framework deps. |
| Browser leaking the API key | Key lives only in the backend; the browser calls our local `/api/chat`. |
| Server untestable in CI | Tests bind an **ephemeral port (0)** and use stdlib `urllib`; no real Ollama. |
| Secret leakage in git | `.env` git-ignored; only `.env.example` committed. |
