# Experiments — v3 (Web + Python backend)

Run with `python experiments/run_experiments.py` (offline, deterministic).
All artifacts below are regenerated on each run. The experiments target the
**shared core engine** (safety, session, mock client) that the web backend uses
server-side, so the conclusions apply directly to what `/api/chat` does.

## EXP-1 — Prompt-injection detector quality
Labelled set of 8 attacks + 8 benign prompts run through `safety.is_suspicious`
(the same check the `/api/chat` handler runs on every user turn).

| metric | value |
|---|---|
| precision | **1.00** |
| recall | **1.00** |
| F1 | **1.00** |
| false positives | 0 |
| false negatives | 0 |

→ `injection_quality.csv`, `injection_quality.png`

**Reading:** on this curated set the detector is perfect, but it is a
pattern-matcher — novel phrasings would slip through. It is an *awareness/defence
demonstration*, not a complete guardrail (documented honestly in the README
threat model). In v3 the flag rides back to the browser as `injection_flagged`,
and the UI surfaces a ⚠ warning bubble.

## EXP-2 — Context-window trimming
Add 40 user+assistant messages with `max_turns=10`.

**Result:** history length climbs to 10 and then stays flat — the conversation
window is bounded, protecting the local model's context budget. This matters more
for the web version, where the browser POSTs the *whole* history each turn;
the server rebuilds a bounded `ChatSession` so growth stays capped.
→ `context_trimming.png`

## EXP-3 — Mock backend latency
20 turns through the mock with a 10 ms simulated delay.

**Result:** mean ≈ 10.6 ms/turn, stable across turns (no growth with history
size at this scale). Establishes a baseline; against real Ollama, latency is
dominated by model size and hardware, plus a negligible local-loopback HTTP hop
through the Python backend.
→ `latency.csv`, `latency.png`

## Conclusions
- The injection guard is effective on known patterns (P/R/F1 = 1.0) and cheap,
  and now runs server-side so a malicious browser client cannot bypass it.
- History trimming reliably bounds context even though the client resends the
  full conversation each turn.
- The mock gives a deterministic, fast harness for CI, HTTP tests, and the
  screenshot, decoupling the app's correctness tests from whether Ollama is
  installed.
