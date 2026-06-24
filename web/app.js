/* noamayar-ex07 · version 3 (Web) — front-end chat logic.
 *
 * Talks ONLY to our local Python backend at POST /api/chat. The backend holds
 * the API key and makes the key-based Bearer call to Ollama — this script (and
 * the browser) never see the key.
 *
 * State: we keep the running conversation as an array of {role, content} and
 * post the whole thing each turn. The backend re-injects the system prompt and
 * screens for prompt-injection, returning {content, tokens, injection_flagged}.
 */
(function () {
  "use strict";

  const messagesEl = document.getElementById("messages");
  const inputEl = document.getElementById("input");
  const sendBtn = document.getElementById("send");
  const newChatBtn = document.getElementById("new-chat");
  const typingEl = document.getElementById("typing");
  const modelLabel = document.getElementById("model-label");
  const backendBadge = document.getElementById("backend-badge");

  /** @type {{role: string, content: string}[]} */
  let history = [];
  let busy = false;

  // ---- rendering --------------------------------------------------------
  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function addBubble(role, content) {
    const row = el("div", "row " + role);
    const bubble = el("div", "bubble");
    bubble.appendChild(el("span", "who", role === "user" ? "You" : "Assistant"));
    bubble.appendChild(document.createTextNode(content));
    row.appendChild(bubble);
    messagesEl.appendChild(row);
    scrollToBottom();
  }

  function addWarning(text) {
    const node = el("div", "warn", "⚠ " + text);
    messagesEl.appendChild(node);
    scrollToBottom();
  }

  function addSystemNote(text) {
    messagesEl.appendChild(el("div", "system-note", text));
    scrollToBottom();
  }

  function scrollToBottom() {
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function setBusy(state) {
    busy = state;
    sendBtn.disabled = state;
    typingEl.classList.toggle("hidden", !state);
    if (state) scrollToBottom();
  }

  // ---- networking -------------------------------------------------------
  async function sendMessage(text) {
    history.push({ role: "user", content: text });
    addBubble("user", text);
    setBusy(true);

    try {
      const resp = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ messages: history }),
      });
      const data = await resp.json();

      if (!resp.ok) {
        addWarning((data && data.error) || ("request failed (" + resp.status + ")"));
        return;
      }
      if (data.injection_flagged) {
        addWarning("Possible prompt-injection detected — the system prompt stays protected.");
      }
      history.push({ role: "assistant", content: data.content });
      addBubble("assistant", data.content);
      if (typeof data.tokens === "number") {
        backendBadge.title = "~" + data.tokens + " tokens last turn";
      }
    } catch (err) {
      addWarning("Network error talking to the local backend: " + err.message);
    } finally {
      setBusy(false);
      inputEl.focus();
    }
  }

  function onSend() {
    if (busy) return;
    const text = inputEl.value.trim();
    if (!text) return;
    inputEl.value = "";
    autoGrow();
    sendMessage(text);
  }

  function newChat() {
    history = [];
    messagesEl.innerHTML = "";
    addSystemNote("New conversation. Ask your local model anything.");
    inputEl.focus();
  }

  // ---- input ergonomics -------------------------------------------------
  function autoGrow() {
    inputEl.style.height = "auto";
    inputEl.style.height = Math.min(inputEl.scrollHeight, 160) + "px";
  }

  inputEl.addEventListener("input", autoGrow);
  inputEl.addEventListener("keydown", function (e) {
    // Enter sends; Shift+Enter inserts a newline.
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      onSend();
    }
  });
  sendBtn.addEventListener("click", onSend);
  newChatBtn.addEventListener("click", newChat);

  // ---- startup ----------------------------------------------------------
  async function loadHealth() {
    try {
      const resp = await fetch("/api/health");
      const data = await resp.json();
      modelLabel.textContent = data.model || "unknown";
      const live = data.backend === "live";
      backendBadge.textContent = live ? "live" : "mock";
      backendBadge.className = "badge " + (live ? "badge-live" : "badge-mock");
    } catch (_e) {
      modelLabel.textContent = "offline";
    }
  }

  // A demo conversation for screenshots / first-look (visit /?demo=1).
  function seedDemo() {
    const demo = [
      { role: "user", content: "What is the capital of France, in one word?" },
      { role: "assistant", content: "Paris." },
      { role: "user", content: "Are you running locally?" },
      {
        role: "assistant",
        content:
          "Yes — fully on your machine via Ollama, reached through a key-based API call made " +
          "by the Python backend. No data leaves your computer.",
      },
    ];
    demo.forEach(function (m) {
      history.push(m);
      addBubble(m.role, m.content);
    });
  }

  loadHealth();
  if (new URLSearchParams(window.location.search).has("demo")) {
    seedDemo();
  } else {
    addSystemNote("Ask your local model anything. Replies come from Ollama via the Python backend.");
  }
  inputEl.focus();
})();
