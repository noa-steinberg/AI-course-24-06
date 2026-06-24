# 03 — Web front-end

**Intent:** a clean, ChatGPT-style page that talks only to our local backend.

> Build `web/index.html` + `web/style.css` + `web/app.js`: a header (title +
> model + live/mock badge), a scrollable message list with user/assistant
> bubbles, a textarea + Send button, Enter-to-send (Shift+Enter = newline), a
> "New chat" button, auto-scroll, and a typing indicator. `app.js` keeps the
> running conversation as an array and posts it with
> `fetch('/api/chat', {method:'POST', body: JSON.stringify({messages})})`,
> rendering the reply bubble and a ⚠ warning when `injection_flagged` is true.
> Read `GET /api/health` on load to populate the model label + live/mock badge.
> Support `?demo=1` to pre-seed a short conversation for screenshots.

**Decisions captured:** plain HTML/CSS/JS (no build step, no framework) so the
deliverable stays dependency-free and matches the "stdlib runtime" discipline;
the textarea auto-grows; the whole history is resent each turn and the *server*
re-injects the system prompt and bounds the context — the client never holds the
system prompt or the key.
