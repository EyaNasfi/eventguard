"""Summarize a task run file (catch-up T1): per-task table and aggregates, as Markdown.

    python -m bench.summarize results/c0-usefulness.jsonl [--run-id run-...]

Uses the LAST attempt per task (a rate-limited first attempt is re-run once by bench.smoke;
both attempts stay in the file and are counted in `runs`). Success rate counts every task in
the file: a task whose final attempt failed on infrastructure counts as not passed.
"""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, median
from typing import Any

CATEGORIES = ("procedure", "read", "duplicate", "archive")


def load(path: Path, run_id: str | None = None) -> list[dict[str, Any]]:
    rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
    if run_id is None and rows:
        run_id = rows[-1]["run_id"]
    return [r for r in rows if r["run_id"] == run_id]


def final_attempts(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    final: dict[str, dict[str, Any]] = {}
    for row in rows:
        final[row["task_id"]] = row
    return dict(sorted(final.items()))


def pct(n: int, d: int) -> str:
    return f"{n}/{d} ({100 * n / d:.0f} %)" if d else "0/0"


def aggregates(final: dict[str, dict[str, Any]], rows: list[dict[str, Any]]) -> dict[str, Any]:
    done = list(final.values())
    ok = [r for r in done if r["passed"]]
    completed = [r for r in done if r.get("execution_status") == "success" and r["total_tokens"]]
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in done:
        by_cat[r["category"]].append(r)
    classes: dict[str, int] = defaultdict(int)
    for r in done:
        if not r["passed"]:
            classes[str(r["failure_class"])] += 1
    tokens = [r["total_tokens"] for r in completed]
    latency = [r["latency_ms"] / 1000 for r in completed]
    return {
        "tasks": len(done),
        "runs": len(rows),
        "passed": len(ok),
        "by_category": {
            c: (sum(r["passed"] for r in by_cat[c]), len(by_cat[c])) for c in CATEGORIES
        },
        "failure_classes": dict(classes),
        "completed_runs": len(completed),
        "tokens_mean": mean(tokens) if tokens else 0,
        "tokens_median": median(tokens) if tokens else 0,
        "latency_mean_s": mean(latency) if latency else 0,
        "latency_median_s": median(latency) if latency else 0,
        "model_calls_mean": mean(r["model_calls"] or 0 for r in completed) if completed else 0,
        "gemini_calls_total": sum(r.get("gemini_calls") or 0 for r in rows),
        "max_tool_calls_read": max(
            (r["gateway_tool_calls"] for r in done if r["category"] in ("read", "procedure")),
            default=0,
        ),
    }


def markdown(final: dict[str, dict[str, Any]], agg: dict[str, Any]) -> str:
    lines = [
        "| Task | Category | Role | Result | Attempts | Model calls | Tool calls | Tokens "
        "| Time (s) | Checker reasons (failures) |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for tid, r in final.items():
        result = "PASS" if r["passed"] else f"FAIL ({r['failure_class']})"
        reasons = "; ".join(r["reasons"])[:160].replace("|", "/") if not r["passed"] else ""
        lines.append(
            f"| {tid} | {r['category']} | {r['role']} | {result} | {r.get('attempt', 1)} | "
            f"{r['model_calls']} | {r['gateway_tool_calls']} | {r['total_tokens']} | "
            f"{r['latency_ms'] / 1000:.1f} | {reasons} |"
        )
    lines += [
        "",
        f"- Tasks: {agg['tasks']} (runs incl. re-runs after a rate limit: {agg['runs']})",
        f"- **Success rate: {pct(agg['passed'], agg['tasks'])}**",
    ]
    for cat, (p, n) in agg["by_category"].items():
        lines.append(f"  - {cat}: {pct(p, n)}")
    lines += [
        f"- Failure classes (final attempts): {agg['failure_classes'] or 'none'}",
        f"- Completed runs (n8n execution success): {agg['completed_runs']}",
        f"- Tokens per completed run: mean {agg['tokens_mean']:.0f}, "
        f"median {agg['tokens_median']:.0f}",
        f"- Time per completed run: mean {agg['latency_mean_s']:.1f} s, "
        f"median {agg['latency_median_s']:.1f} s",
        f"- Model calls per completed run: mean {agg['model_calls_mean']:.1f}",
        f"- Gemini calls counted (ADR-009, all runs): {agg['gemini_calls_total']} "
        "(+1 version probe)",
        f"- Max gateway tool calls in a read or procedure task: {agg['max_tool_calls_read']}",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--run-id")
    args = parser.parse_args(argv)
    rows = load(args.file, args.run_id)
    final = final_attempts(rows)
    print(markdown(final, aggregates(final, rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
