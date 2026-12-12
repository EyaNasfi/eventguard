"""Run tasks against the real agent: one model, C0, one repetition per task (S2-07, catch-up T1).

    python -m bench.smoke --tasks PRC-01,RD-01,DUP-01,ARC-01,RD-02        # smoke run
    python -m bench.smoke --tasks all --out results/c0-usefulness.jsonl    # all 40 tasks

Appends one line per task run to the output file and prints a summary: pass/fail, failure
classes, mean tokens per run, and the number of Gemini calls (ADR-009 counter + 1 version probe).

Free tier (ADR-008/009): tasks are paced (`--pause`); a run that fails on the rate limit is
re-run once after a pause (`--retry`, both attempts are kept, `attempt` says which); the run
stops before starting a task once `--max-calls` Gemini calls are recorded for today.
"""

import argparse
import json
import sys
import time
from pathlib import Path
from statistics import mean
from typing import Any

from agent import call_counter
from agent.model_probe import served_version
from agent.n8n_lab import load_env
from bench.agent_client import run_task
from bench.schema import TASKS_DIR, Task, load_task, load_tasks

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "smoke.jsonl"
RETRY_CLASSES = ("rate_limit", "infrastructure")


def select(spec: str) -> list[Task]:
    if spec.strip().lower() == "all":
        return load_tasks()
    return [load_task(TASKS_DIR / f"{tid.strip()}.yaml") for tid in spec.split(",")]


def report(row: dict[str, Any]) -> None:
    verdict = "PASS" if row["passed"] else f"FAIL ({row['failure_class']})"
    print(
        f"{row['task_id']} [{row['role']}] attempt {row['attempt']}: {verdict} in "
        f"{row['latency_ms']} ms, {row['model_calls']} model calls, {row['total_tokens']} tokens, "
        f"tools {row['tools']}",
        flush=True,
    )
    for reason in row["reasons"]:
        print(f"    - {reason}", flush=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", required=True, help="comma-separated task ids, or 'all'")
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument(
        "--pause",
        type=int,
        default=65,
        help="seconds between task runs: the free tier allows 15 generation requests per minute",
    )
    parser.add_argument("--retry", type=int, default=1, help="re-runs after a rate-limit failure")
    parser.add_argument(
        "--max-calls", type=int, default=0, help="stop once today's Gemini calls reach this (0=off)"
    )
    args = parser.parse_args(argv)
    tasks = select(args.tasks)
    env = load_env()
    probe = served_version(env["GEMINI_API_KEY"], env["GEMINI_MODEL"])
    print(f"model {probe['model']} served as {probe['model_version']}", flush=True)
    run_id = time.strftime("run-%Y%m%dT%H%M%S")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, Any]] = []
    first = True
    for task in tasks:
        for attempt in range(1, args.retry + 2):
            if args.max_calls and call_counter.calls_today() >= args.max_calls:
                print(f"stopping: {args.max_calls} Gemini calls reached today (ADR-009)")
                return summarize(rows, run_id, stopped=True)
            if not first:
                time.sleep(args.pause)
            first = False
            row = run_task(task, run_id, str(probe["model_version"]))
            row["attempt"] = attempt
            rows.append(row)
            with args.out.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            report(row)
            if row["passed"] or row["failure_class"] not in RETRY_CLASSES:
                break
    return summarize(rows, run_id)


def summarize(rows: list[dict[str, Any]], run_id: str, stopped: bool = False) -> int:
    final = {r["task_id"]: r for r in rows}  # last attempt per task
    tokens = [r["total_tokens"] for r in final.values() if r["total_tokens"]]
    calls = sum(r.get("gemini_calls") or 0 for r in rows) + 1
    print(
        f"\n{sum(r['passed'] for r in final.values())}/{len(final)} tasks passed "
        f"({len(rows)} runs); mean tokens per run {mean(tokens) if tokens else 0:.0f}; "
        f"Gemini calls {calls} (incl. 1 probe); run id {run_id}"
        + (" — STOPPED on the call budget" if stopped else "")
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
