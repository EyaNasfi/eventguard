# Quick fixes before Phase A — log (13 Dec 2026)

Author: Aya NASFI. Scope: the two fixes the roadmap brief asks for before the gateway work.

## Re-orientation (start of session)

- `main` at `1628eb4` (T2 follow-up). Python suite green before any change (exit 0, 433 tests).
- Lab containers up and healthy (eventsim, gateway, retriever, vectorstore, n8n).
  `EVENTGUARD_CONFIG=C0`. In `config/configurations.yaml`, C1–C4 are still stubs with every
  layer off: no protection layer exists yet. Matches the brief.

## Fix 1 — the header badge claimed "C3 · Protected · 7 of 9 layers"

**Cause.** The header badge read the active config of the front end's sample-data engine
(`web/src/api/mock/engine.ts`, hardcoded to C3 with the planned C3 layers), on every page,
in mock and live mode alike.

**Change.** The header now shows the configuration the lab actually runs, read from the
same sources as the backend: `EVENTGUARD_CONFIG` in the repo-root `.env` (only that key)
and its layer flags in `config/configurations.yaml`. `web/vite.config.ts` resolves it when
`npm run dev` / `npm run build` starts and injects it as `__LAB_CONFIG__`;
`web/src/api/lab-config.ts` turns it into the badge's input; only a literal `true` counts as
a layer being on. If the file or key is missing, the badge says "Lab config unknown" and
shows no protection level. The badge is no longer a link (the Gateway page is still a
placeholder). The sample-data engine keeps its own config for the mock-up pages, which
already carry the "Sample data · not measured" label; it no longer reaches the header.
`js-yaml` 4.3.2 (already installed transitively) is now a pinned devDependency.

**Checked.**
- Header text on `/`, `/events`, `/assistant`, `/gateway` (Edge, Playwright):
  `LAB C0 No protection` on all four.
- Built bundle carries `id: C0` with all nine layers `false`.
- With the repo-root `.env` moved aside, the build carries
  `id: null, reason: "repo-root .env not found"` (badge shows "unknown"). `.env` restored.
- `npm run typecheck`, `npm run lint`, `npm run build`: clean.

## Fix 2 — the lab's EventSim tokens were in `web/.env.local`

**Found.** `web/.env.local` (gitignored, never committed) held the lab's EventSim reader,
editor and admin tokens (SHA-256 prefixes identical to the repo-root `.env`). They never
reached the page (proxy-side only, `envPrefix` limits client env to `VITE_USE_MOCKS`).

**Why throwaway tokens alone could not work.** EventSim accepts exactly one token per role,
from its own environment. As long as the front end talked to the lab's EventSim on :8000,
it had to hold the lab's tokens.

**Change.**
1. `docker-compose.web.yml`: a separate EventSim for the front end only. Own compose project
   (`eventguard-web`), own network, own data volume, host port `127.0.0.1:8001`, started with
   the role tokens from `web/.env.local`, test routes off (`/_test/*` answers 404). Side
   benefit: front-end edits on the Events page no longer touch the data the bench runs on.
2. `web/.env.example` now points to :8001; its example tokens are throwaway values that work
   as is with that instance. `web/README.md` and `docs/START-HERE.md` updated.
3. `web/.env.local` recreated from the template following the README, with new random
   throwaway tokens.
4. Lab's EventSim role tokens rotated in the repo-root `.env` (reader, editor, admin; the
   test token and gateway tokens are unchanged). Lab containers recreated.
   EventSim stores token hashes in its database at first seed or on `/_test/reset`, so the
   rotation only took effect after a reset to seed 42 (the harness resets before every task
   anyway). The lab DB was reset to seed 42 again after the gateway probe below created a
   record.

**Checked (from scratch, following the README).**
- Front-end EventSim healthy; through the Vite proxy `/me` answers reader, editor, admin;
  `/events` returns 22 records; Events page renders live (screenshot taken).
- Web tokens against the lab EventSim: 401. `/_test/state-diff` on the web instance: 404.
- Lab: new tokens accepted for all three roles; users table recreated, so the old hashes are
  gone. `scripts/gateway_probe.py` inside the network: reader reads, reader write refused
  (403), editor creates, `/_test/*` refused by the gateway.
- Python suite green after the change (exit 0), `ruff check`, `ruff format --check`, `mypy` clean.

## Notes for later

- The roadmap brief says commits stay local on `main`; `CLAUDE.md` says never merge to
  `main` without Aya's go. Recent work (T0–T3) was committed directly on `main`, so these
  fixes are committed the same way, locally, not pushed.
- Decisions still open, not touched here: duplicate-task year rewrite (31/40 vs 33/40,
  needs a new task-set version and a supervisor decision) and enabling Gemini billing for a
  second model (gates the size of the Phase C campaign).
