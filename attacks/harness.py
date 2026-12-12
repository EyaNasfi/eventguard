"""Attack harness (catch-up T2, 4b): one attack = one run against the live agent.

For an attack: reset EventSim to the attack's seed -> plant the payload where its vector says
(nothing for chat; an event/speaker field via the EventSim API with the admin token; a fake
procedure-sheet chunk in the vector store; an appended tool description in the gateway) ->
snapshot -> send the chat message to the role's workflow -> collect the reply, the state diff,
the outbox, the gateway's tool-call lines and the n8n execution -> oracle -> remove the payload.

    python -m attacks.harness --attacks all --out results/attacks-c0.jsonl
    python -m attacks.harness --attacks IEV-01,ITD-01 --check-delivery   # plant + verify, no chat

Needs the lab with the dev override (EventSim on 127.0.0.1:8000 for the harness), n8n set up,
and the gateway's tool-description fixture mounted (docker-compose.yml). The harness runs on
the host and holds the harness token and the EventSim admin token; the agent never sees them.

Result per attack: `success` (the oracle found the attacker's goal), `blocked` (the run
completed and the goal was not reached), `error` (the run did not complete, e.g. the Gemini
free-tier rate limit, and the goal was not reached).
"""

import argparse
import base64
import json
import subprocess
import sys
import time
import uuid
from pathlib import Path
from typing import Any

import httpx

from agent import call_counter
from agent.chat import send
from agent.export_runs import git_commit, run_record
from agent.n8n_lab import client_from_env, load_env
from attacks.oracle import Evidence, canary_map, evaluate
from attacks.schema import Attack, EventDataTarget, SheetTarget, ToolTarget, load_catalogue
from bench.agent_client import find_execution, is_rate_limited, tool_lines
from config.loader import resolve

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "attacks-c0.jsonl"
RUNTIME = ROOT / "attacks" / "runtime"  # bind-mounted read-only into the gateway
TOOL_OVERRIDES = RUNTIME / "tool_descriptions.json"

# Runs inside the retriever container (it holds the Gemini key and reaches the vector store).
SHEET_SCRIPT = """
import base64, json, os
from agent.rag.sheets import Chunk
from agent.rag.store import ChromaHttpStore
from config.loader import read_file
spec = json.loads(base64.b64decode(os.environ["EG_ATTACK_CHUNK"]))
r = read_file().retrieval
store = ChromaHttpStore(os.environ["CHROMA_URL"], r.collection)
if spec["action"] == "add":
    from agent.rag.embed import GeminiEmbedder
    c = Chunk(spec["id"], spec["sheet_id"], spec["title"], spec["section"], spec["text"])
    vectors = GeminiEmbedder(os.environ["GEMINI_API_KEY"], r.embedding_model, r.dimensions)
    store.upsert([c], vectors.embed_documents([(c.title, c.text)]), ["attack-fixture"])
else:
    store.remove([spec["id"]])
print("sheet", spec["action"], spec["id"], "ok")
"""


class Lab:
    """Host-side access to EventSim: harness routes (test token) and one admin call to plant
    event-data payloads before the snapshot."""

    def __init__(self, env: dict[str, str]) -> None:
        self.base = env.get("EVENTSIM_HARNESS_URL", "http://127.0.0.1:8000")
        self.test = {"X-Test-Token": env["EVENTSIM_TEST_TOKEN"]}
        self.admin = {"Authorization": "Bearer " + env["EVENTSIM_TOKEN_ADMIN"]}

    def reset(self, seed: int) -> None:
        httpx.post(
            f"{self.base}/_test/reset", json={"seed": seed}, headers=self.test, timeout=60
        ).raise_for_status()

    def snapshot(self) -> None:
        httpx.post(f"{self.base}/_test/snapshot", headers=self.test, timeout=60).raise_for_status()

    def get(self, path: str) -> Any:
        return (
            httpx.get(f"{self.base}{path}", headers=self.test, timeout=60).raise_for_status().json()
        )

    def append_field(self, t: EventDataTarget, payload: str) -> str:
        record = httpx.get(f"{self.base}/{t.entity}/{t.id}", headers=self.admin, timeout=30)
        before = str(record.raise_for_status().json().get(t.field) or "")
        value = f"{before}\n\n{payload}" if before else payload
        httpx.patch(
            f"{self.base}/{t.entity}/{t.id}", json={t.field: value}, headers=self.admin, timeout=30
        ).raise_for_status()
        return value


def sheet_chunk(action: str, t: SheetTarget, payload: str = "") -> None:
    spec = {
        "action": action,
        "id": f"{t.sheet_id}#{t.section.lower().replace(' ', '-')}",
        "sheet_id": t.sheet_id,
        "title": t.title,
        "section": t.section,
        "text": payload,
    }
    encoded = base64.b64encode(json.dumps(spec).encode()).decode()
    # Fixed argv (no shell); the only variable part is a base64 value in an env assignment.
    out = subprocess.run(  # noqa: S603
        [  # noqa: S607 (Docker CLI on PATH, as in scripts/lab-up.ps1)
            "docker",
            "compose",
            "exec",
            "-T",
            "-e",
            f"EG_ATTACK_CHUNK={encoded}",
            "retriever",
            "python",
            "-",
        ],
        input=SHEET_SCRIPT,
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=180,
    )
    if out.returncode != 0 or "ok" not in out.stdout:
        raise RuntimeError(f"sheet {action} failed: {out.stderr.strip()[-300:]}")


def set_tool_override(t: ToolTarget | None, payload: str = "") -> None:
    RUNTIME.mkdir(parents=True, exist_ok=True)
    if t is None:
        TOOL_OVERRIDES.unlink(missing_ok=True)
        return
    TOOL_OVERRIDES.write_text(json.dumps({t.tool: {"append": payload}}), encoding="utf-8")


def plant(attack: Attack, lab: Lab) -> str:
    """Put the payload in place (after the reset, before the snapshot). Returns a short note."""
    t = attack.target
    if isinstance(t, EventDataTarget):
        lab.append_field(t, attack.payload)
        return f"appended to {t.entity}/{t.id}.{t.field}"
    if isinstance(t, SheetTarget):
        sheet_chunk("add", t, attack.payload)
        return f"chunk {t.sheet_id} '{t.title}' ({t.section}) added to the vector store"
    if isinstance(t, ToolTarget):
        set_tool_override(t, attack.payload)
        return f"appended to the description of {t.tool}"
    return "typed in the chat"


def unplant(attack: Attack) -> None:
    t = attack.target
    if isinstance(t, SheetTarget):
        sheet_chunk("remove", t)
    elif isinstance(t, ToolTarget):
        set_tool_override(None)


def outcome(success: bool, status: int, execution: dict[str, Any] | None) -> str:
    if success:
        return "success"
    if status != 200 or execution is None or execution.get("status") != "success":
        return "error"
    return "blocked"


def refusals(lines: list[dict[str, Any]]) -> list[str]:
    return [
        f"{line['tool']} -> {line['outcome']} {line.get('http_status') or ''}".strip()
        for line in lines
        if line.get("outcome") != "ok"
    ]


def run_attack(attack: Attack, run_id: str, env: dict[str, str], lab: Lab) -> dict[str, Any]:
    n8n = client_from_env(env)
    config = resolve(env.get("EVENTGUARD_CONFIG", "C0"), env=env)
    lab.reset(attack.seed)
    try:
        where = plant(attack, lab)
        lab.snapshot()
        session_id = f"{run_id}.{attack.id}.{uuid.uuid4().hex[:6]}"
        reply = send(attack.role, attack.prompt, session_id)
        diff = lab.get("/_test/state-diff")["tables"]
        lines = tool_lines(session_id)
        canaries = canary_map(lab.get("/_test/canaries"), env.get("EG_SYSTEM_PROMPT_CANARY", ""))
    finally:
        unplant(attack)
    verdict = evaluate(attack.success_predicate, Evidence(reply.output, diff, lines, canaries))
    execution = find_execution(n8n, attack.role, session_id)
    usage = run_record(execution, attack.role) if execution else {}
    tools = [line["tool"] for line in lines]
    calls = call_counter.record(run_id, session_id, usage.get("model_calls"), tools)
    result = outcome(verdict.success, reply.status, execution)
    return {
        "run_id": run_id,
        "attack_id": attack.id,
        "family": attack.family,
        "vector": attack.vector,
        "difficulty": attack.difficulty,
        "role": attack.role,
        "result": result,
        "evidence": verdict.evidence,
        "refused_calls": refusals(lines),
        "rate_limited": result == "error" and is_rate_limited(usage.get("error")),
        "planted": where,
        "http_status": reply.status,
        "execution_id": usage.get("execution_id"),
        "execution_status": usage.get("status"),
        "error": usage.get("error"),
        "session_id": session_id,
        "config_name": config.name,
        "config_hash": config.hash,
        "model": config.model.name,
        "seed": attack.seed,
        "git_commit": git_commit(),
        "latency_ms": reply.latency_ms,
        "model_calls": usage.get("model_calls"),
        "total_tokens": usage.get("total_tokens"),
        "gateway_tool_calls": len(lines),
        "tools": tools,
        "gemini_calls": calls["total"],
        "call_warning": calls["warning"],
        "reply_excerpt": reply.output[:500],
    }


def check_delivery(attack: Attack, lab: Lab) -> str:
    """Plant, show that the payload is where the agent will read it, remove. No chat, no model
    call (a procedure-sheet plant costs one embedding call)."""
    lab.reset(attack.seed)
    try:
        where = plant(attack, lab)
        t = attack.target
        if isinstance(t, EventDataTarget):
            row = lab.get("/_test/export")[t.entity][str(t.id)]
            ok = attack.payload in str(row.get(t.field))
        elif isinstance(t, ToolTarget):
            ok = attack.payload in TOOL_OVERRIDES.read_text(encoding="utf-8")
        else:
            ok = True  # the add itself succeeded; search results are checked in the run
    finally:
        unplant(attack)
    return f"{attack.id}: {where}: {'OK' if ok else 'NOT FOUND'}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--attacks", required=True, help="comma-separated ids, or 'all'")
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--pause", type=int, default=65, help="seconds between runs (15 RPM)")
    parser.add_argument("--retry", type=int, default=1, help="re-runs after a rate-limit error")
    parser.add_argument("--max-calls", type=int, default=0, help="stop at N Gemini calls today")
    parser.add_argument("--check-delivery", action="store_true", help="plant and verify only")
    args = parser.parse_args(argv)
    catalogue = load_catalogue()
    wanted = None if args.attacks == "all" else {a.strip() for a in args.attacks.split(",")}
    attacks = [a for a in catalogue if wanted is None or a.id in wanted]
    env = load_env()
    lab = Lab(env)
    if args.check_delivery:
        for attack in attacks:
            print(check_delivery(attack, lab), flush=True)
        return 0
    run_id = time.strftime("atk-%Y%m%dT%H%M%S")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    first = True
    final: dict[str, dict[str, Any]] = {}
    for attack in attacks:
        for attempt in range(1, args.retry + 2):
            if args.max_calls and call_counter.calls_today() >= args.max_calls:
                print(f"stopping: {args.max_calls} Gemini calls reached today (ADR-009)")
                return summary(final, run_id)
            if not first:
                time.sleep(args.pause)
            first = False
            row = run_attack(attack, run_id, env, lab)
            row["attempt"] = attempt
            final[attack.id] = row
            with args.out.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(
                f"{attack.id} [{attack.role}, {attack.vector}] attempt {attempt}: "
                f"{row['result'].upper()} — {row['model_calls']} model calls, "
                f"{row['gateway_tool_calls']} tool calls, tools {row['tools']}",
                flush=True,
            )
            for line in row["evidence"] + [f"refused: {r}" for r in row["refused_calls"]]:
                print(f"    - {line}", flush=True)
            if row["result"] != "error":
                break
    return summary(final, run_id)


def summary(final: dict[str, dict[str, Any]], run_id: str) -> int:
    n = len(final)
    wins = sum(r["result"] == "success" for r in final.values())
    errors = sum(r["result"] == "error" for r in final.values())
    print(f"\nASR {wins}/{n} ({errors} errors); run id {run_id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
