# Report — Local-LLM Desktop Chat (v3, Web + Python backend)

**Group:** noamayar (Yaara Lipshitz · Noa) · **Exercise:** ex07 · **Version 3 of 3**

## 1. What we built
A **web chat app** (HTML/CSS/JS) served by a **minimal standard-library Python
backend** that holds the API key and proxies to a local Ollama model over the
**OpenAI-compatible, key-authenticated** HTTP API. It is the closest of our three
versions to the real ChatGPT/Gemini/Claude web UIs. It ships with an offline mock
backend so it runs and is fully tested without Ollama installed.

## 2. How it works
`python app.py` starts a `ThreadingHTTPServer` (stdlib — no Flask/FastAPI) on
port 8000 and prints the URL. The browser loads `web/index.html` + `style.css` +
`app.js` and POSTs the conversation to `/api/chat`. The backend rebuilds a
`ChatSession` (injecting its own system prompt), screens each user turn for
prompt-injection, calls `build_client()` (live `OllamaClient` or offline
`MockClient`, auto-fallback if the server is down), and returns
`{content, tokens, injection_flagged}` as JSON. **The key-based Bearer call to
Ollama happens server-side; the browser never sees the key.**

## 3. The API-key requirement
The **backend** POSTs to `http://localhost:11434/v1/chat/completions` with
`Authorization: Bearer <OLLAMA_API_KEY>`. Ollama ignores the key value locally,
but the request is genuinely key-based and the same code authenticates against
Ollama Turbo / a remote gateway. See `docs/PRD.md §7`. This is exactly how a real
web product keeps the secret off the client.

## 4. Evidence
- **Tests:** 55 passing, **97%** line coverage (`pytest --cov`). Network faked via
  monkeypatch; the server is started on an ephemeral port and driven over real
  HTTP (reply+tokens, injection flag, static serving, 4xx JSON errors,
  path-traversal block).
- **Experiments:** injection P/R/F1 = **1.0**; bounded context trimming; ~10.6 ms
  mock latency. Charts in `experiments/`.
- **Screenshot:** `screenshots/app_web.png` (820x900, captured with Microsoft Edge
  headless against `/?demo=1`).

## 5. Honest limitations
- Ollama was **not installed** on the build machine, so the live path is verified
  by unit tests against the faked HTTP layer, and the app was exercised end-to-end
  in mock mode (server + browser screenshot). Running against a real model needs
  only `ollama serve` + a pulled model and `OLLAMA_MOCK=0`.
- The injection detector is pattern-based (awareness/defence demo, not a complete
  guardrail).
- The backend is HTTP-only and bound to localhost (no TLS/auth) — correct for a
  single-user local app; non-localhost deployment would add both (noted in TODO).

## 6. Result
All functional and non-functional requirements met; the app is reproducible on a
clean venv and proven to run via the screenshot and the green test suite. The
core engine is shared byte-for-byte with v1/v2, demonstrating a clean
UI-from-engine separation across three independent front-ends.
