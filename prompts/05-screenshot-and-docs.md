# 05 — Screenshot, experiments, docs

**Intent:** the evidence the rubric rewards, for the web version.

> Run the experiments (`experiments/run_experiments.py`) to regenerate the
> injection P/R/F1, context-trimming, and latency CSV+PNG. Then capture a **real**
> screenshot of the running web UI: start the server in mock mode in the
> background, and use **Microsoft Edge headless** (`--headless=new --disable-gpu
> --window-size=820,900 --screenshot=...`) against `http://localhost:PORT/?demo=1`
> so the page shows a real conversation. Verify the PNG is non-trivial (>10 KB).
> Finally write the rubric-mapped README (embed the screenshot, cost table,
> prompt-injection section, rubric table, self-grade 90, marked "Version 3 of 3"),
> the report, and adapt PRD/PLAN/TODO/ARCHITECTURE for the web+backend design.

**Result:** experiments exit 0 (injection P/R/F1 = 1.0); `screenshots/app_web.png`
(820×900, ~33 KB) proves the running web UI.

**Lesson:** Edge headless returned exit 0 but wrote no file until we passed a
dedicated `--user-data-dir` to a temp folder — the default profile was locked by
another Edge process. See `LESSONS_LEARNED.md`.
