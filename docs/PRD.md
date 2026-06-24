# PRD — Local-LLM Desktop Chat (noamayar-ex07, version 3: Web + Python backend)

## 1. Problem & goal
Build a clean chat application with a graphical interface (in the spirit of the
ChatGPT / Gemini / Claude **web** UIs) that talks to a **locally running LLM via
Ollama**, using **direct, API-key-based HTTP calls**. This is **version 3 of 3**
independent implementations of the same assignment; v1 is Tkinter, v2 is
CustomTkinter, and **v3 is a web GUI (HTML/CSS/JS) served by a minimal Python
backend** — the closest feel to the real web chat products. The key-based call to
Ollama is made **server-side** by the backend; the browser never sees the key.

## 2. Users & use case
A single desktop user who wants a private, offline-capable chat assistant whose
data never leaves their machine. They run `python app.py`, open `localhost:8000`
in a browser, type, and converse.

## 3. Functional requirements
| # | Requirement |
|---|---|
| FR-1 | A web page with a scrollable message list (user/assistant bubbles), a textarea + Send button, Enter-to-send, a "New chat" button, auto-scroll, and a typing indicator. |
| FR-2 | A `POST /api/chat` backend endpoint accepting `{"messages":[...]}` and returning `{"content", "tokens", "injection_flagged", ...}` as JSON. |
| FR-3 | The **backend** talks to Ollama's **OpenAI-compatible** endpoint `/v1/chat/completions` with an `Authorization: Bearer <API_KEY>` header. The browser never sees the key. |
| FR-4 | Configuration (base URL, key, model, temperature) via env vars / `.env`, read by the backend. |
| FR-5 | Free model choice; default to a tiny model (`qwen2:0.5b`) for fast iteration. |
| FR-6 | Offline **mock mode** so the app runs and is testable without Ollama. |
| FR-7 | The UI stays responsive during a model call (async `fetch` + typing indicator; the server is threaded). |
| FR-8 | Detect and flag basic prompt-injection attempts **server-side**; keep the system prompt isolated. |

## 4. Non-functional requirements
- **Env management (mandatory):** develop inside a Python `venv`; pin deps in `requirements.txt`.
- **Zero hard runtime deps:** the app uses only the standard library (`http.server`, `urllib`) plus plain HTML/CSS/JS. **No Flask/FastAPI** (avoids Python-3.14 wheel issues). Listed packages support only tests/experiments.
- **Privacy/cost:** everything runs locally → **zero marginal API cost**, no data egress.
- **Testability:** ≥85% line coverage; network faked; the server is tested on an ephemeral port over real HTTP.
- **Portability:** runs on a clean Windows venv with Python 3.10+; the front-end runs in any modern browser.

## 5. Out of scope (v3)
Multi-conversation persistence, file uploads, RAG, model-management UI,
multi-user auth, TLS. (Noted as future extensions in the README / TODO.)

## 6. Success criteria
The server launches, serves the page, holds a coherent multi-turn chat against a
local model (or mock), makes genuine **server-side** key-based API calls, the
test suite is green (≥85%), and a screenshot proves the running web UI.

## 7. Key design decisions
**(a) Why the OpenAI-compatible endpoint.** The assignment mandates "API-Key
based calls". Ollama's **native** API (`/api/chat`) is keyless. Its
**OpenAI-compatible** API (`/v1/chat/completions`) takes an
`Authorization: Bearer` header. We target the latter so every request is
genuinely key-based; locally the key value is ignored, but the identical code
authenticates against Ollama Turbo / a remote gateway.

**(b) Why a stdlib backend (no Flask/FastAPI).** A web GUI needs *something* to
hold the secret and proxy to Ollama (a browser cannot safely hold an API key,
and CORS/secret-exposure rule out calling Ollama directly from JS). We use
`http.server.ThreadingHTTPServer` so the project still installs on a bare venv
with no third-party web framework — the same "stdlib-only runtime" discipline as
v1, and immune to missing Python-3.14 wheels.

**(c) Browser → backend → Ollama.** The browser only ever calls our local
`/api/chat`. The backend injects the system prompt, screens for injection, and
makes the Bearer call. This is exactly how the real web products keep keys off
the client.
