---
title: EventGuard — Catch-up sprint log (12–14 Dec 2026)
author: Aya NASFI
---

# Catch-up sprint log

Brief: catch-up sprint (Sprint 3 + Sprint 4 condensed), project lead, 2026-12-12. One entry per task, written as the task ends. Times are the machine's local clock (UTC+1). Nothing in this log is a secret; canary values are never written here (only their kind).

## 2026-12-12 19:55 — Task 0: housekeeping

- **Checkout.** Same machine and checkout as the 16 Nov commits. `git log -1` shows **`2e451df`** (16 Nov 01:46, "n8n_lab setup waits …"), not `0506fa4` as the brief expected: `0506fa4` (16 Nov 01:13, "docs: STRIDE tags and report figures") is its parent. Both 16 Nov commits are present; `main` is 2 commits ahead of `origin/main` (`507e9e8`). No merge or rebase was done.
- **Baseline tests.** `.\.venv\Scripts\python -m pytest` → **338 passed, 0 failed, 0 skipped** (36 s). Note: `pyproject.toml` already sets `addopts = "-q"`; adding another `-q` (`pytest -q`) hides the summary line, so use plain `pytest`.
- **Lab.** Docker Desktop was not running; started it. All 5 services came back healthy (restart policy). EventSim had no host port (dev override not applied) — recreated later with the dev override for the harness (Task 1).
- **Decisions recorded.** ADR-008 (model: `gemini-3.5-flash-lite` only) and ADR-009 (cap = free-tier rate limit + per-run call counter, warning above 60 calls) in `docs/decisions.md`. The counter is implemented in Task 1 (first runs that use it).
- **Files touched:** `docs/decisions.md`, `docs/sprints/catchup-log.md`.
