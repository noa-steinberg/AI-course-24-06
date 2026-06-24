# 01 — Scaffold & PRD (v3)

**Intent:** establish version 3 before any new code, and reuse what is already
tested.

> Build version 3 of the local-LLM chat assignment: a **web GUI (HTML/CSS/JS)
> served by a minimal Python backend** that holds the API key and proxies to
> Ollama — the closest feel to the ChatGPT/Gemini/Claude web UIs. The backend
> must use the **standard library only** (`http.server` / `ThreadingHTTPServer`)
> — no Flask/FastAPI (avoid Python-3.14 wheel issues). Reuse the v1 core engine
> (`config`, `ollama_client`, `mock_backend`, `backend`, `chat_session`,
> `safety`) **verbatim** — it is UI-agnostic and already tested. Start with a PRD
> that nails the functional + non-functional requirements for the web version.

**Decisions captured:** browser → backend → Ollama (the key lives only in the
backend); stdlib `ThreadingHTTPServer` instead of a web framework; keep the same
OpenAI-compatible `/v1/chat/completions` Bearer call server-side; mock-mode by
default so the server always serves and is testable without Ollama.
