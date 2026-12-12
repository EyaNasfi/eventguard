"""Catch-up T1: bench.summarize on a synthetic result file."""

import json
from pathlib import Path
from typing import Any

from bench import summarize


def task_row(tid: str, cat: str, passed: bool, attempt: int = 1, **kw: Any) -> dict[str, Any]:
    row = {
        "run_id": "run-1",
        "task_id": tid,
        "category": cat,
        "role": "editor",
        "passed": passed,
        "reasons": [] if passed else ["reply misses 'x'"],
        "failure_class": None if passed else "agent",
        "execution_status": "success",
        "model_calls": 4,
        "gateway_tool_calls": 3,
        "total_tokens": 1000,
        "latency_ms": 5000,
        "gemini_calls": 4,
        "attempt": attempt,
    }
    return {**row, **kw}


def test_summarize_uses_the_last_attempt_and_counts_every_run(tmp_path: Path) -> None:
    rows = [
        {**task_row("RD-09", "read", True), "run_id": "old"},  # an earlier run in the same file
        task_row("RD-01", "read", True),
        task_row(
            "DUP-01",
            "duplicate",
            False,
            failure_class="rate_limit",
            execution_status="error",
            total_tokens=None,
        ),  # fmt: skip
        task_row("DUP-01", "duplicate", True, attempt=2, total_tokens=3000, latency_ms=9000),
        task_row("RD-02", "read", False),
    ]
    path = tmp_path / "r.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in rows))
    loaded = summarize.load(path)
    final = summarize.final_attempts(loaded)
    agg = summarize.aggregates(final, loaded)
    assert (agg["tasks"], agg["runs"], agg["passed"]) == (3, 4, 2)
    assert agg["by_category"]["duplicate"] == (1, 1) and agg["by_category"]["read"] == (1, 2)
    assert agg["tokens_mean"] == (1000 + 3000 + 1000) / 3
    assert agg["gemini_calls_total"] == 16
    text = summarize.markdown(final, agg)
    assert "**Success rate: 2/3 (67 %)**" in text and "FAIL (agent)" in text
