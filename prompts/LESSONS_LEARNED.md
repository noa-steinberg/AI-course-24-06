# Lessons learned — v3 (Web + Python backend)

1. **A web GUI needs a backend to hold the secret.** A browser cannot safely hold
   an API key, and calling Ollama directly from JS would both expose the key and
   hit CORS. The clean answer (and what the real web products do) is a tiny local
   backend that holds the key and proxies — so v3 is *browser → backend → Ollama*,
   with the Bearer call made server-side.

2. **Stdlib `http.server` over Flask/FastAPI.** To keep the "stdlib-only runtime"
   discipline from v1 (and dodge any missing Python-3.14 web-framework wheels), the
   backend is `ThreadingHTTPServer`. `Threading` matters: a slow model call must
   not block static-asset requests or other turns.

3. **Test the server on an ephemeral port.** `create_server(config, port=0)` lets
   pytest bind a free port, start the server in a daemon thread, and drive it with
   stdlib `urllib` — real HTTP, fully offline (mock backend), no port collisions.
   Splitting `chat_once()` out as a pure function let us unit-test the request
   pipeline (including backend-error propagation) without HTTP at all.

4. **Re-inject the system prompt server-side.** The browser POSTs the whole
   history, but the backend ignores any client-sent `system` role and rebuilds the
   `ChatSession` with its *own* system prompt first — so a malicious client cannot
   replace it, and the injection guard runs where the client can't bypass it.

5. **Edge headless: exit 0 but no file.** `msedge --headless=new --screenshot=...`
   returned exit 0 yet wrote nothing, because the default browser profile was
   locked by a running Edge instance. Passing a fresh `--user-data-dir` to a temp
   directory fixed it immediately. (Same class of trap as v1's "off-screen windows
   don't paint" — headless capture has environment gotchas worth scripting around.)

6. **Path-traversal guard on static serving.** Serving files from `web/` by joining
   the URL path is a directory-traversal risk (`/../app.py`). We `resolve()` the
   target and verify it stays under `WEB_ROOT`, returning 403/404 otherwise — and
   test it.
