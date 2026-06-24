# Prompt log — v3 (Web + Python backend)

This folder documents the AI-assisted engineering process (a graded dimension:
"prompt / version management"). The app was built with Claude Code following a
PRD-first, spec-before-code workflow. Each file below is a milestone prompt, in
order. `LESSONS_LEARNED.md` records what we changed and why.

This is **version 3 of 3** of the same assignment. The **core engine was reused
verbatim** from v1 (Tkinter), so the milestones here focus on the new surface:
the stdlib Python backend and the web front-end.

| # | File | Milestone |
|---|------|-----------|
| 01 | `01-scaffold-and-prd.md` | Define v3, reuse the tested core engine, write the PRD |
| 02 | `02-stdlib-backend.md` | Minimal `http.server` backend + `/api/chat` |
| 03 | `03-web-frontend.md` | ChatGPT-style HTML/CSS/JS front-end |
| 04 | `04-server-tests.md` | Ephemeral-port HTTP tests + coverage |
| 05 | `05-screenshot-and-docs.md` | Headless-browser screenshot, experiments, docs |
