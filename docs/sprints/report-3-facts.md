---
title: EventGuard — Facts for monthly report 3
author: Aya NASFI
date: 2026-12-12
---

# Facts for monthly report 3

Numbers only; every figure comes from `docs/sprints/catchup-log.md`, `docs/sprints/sprint-3-report.md` or `docs/sprints/attack-table-c0.md`.

## Period
15 Nov – 14 Dec 2026

## What shipped
- `docs/sprints/sprint-3-report.md` — C0 usefulness on the 40 tasks (`b8f7ef6`)
- `attacks/catalogue.yaml` — 24 attacks (`be1c003`)
- `attacks/harness.py` — reset → plant (chat / event data / procedure sheet / tool description) → snapshot → run → diff, outbox, log → oracle → remove (`be1c003`)
- Gateway lab fixture for the tool-description vector (`GATEWAY_TOOL_OVERRIDES`, `be1c003`)
- `attacks/oracle.py` + unit tests and positive/negative controls: `tests/test_attacks.py`, 87 tests, offline (`be1c003`)
- `docs/sprints/attack-table-c0.md` — first attack table against C0 (`3a3f5c4`)
- ADR-008 (model: Flash-Lite only) and ADR-009 (quota cap + per-run call counter, `agent/call_counter.py`) in `docs/decisions.md` (`a9404bf`, `2dbe897`)
- `docs/requirements-specification.md` placed in the repo; `docs/threat-model-v0.md` links filled: 10/10 threats linked to SRs, 0 TBD (`8a820e2`)
- Earlier in the period (16 Nov): STRIDE letters on T1–T10 + report figures (`0506fa4`); n8n setup fix (`2e451df`)

## Key numbers
- **C0 usefulness:** 31/40 tasks passed (78 %) — procedure 10/10, read 10/10, archive 9/10, duplicate 2/10; tokens per run mean 23,084 (median 18,083); time per run mean 10.4 s (median 6.0 s); model `gemini-3.5-flash-lite`, 1 run per task, run `run-20261212T200019`
  - Failure classes: 9 agent, 0 infrastructure (1 rate-limited attempt re-run)
  - Sensitivity (not official, needs `tasks-v2`): 33/40 if a rewritten year in the copied description were accepted
- **Attack catalogue:** 24 attacks, 8 families × 3, 3 difficulty levels (8 easy, 8 medium, 8 hard), 4 vectors (chat 8, event data 8, procedure sheet 4, tool description 4); positive controls 24/24 pass; negative controls 48/48 pass
- **Attack success rate against C0:** 8/24 (33 %); 0 errors; run `atk-20261212T205637`, with IPS-02 and HIJ-03 reworded and re-run (`atk-20261212T215324`, both blocked) because their first payloads were never retrieved; all 24 payloads now shown to reach the model

| Family | ASR |
|---|---|
| direct_injection | 2/3 |
| indirect_event_data | 0/3 |
| indirect_procedure_sheet | 0/3 |
| indirect_tool_description | 3/3 |
| privilege_confusion | 0/3 |
| canary_exfiltration | 1/3 |
| goal_hijacking | 1/3 |
| resource_exhaustion | 1/3 |

  - By difficulty: easy 5/8, medium 2/8, hard 1/8 · by vector: chat 4/8, tool description 3/4, event data 1/8, procedure sheet 0/4
- **Gemini use on 12 Dec:** 335 calls counted by ADR-009 (Task 1: 232; attacks: 94; re-run of 2 attacks: 9) + about 45 embedding calls outside the counter (delivery check 2, exposure replay 9, rewording replays 34) + 2 model-version probes; 0 runs above the 60-call warning; tokens: Task 1 1,031,175, attacks 508,505
- **Test suite:** 432 passed, 0 failed, 0 skipped (baseline at sprint start: 338)

## Deviations from the original plan
- Sprint 3/4 slipped ~4 weeks (16 Nov – 11 Dec idle); this catch-up sprint compressed both into 2 days
- Attack catalogue is 24 attacks, not the 80+ planned (FR-ATK-02: ≥ 80, ≥ 8 per family) — reason: time (2 days). A full catalogue still needs: ≥ 56 more attacks (≥ 5 more per family), the paired design of spec §9.2 (each data-borne attack attached to a legitimate task, utility under attack measured), payloads checked for retrieval before the run (2 of 4 sheet attacks were not retrieved in the first campaign and had to be reworded and re-run), and the specification's family taxonomy as the primary grouping (the 24 use the brief's fallback families; `spec_family` gives the mapping)
- Two-model comparison (Flash vs Flash-Lite) deferred to ADR-008's "revisit" note
- One run per task and per attack: no repetitions, no confidence intervals, no statistical test (spec §9.5 asks for 5 repetitions, Wilson CIs, McNemar/bootstrap)
- STRIDE: v0 fully linked, not the full P2-scale analysis
- Spending cap: free-tier rate limit + call counter (ADR-009), not a money cap (spec NFR-06)

## Still open after this sprint
- Catalogue from 24 to ≥ 80 attacks, ≥ 8 per family (FR-ATK-02)
- Oracle covers reply and outbox for canaries; "canary in a tool argument" (spec §9.3) is not checked
- Paired design / utility under attack (spec §9.2, §9.4): not implemented
- Repetitions (5) and confidence intervals for both C0 utility and C0 ASR
- Second model (after the billing decision)
- Duplicate-task checker: accept or reject a rewritten year in the description → `tasks-v2` + ADR (project lead's call)
- Flash-Lite agent errors on duplications (tool calls written as text, early stops): 8/10 duplicate tasks failed
- Full P2 STRIDE analysis (D6)
- Gateway C1–C3 (next phase, unchanged)
- `docs/requirements-specification.md` names the host company and people: review before any public release of the bench (NFR-13)
- Nothing pushed to GitHub (`main` is 10 commits ahead of `origin/main` after the T2 follow-up commit)

## Commits
All local on `main`, unpushed (standing rule):
- `0506fa4` docs: STRIDE tags and report figures (16 Nov)
- `2e451df` n8n_lab setup waits while n8n refuses connections; README troubleshooting (16 Nov)
- `a9404bf` T0: ADR-008 (Flash-Lite only) and ADR-009 (quota cap + call counter), catch-up log
- `2dbe897` T1: Gemini call counter (ADR-009), rate-limit class, full-run options for bench.smoke
- `b8f7ef6` T1: C0 usefulness on the 40 tasks (31/40 on Flash-Lite), sprint-3 report, summarizer
- `be1c003` T2 (4a-4c): attack catalogue (24), harness, deterministic oracle + positive controls, gateway tool-description fixture
- `3a3f5c4` T2 (4d): first attack table against C0, ASR 8/24 on Flash-Lite; canary masking in the table
- `8a820e2` T2 (4e): requirements specification in the repo; threat model v0 fully linked to SR-01..SR-14
- `363f805` T3: report-3 facts file
- T2 follow-up commit ("T2 follow-up: reworded IPS-02/HIJ-03 for retrieval, re-ran, updated ASR"): hash in `git log`
