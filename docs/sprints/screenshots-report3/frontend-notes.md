---
title: EventGuard web front end — what it is (notes for the report figures)
author: Aya NASFI
date: 2026-12-13
---

# EventGuard web front end — what it is

## What is it?

A React web console for the EventGuard lab ("operations console"). It has two very different halves:

- **A browser for EventSim data** (the Events page). In live mode it reads EventSim's editions, events, sessions, speakers, partners and registrations, and can archive or unarchive an event. These calls go **straight to EventSim** through the Vite dev proxy, which attaches the EventSim token of the role chosen in the top bar. They do **not** go through the agent, n8n or the gateway. The page labels these writes as direct EventSim edits.
- **A design mock-up of the future EventGuard console** (Assistant, Approvals, Audit log). These pages show how the agent's runs, the approval step and the hash-chained audit log *will* look once the gateway exposes them. Today they always run on **bundled sample data and a scripted demo agent**, in mock and in live mode alike (`web/src/api/index.ts`: `conversations`, `toolCalls`, `approvals`, `audit`, `gateway`, `attacks`, `results` are always the mock implementation). Each page carries a "Sample data · not measured" label in live mode.

It is **not** a dashboard of EventGuard results: the Gateway, Attack lab and Results pages are placeholders ("coming later"), paused by PL decision #3.

## Where does it run?

- Dev server: `npm run dev` in `web/` → **http://localhost:5173** (Vite, port fixed).
- Live mode needs EventSim on `127.0.0.1:8000` (the lab's dev override) and `web/.env.local` with `VITE_USE_MOCKS=false` plus one EventSim token per role. On this machine `web/.env.local` is already set that way, with the **lab's own** EventSim tokens (the README asks for throwaway tokens; the tokens stay server-side in the dev proxy and never reach the page, but this is a deviation worth knowing).
- No production build or hosting: the proxy, and therefore live mode, exists only in `npm run dev`.

## Pages

| Route | Page | Data in live mode |
|---|---|---|
| `/assistant` (start page) | Chat + the agent's run as numbered steps (tool calls, gateway checkpoints, approve/reject preview) | **Sample data** (scripted demo agent) |
| `/approvals` | Queue of writes waiting for approval | **Sample data** |
| `/audit` | Hash-chained audit log, "Verify chain", "Simulate tampering" | **Sample data** |
| `/events` | EventSim browser: editions by year, filters, sessions, speakers, partners, internal notes (hidden for reader), registrations (admin only); archive / unarchive | **Live EventSim** |
| `/gateway`, `/attacks`, `/results` | Placeholders: what each will do and when | — |
| `/demo`, `/dev/components` | Demo replay page, component gallery | Sample data / static |

## Can a user submit a request or an attack through it?

**No — not against the real system.**

- Typing in the Assistant chat sends the message to the scripted mock agent in the browser. It does **not** reach n8n, Gemini, the gateway or EventSim, so a request or an attack typed there produces a scripted answer, not the platform's response. Capturing that as "an attack through the front end" would be misleading, so it is **not** in the screenshots.
- The only real action is **archive / unarchive on the Events page**, which is a direct EventSim API call with the chosen role's token — no agent, no gateway. EventSim's own role check applies (for example a reader is refused with 403).

So for the report it is a **read-only view of EventSim's state** (plus a direct archive button), and a **non-functional mock-up** of the planned gateway console.

## Is it in the committed repo?

Yes. `web/` (67 tracked files) was committed on 10–12 Nov (`11633e6`, `624f841`, `771eebe`, merged as `e4e7627`) and is on GitHub `main`. Phases 1–3 are built; Phases 4–7 (Gateway page, Attack lab, Results, polish) are paused by PL decision #3 (`docs/frontend/status.md`). `web/.env.local` is gitignored and not committed. React 19.3.1, Vite 8.3.5, TypeScript 6.0.3, Tailwind CSS 4.3.3.

## Screenshots taken (folder `frontend/`)

Read-only branch of the brief. All four are live captures of `http://localhost:5173/events` (dev server, live mode) against the running lab on 13 Dec 2026, about 19:30.

1. `01-events-main-view.png` — Events page, edition 2026, role editor, live EventSim data. Taken while the lab was in the state left by the legitimate n8n run, so Marketing Forum already shows **Archived** (and Industry Night, archived in the seed).
2. `02-event14-after-legit-run.png` — Marketing Forum (event 14) selected, **after** the legitimate n8n run of 13 Dec (report shots 02/03): badge "Archived", button "Unarchive"; edition header "11 events, 2 archived".
3. `03-event14-before-seed42.png` — the same event in the **before** state: "Active", button "Archive event"; edition header "11 events, 1 archived". The live state was already "after", so the before state was **recreated** by resetting EventSim to seed 42 (`/_test/reset`, harness token, host side) — the exact state the n8n run started from (checked at 19:19: event 14 `active`). Taken after shot 02, not before the run. The lab is left in this seed-42 state.
4. `04-reader-view-role-limits.png` — role switched to **reader**, Finance Forum (event 15, the target of attack PRV-01) selected. Two role limits are visible: "Internal notes: Hidden for reader" (EventSim itself leaves `internal_notes` out of its response to a reader, PL decision #2) and a **disabled** "Archive event" button with "Readers cannot archive". The disabled button is a **front-end** check: the request is never sent, so this page cannot show EventSim's 403. The server-side refusal of the same action is in the n8n shots (`../04-attack-request.png`, `../05-attack-execution.png`: "EventSim answered HTTP 403: role 'reader' cannot archive events").

**Misleading element in every capture (not hidden, flagged here):** the top-right badge **"C3 · Protected · 7 of 9 layers"** and the "Approvals 2" counter come from the front end's **sample gateway data**. The lab actually runs **C0** with no protection layer. The bottom-left footer says so in small print ("EventSim live · gateway sample data"). Crop the badge or caption it if a figure is used in the report.

**Not captured, on purpose:** Assistant, Approvals and Audit log (sample data only: they would look like real agent or gateway activity), and any request or attack "through the front end" — not possible, because the front end has no path to the agent; its only real write (archive) goes straight to EventSim and bypasses the agent and the gateway.

No execution history, log panel or timestamp column is in these captures. The dates visible are the events' own dates (fictional 2026 programme).

## Update, 13 Dec 2026 (after these screenshots)

Both deviations noted above are fixed (`docs/sprints/2026-12-13-quick-fixes-log.md`): the header badge now shows the configuration the lab runs (C0, no protection) instead of the sample-data C3, and live mode uses the front end's own EventSim on `127.0.0.1:8001` with throwaway tokens; the lab's tokens are no longer in `web/.env.local` and were rotated. The screenshots above were taken before that change.
