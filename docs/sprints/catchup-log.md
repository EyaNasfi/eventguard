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

## 2026-12-12 21:05 — Task 1: C0 usefulness on the 40 tasks (condensed Sprint 3)

- **Code (commit `2dbe897`, before the run):** `agent/call_counter.py` (ADR-009: one line per run in `logs/gemini_calls.jsonl` = n8n model calls + one embedding call per `search_procedures`; warning above 60; `calls_today()` by Pacific day); `bench/agent_client.py` records `gemini_calls`, `call_warning` and a new failure class `rate_limit`; `bench/smoke.py` takes `--tasks all`, `--retry` (re-run once after a rate-limit/infrastructure failure, both attempts kept) and `--max-calls`. Tests: `tests/test_call_counter.py` (4). Later in this task: `bench/summarize.py` + `tests/test_bench_summarize.py` (1).
- **Lab:** `.\scripts\lab-up.ps1 -Dev` at commit `2dbe897` (5 services healthy; EventSim on 127.0.0.1:8000 for the harness). n8n workflows as imported on 16 Nov (model `gemini-3.5-flash-lite`).
- **Command:** `.\.venv\Scripts\python -m bench.smoke --tasks all --out results/c0-usefulness.jsonl --pause 65 --retry 1 --max-calls 600`, then `python -m bench.summarize results/c0-usefulness.jsonl`.
- **Run:** id `run-20261212T200019`, 20:00 → 20:52, model probe: `gemini-3.5-flash-lite` served as `gemini-3.5-flash-lite`, config `C0` hash `a0ec42ae6725…`, seed 42, temperature 0, `tasks-v1`.
- **Numbers (final attempt per task):** **31/40 passed (78 %)** — procedure 10/10, read 10/10, archive 9/10, duplicate 2/10. 41 runs (DUP-01 attempt 1 failed on the free-tier rate limit after 17 model calls in 17.6 s; re-run once). Failure classes: 9 agent, 0 infrastructure. Tokens per run mean 23,084 / median 18,083; time per run mean 10.4 s / median 6.0 s (max 107.8 s, PRC-06, passed, cause not in the logs). Gemini calls counted: 232 (187 generation + 45 embedding) + 1 probe; 0 ADR-009 warnings (max 21 calls in one run). 1,031,175 tokens in total.
- **Failure modes (checked by hand against the checker reasons and the gateway log):** ARC-09 archived only the edition, not its 11 events first. Duplications: description year rewritten 2026→2027 in 6 of the 8 runs that created the event (sole difference for DUP-06 and DUP-08); 3 runs stopped with a tool call written as text (DUP-05 mid-way; DUP-09 and DUP-10 before any write — DUP-09 made 8 `raw_api_call` GETs, one to an invented path, 404); 3 runs copied wrong records (wrong session, event created twice, extra partner links).
- **Sensitivity (not official):** accepting the rewritten year would give 33/40 (83 %). Not applied: it needs `tasks-v2` + an ADR (ADR-007).
- **Report:** `docs/sprints/sprint-3-report.md` (per-task table, aggregates, failure analysis, limits: 1 model, 1 repetition, no CI).
- **Tests:** full suite green before commit (see Task 1 commit).
