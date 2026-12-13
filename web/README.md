# EventGuard web UI

React + Vite + TypeScript (strict) + Tailwind CSS + React Router. Dark operations console for the EventGuard lab. All data is fictional.

## Run

```powershell
$env:Path = "C:\Program Files\nodejs;$env:Path"   # if npm is not on PATH
cd web
npm install
npm run dev          # http://localhost:5173
npm run typecheck; npm run lint; npm run build
```

### Mock mode (default)

`VITE_USE_MOCKS=true` (or no `web/.env.local`). Every page runs on bundled fictional data: a copy of EventSim seed 42 plus a scripted demo agent. The **Demo guide** in the top bar replays the jury script (normal task on C3, attack on C0, same attack blocked on C3).

### Live mode (Events against a real EventSim)

The front end gets its **own** EventSim (`docker-compose.web.yml`, host port 8001): a separate compose project with its own network and data, started with the throwaway tokens from `web/.env.local`. It shares nothing with the lab, so the lab's tokens never go in `web/.env.local` and front-end edits never touch the data the bench runs against.

1. Copy `web/.env.example` to `web/.env.local` and set `VITE_USE_MOCKS=false`. The example tokens already work; you can replace them with any other throwaway values.
2. From the repo root, start the front-end EventSim with those tokens:
   `docker compose -f docker-compose.web.yml --env-file web/.env.local up -d --build --wait`
3. `npm run dev`. The Events page now reads and archives on that EventSim (seed 42). The other pages keep their "Sample data · not measured" label, and the demo controls are hidden.

Stop it with `docker compose -f docker-compose.web.yml --env-file web/.env.local down` (add `-v` to reset its data).

> **Local development only.** By Vite convention, `VITE_*` values can end up in the browser bundle. This project limits that: client code never reads the tokens, `envPrefix` in `vite.config.ts` only exposes `VITE_USE_MOCKS`, and the tokens are attached server-side by the dev proxy. The proxy only exists in `npm run dev`. Never put the lab's tokens here, and never deploy a build that was configured with tokens.

### Header badge

The header shows the configuration **the lab runs**: `EVENTGUARD_CONFIG` from the repo-root `.env` and its layer flags in `config/configurations.yaml`, read by `vite.config.ts` when `npm run dev` or `npm run build` starts (restart after changing it). Only that key is read from `.env`. If either is missing it shows "Lab config unknown", never a protection level. The sample-data engine's own config (used by the Assistant, Approvals and Audit mock-ups) never reaches the header.

The EventSim test-only routes and their token are never used by the front end.

## Layout

| Path | What |
|---|---|
| `src/api/types.ts` | The data contract (EventSim types mirror `eventsim/models.py`; gateway-side types are a proposal) |
| `src/api/live.ts` | Real EventSim calls (through the `/eventsim` dev proxy) |
| `src/api/mock/` | Fictional data and the scripted demo engine |
| `src/components/ui/` | Base components; `status.ts` is the single state vocabulary |
| `src/components/agent/` | Cue sheet, preview card, untrusted-text frame |
| `src/pages/` | One file per page; Gateway, Attack lab and Results are paused ("coming later") |
| `/dev/components` | Component gallery |

Status of each page, the live-mode checks and the endpoints still needed: `docs/frontend/status.md`.
