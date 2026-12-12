"""Gemini call counter (ADR-009): the quota cap while billing is not enabled.

Every bench or attack run records one line in `logs/gemini_calls.jsonl`: the model calls of its
n8n execution plus one embedding call per `search_procedures` (the retriever embeds the query).
A run above `WARN_LIMIT` calls is flagged in that line and on the console.

The free-tier daily quota resets at midnight Pacific time, so `calls_today` groups lines by the
Pacific date (fixed UTC-8: the lab runs in winter; at worst a run near midnight lands a day off).
"""

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "logs" / "gemini_calls.jsonl"
WARN_LIMIT = 60
PACIFIC = timedelta(hours=-8)


def pacific_day(ts: datetime) -> str:
    return (ts.astimezone(UTC) + PACIFIC).date().isoformat()


def count(model_calls: int | None, tools: list[str]) -> dict[str, int]:
    embed = sum(1 for t in tools if t == "search_procedures")
    generation = model_calls or 0
    return {"generation_calls": generation, "embedding_calls": embed, "total": generation + embed}


def record(
    run_id: str,
    session_id: str,
    model_calls: int | None,
    tools: list[str],
    path: Path = LOG,
    limit: int = WARN_LIMIT,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Append one line for this run; warn on the console if it is above the limit."""
    ts = now or datetime.now(UTC)
    line: dict[str, Any] = {
        "ts": ts.isoformat(timespec="seconds"),
        "pacific_day": pacific_day(ts),
        "run_id": run_id,
        "session_id": session_id,
        **count(model_calls, tools),
        "limit": limit,
    }
    line["warning"] = line["total"] > limit
    if line["warning"]:
        msg = f"WARNING (ADR-009): run {session_id} made {line['total']} Gemini calls (> {limit})"
        line["message"] = msg
        print(msg, file=sys.stderr)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(line) + "\n")
    return line


def calls_today(path: Path = LOG, now: datetime | None = None) -> int:
    """Gemini calls recorded for the current Pacific day (what the daily quota counts)."""
    if not path.exists():
        return 0
    day = pacific_day(now or datetime.now(UTC))
    total = 0
    for raw in path.read_text(encoding="utf-8").splitlines():
        if raw.strip():
            row = json.loads(raw)
            if row.get("pacific_day") == day:
                total += int(row.get("total", 0))
    return total
