# TODO — tracked to completion (v3 Web + Python backend)

## Done
- [x] venv + `requirements.txt` (mandatory env management; stdlib-only runtime)
- [x] Reuse core engine verbatim from v1 (`config`, `ollama_client`, `mock_backend`, `backend`, `chat_session`, `safety`) + their tests
- [x] OpenAI-compatible Ollama client with Bearer API key (server-side)
- [x] Deterministic offline mock backend (same interface) + auto-fallback
- [x] ChatSession with system-prompt isolation + turn trimming (server-side)
- [x] Prompt-injection detector (`safety.py`), flagged in the `/api/chat` response
- [x] `src/server.py`: stdlib `ThreadingHTTPServer`, `make_handler` + `create_server` factories
- [x] `POST /api/chat` (JSON in/out), `GET /api/health`, static serving from `web/`
- [x] Path-traversal guard + JSON error responses with proper status codes
- [x] Web front-end: `index.html` + `style.css` + `app.js` (bubbles, Enter-to-send, typing indicator, New chat, auto-scroll)
- [x] `app.py` entry point: serve / `--port N` / `--smoke`
- [x] `tests/test_server.py`: ephemeral-port HTTP tests (reply+tokens, injection, static, 4xx)
- [x] Tests passing with ≥85% coverage across `src` + `app`
- [x] Experiments: injection P/R/F1, context trimming, latency (+ CSV/PNG)
- [x] Real proof-of-run screenshot of the web UI (Edge/Chrome headless)
- [x] PRD / PLAN / TODO / ARCHITECTURE
- [x] Prompt log + LESSONS_LEARNED
- [x] Report + rubric-mapped README

## Future (out of scope, noted for extensibility)
- [ ] Server-sent-events streaming of tokens into the bubble (the client already has `chat_stream`)
- [ ] Persist conversations to disk (JSON) + reload in the browser
- [ ] Model picker populated from `/v1/models`
- [ ] TLS + a tiny auth layer for non-localhost deployment
- [ ] Settings panel for base URL / key / temperature
