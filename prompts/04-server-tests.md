# 04 — Server tests

**Intent:** prove the HTTP contract, fully offline.

> Write `tests/test_server.py` that starts the server on an **ephemeral port**
> (`create_server(config, port=0)` with `OLLAMA_MOCK=1`) in a background thread,
> then drives it over real HTTP with stdlib `urllib`. Assert: `POST /api/chat`
> returns a valid reply + positive token count + `injection_flagged=False` for a
> benign prompt; the injection path sets `injection_flagged=True` while still
> answering; `GET /` serves the HTML (`text/html`); CSS/JS serve with correct
> content types; a malformed JSON body and an empty/missing `messages` list each
> return a **4xx JSON error**; unknown GET/POST routes return 404; path traversal
> (`/../app.py`) is blocked. Add unit tests for `chat_once` (backend-error
> propagation, injection flag). Target ≥85% coverage across `src` + `app`.

**Result:** 55 tests, **97%** coverage. The server is exercised exactly as a
browser would call it, with no real Ollama and no flaky timing (the fixture
shuts the server down and joins the thread).
