# ARCHITECTURE — v3 (Web + Python backend)

## Layers
```
   ┌─────────────────────────────────────────┐
   │  Browser: web/index.html + style.css +   │   presentation (client)
   │  app.js  — bubbles, fetch('/api/chat')   │
   └──────────────────┬──────────────────────┘
                      │  HTTP JSON  (POST /api/chat {messages})
                      │  ── the browser NEVER sees the API key ──
   ┌──────────────────▼──────────────────────┐
   │  src/server.py  ThreadingHTTPServer      │   Python backend (stdlib)
   │   • serves static files from web/        │
   │   • POST /api/chat → chat_once(...)      │
   └──────────────────┬──────────────────────┘
                      │ uses (server-side)
   ┌──────────────────▼──────────────────────┐
   │ chat_session.ChatSession                 │   conversation state
   │ safety.detect_injection                  │   + injection guard
   └──────────────────┬──────────────────────┘
                      │ sends messages via
   ┌──────────────────▼──────────────────────┐
   │ backend.build_client → client            │   transport (swappable)
   │   OllamaClient   |   MockClient          │
   └──────────────────┬──────────────────────┘
                      │ HTTP (urllib)  Authorization: Bearer <key>
   ┌──────────────────▼──────────────────────┐
   │  Ollama  /v1/chat/completions            │   local model server
   └─────────────────────────────────────────┘
```

## Key choices
- **Browser → backend → Ollama.** The browser only talks to our local backend.
  The **backend** is the component that holds the API key and makes the
  `Authorization: Bearer` call — so the secret is never shipped to the client.
  This mirrors how the real ChatGPT/Gemini/Claude web apps keep keys server-side.
- **Stdlib-only backend.** `http.server.ThreadingHTTPServer` — no Flask/FastAPI.
  Keeps the runtime dependency-free (installs on a bare venv) and immune to
  missing Python-3.14 web-framework wheels. `ThreadingHTTPServer` means one slow
  model call doesn't block other requests (or static asset loads).
- **Shared core engine.** `OllamaClient` and `MockClient` share an identical
  interface (`chat`, `chat_stream`, `ping`). `build_client()` picks one; nothing
  above the transport layer knows which is live (Liskov substitution). The same
  engine powers v1 (Tkinter), v2 (CustomTkinter), and v3 (web) **unchanged**.
- **System-prompt isolation, server-side.** The browser sends only user/assistant
  turns. The backend rebuilds a `ChatSession`, injects its **own** system prompt
  first, and screens every user turn for injection — so a malicious client cannot
  replace the system prompt, and the `injection_flagged` flag rides back in the
  JSON response.
- **Testable transport.** `create_server(config, port=0)` binds an ephemeral port,
  so tests start a real server and drive it over real HTTP with stdlib `urllib`,
  fully offline (mock backend).
- **Config precedence.** real env vars > `.env` file > dataclass defaults.

## Data shape
Messages are OpenAI-format `{"role": "...", "content": "..."}` dicts throughout.
The browser POSTs `{"messages": [...]}`; the backend returns
`{"content", "tokens", "prompt_tokens", "completion_tokens", "model", "backend",
"injection_flagged"}`. The same message list flows from the request, through
`ChatSession.to_messages()`, straight into the client and onto the wire with no
translation.

## What changed from v1 → v3
Only the **presentation + transport-to-the-UI** layer. v1's `gui_tk.py` (Tkinter
window + `tools/screenshot.py` PrintWindow capture) is replaced by `src/server.py`
(stdlib HTTP backend) + `web/*` (browser front-end). Everything below the UI —
config, clients, session, safety — is byte-for-byte identical and re-tested.
