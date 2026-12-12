"""ADR-009: per-run Gemini call counter."""

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from agent import call_counter
from bench.agent_client import classify, is_rate_limited


def test_counts_model_calls_plus_one_embedding_per_procedure_search() -> None:
    got = call_counter.count(4, ["search_procedures", "get_event", "search_procedures"])
    assert got == {"generation_calls": 4, "embedding_calls": 2, "total": 6}
    assert call_counter.count(None, [])["total"] == 0


def test_run_above_the_limit_is_flagged(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    log = tmp_path / "calls.jsonl"
    ok = call_counter.record("r", "s1", 10, [], path=log)
    big = call_counter.record("r", "s2", 61, [], path=log)
    assert not ok["warning"] and big["warning"]
    assert "WARNING (ADR-009)" in capsys.readouterr().err
    lines = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()]
    assert [line["total"] for line in lines] == [10, 61]


def test_calls_today_uses_the_pacific_day(tmp_path: Path) -> None:
    log = tmp_path / "calls.jsonl"
    # 2026-12-13 07:00 UTC is still 2026-12-12 in Pacific time; 09:00 UTC is the 13th.
    call_counter.record("r", "a", 5, [], path=log, now=datetime(2026, 12, 13, 7, tzinfo=UTC))
    call_counter.record("r", "b", 7, [], path=log, now=datetime(2026, 12, 13, 9, tzinfo=UTC))
    assert call_counter.calls_today(log, now=datetime(2026, 12, 12, 20, tzinfo=UTC)) == 5
    assert call_counter.calls_today(log, now=datetime(2026, 12, 13, 12, tzinfo=UTC)) == 7
    assert call_counter.calls_today(tmp_path / "missing.jsonl") == 0


def test_rate_limit_failures_are_classified_apart() -> None:
    err = "The service is receiving too many requests from you"
    assert is_rate_limited(err)
    assert classify(500, {"status": "error"}, False, err) == "rate_limit"
    assert classify(500, {"status": "error"}, False, "boom") == "infrastructure"
    assert classify(200, {"status": "success"}, False) == "agent"
    assert classify(200, {"status": "success"}, True) is None
