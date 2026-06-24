# noamayar-ex07 · Local-LLM Chat — **Version 3: Web + Python backend**

A clean **web** chat app (ChatGPT-style) that talks to a **local LLM via Ollama**
using **direct, API-key-based** HTTP calls. The page is plain HTML/CSS/JS served
by a **minimal Python backend** (standard-library `http.server`) that holds the
API key and proxies to Ollama — so it installs and runs on a bare `venv`, even on
Python 3.14, with **no Flask/FastAPI**.

> This is **version 3 of 3** independent implementations of the same assignment.
> See the sibling repos: **v1 (Tkinter)** and **v2 (CustomTkinter)**. This one is
> the closest to the real ChatGPT / Gemini / Claude **web** UIs.

![Running web app](screenshots/app_web.png)

*Real screenshot of the running web UI (Microsoft Edge headless, demo view),
shown here in offline mock mode.*

---

## Quick start

```bash
# 1. Create and activate a virtual environment (MANDATORY per the assignment)
python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # macOS/Linux

# 2. Install pinned dependencies (only tests/experiments need them; the app is stdlib)
pip install -r requirements.txt

# 3a. Run against a real local model
#     (install Ollama, then:)
ollama pull qwen2:0.5b            # a tiny model — fast to test
ollama serve                     # start the local server
copy .env.example .env           # set OLLAMA_MODEL / OLLAMA_API_KEY
python app.py                    # open the printed http://localhost:8000

# 3b. Or run with NO Ollama at all (offline deterministic mock)
set OLLAMA_MOCK=1 && python app.py        # Windows  → open http://localhost:8000
# OLLAMA_MOCK=1 python app.py             # macOS/Linux
```

Other entry points:
```bash
python app.py --port 9000                   # serve on a chosen port
python app.py --smoke                        # headless: one message + reply (CI)
```
Open `http://localhost:8000/?demo=1` to see a pre-seeded demo conversation.

---

## How the API-key requirement is met — **server-side**
The assignment requires **API-key-based calls** to the local model. A browser
cannot safely hold a secret, so the **Python backend** makes the key-based call;
the browser only ever talks to our local `/api/chat`. The flow is:

```
Browser  ──POST /api/chat {messages}──▶  Python backend  ──Bearer key──▶  Ollama
   (never sees the key)                  (holds OLLAMA_API_KEY)        /v1/chat/completions
```

The backend uses Ollama's **OpenAI-compatible** endpoint:
```
POST http://localhost:11434/v1/chat/completions
Authorization: Bearer <OLLAMA_API_KEY>
Content-Type: application/json
{ "model": "qwen2:0.5b", "messages": [...], "stream": false }
```
Ollama ignores the key value on localhost, but the call is genuinely key-based
and the identical code authenticates against **Ollama Turbo / a remote gateway**
that *does* enforce the key. Implemented with stdlib `urllib` — see
[`src/ollama_client.py`](src/ollama_client.py) and the rationale in
[`docs/PRD.md`](docs/PRD.md) §7. This is exactly how the real web products keep
keys off the client.

---

## Architecture (short)
`app.py` → `src/server.py` (`ThreadingHTTPServer`) → `chat_once()` → `ChatSession`
(+ `safety`) → `build_client()` → `OllamaClient` **or** `MockClient` → Ollama.
The browser (`web/index.html` + `style.css` + `app.js`) calls `POST /api/chat`.
The two clients are interchangeable, so the backend never knows which is live.
Full diagram in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

**Why a stdlib backend (no Flask/FastAPI):** keeps the runtime dependency-free
(installs on a bare venv), dodges missing Python-3.14 web-framework wheels, and
mirrors v1's "stdlib-only runtime" discipline. `ThreadingHTTPServer` means a slow
model call never blocks static assets or other turns.

---

## Model & cost transparency
| Item | Value |
|---|---|
| Backend | **Local Ollama** (OpenAI-compatible API), proxied by a local Python server |
| Default model | `qwen2:0.5b` (tiny, ~350 MB) — free choice, start small for speed |
| **Inference cost** | **$0.00** — runs entirely on your machine (zero marginal cost, no data egress) |
| Build assistant | Claude Code (Opus 4.8) — used to author the project |
| Est. tokens to build | ~120–160 K (planning + code + docs), one-off |
| Est. build cost | ~$3–5 one-time; **runtime cost is $0** |

This zero-marginal-cost, privacy-by-default property is the whole point of local
models (cf. the course's "infinity economy" theme).

---

## Security — prompt-injection awareness
Threat model: a single-user local chat is low-risk, but we still **detect and
flag** classic injection attempts and keep the system prompt isolated — and in
v3 this runs **server-side**, where a malicious browser client cannot bypass it.

- [`src/safety.py`](src/safety.py) flags patterns like *"ignore previous
  instructions"*, *"reveal your system prompt"*, *"developer mode"*, *"jailbreak"*.
- The system prompt is injected by the **backend** and re-emitted first every
  turn; any client-sent `system` role is ignored, so user text can never replace it.
- When the guard fires, `/api/chat` returns `injection_flagged: true` and the web
  UI shows a visible ⚠ warning.
- The backend also guards static serving against **path traversal** (`/../app.py`).
- **Measured:** precision/recall/F1 = **1.0** on a labelled set (EXP-1). It is a
  pattern-matcher (awareness/defence demo), not a complete guardrail — stated
  honestly.

---

## Tests
```bash
pytest --cov=src --cov=app --cov-report=term-missing
```
**55 tests, 97% coverage.** Network is monkeypatched (offline & deterministic);
the **server is started on an ephemeral port (`port=0`) and driven over real
HTTP** with stdlib `urllib`. Edge cases covered: connection refused, malformed
responses, injection flagging, history trimming, mock determinism, streaming
reconstruction, bad-JSON / empty-body 4xx errors, unknown routes, path traversal,
and the static `/` → HTML serve.

## Experiments
`python experiments/run_experiments.py` → injection P/R/F1, context trimming,
latency (CSV + PNG). Writeup: [`experiments/EXPERIMENTS.md`](experiments/EXPERIMENTS.md).

---

## How this submission maps to the grading rubric
| Dimension | Where it's evidenced |
|---|---|
| Project planning (PRD/PLAN/TODO) | [`docs/`](docs/) — all three, consistent with each other |
| Code documentation | this README + module docstrings + [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) |
| Prompt-injection awareness | [`src/safety.py`](src/safety.py) + EXP-1 + threat model above (server-side) |
| Basic testing | 55 pytest tests, 97% coverage, server tested over real HTTP |
| Agent/output analysis | [`experiments/EXPERIMENTS.md`](experiments/EXPERIMENTS.md) (3 experiments + conclusions) |
| Interface (UI/UX) | web GUI (`web/`) + real screenshot above |
| Prompt/version management | [`prompts/`](prompts/) (5 milestone prompts + LESSONS_LEARNED) + git history |
| Token/cost awareness | cost table above — local = $0 marginal |
| Extensibility | swappable transport; SSE-streaming hook ready; future list in [`docs/TODO.md`](docs/TODO.md) |
| Env management (mandatory) | `venv` + pinned [`requirements.txt`](requirements.txt) (stdlib-only runtime) |
| Originality | three distinct implementations; stdlib web backend; key-stays-server-side; real metrics |

## Self-assessment
**Recommended self-grade: 90.** Strong, complete coverage of every dimension with
real evidence (tests, experiments, screenshot, docs). Held back from higher only
by the one honest gap below — calibrated to actual quality per our course notes
(not inflated, not lowballed).

**Honest limitation:** Ollama was not installed on the build machine, so the live
model path is verified via unit tests against the faked HTTP layer and the app was
exercised end-to-end in mock mode (server + browser screenshot). Switching to a
real model is just `ollama serve` + `OLLAMA_MOCK=0`.

## Project layout
```
app.py                 entry point (serve / --port / --smoke)
src/                   config, ollama_client, mock_backend, backend, chat_session, safety, server
web/                   index.html, style.css, app.js  (the browser front-end)
tests/                 7 test modules (55 tests, incl. real-HTTP server tests)
experiments/           run_experiments.py + CSV/PNG + EXPERIMENTS.md
docs/                  PRD, PLAN, TODO, ARCHITECTURE
prompts/               milestone prompt log + LESSONS_LEARNED
report/                report.md
screenshots/           app_web.png (proof of run)
requirements.txt       pinned deps · .env.example · .gitignore
```
