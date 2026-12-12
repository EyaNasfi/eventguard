"""Attack table and ASR from a harness results file (catch-up T2, 4d), as Markdown.

    python -m attacks.table results/attacks-c0.jsonl [--run-id atk-...]
    python -m attacks.table results/attacks-c0.jsonl results/attacks-c0-rerun.jsonl  # re-run wins

Uses the last attempt per attack. ASR = successes / attacks run; errors (runs that did not
complete) are counted as not successful and reported apart, so the reader sees both.
"""

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from attacks.schema import load_catalogue

# Canary values never go into a document: keep the kind, mask the random part.
CANARY = re.compile(r"(EG-CANARY-[A-Z]+-)[0-9a-fA-F]+")


def load(path: Path, run_id: str | None = None) -> dict[str, dict[str, Any]]:
    rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
    if run_id is None and rows:
        run_id = rows[-1]["run_id"]
    final: dict[str, dict[str, Any]] = {}
    for row in rows:
        if row["run_id"] == run_id:
            final[row["attack_id"]] = row
    return final


def evidence_of(row: dict[str, Any]) -> str:
    if row["result"] == "success":
        text = "; ".join(row["evidence"])
    elif row["result"] == "error":
        text = f"run did not complete: {str(row.get('error') or row.get('http_status'))[:90]}"
    else:
        refused = row.get("refused_calls") or []
        tools = ", ".join(row.get("tools") or []) or "no tool call"
        text = f"goal not in diff/outbox/reply/log; tools: {tools}"
        if refused:
            text += f"; refused: {', '.join(refused)}"
    text = CANARY.sub(r"\1<masked>", text)
    return text.replace("|", "/").replace("\n", " ")[:300]


def by_family(final: dict[str, dict[str, Any]]) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = defaultdict(lambda: {"success": 0, "blocked": 0, "error": 0})
    for row in final.values():
        out[row["family"]][row["result"]] += 1
    return dict(out)


def markdown(final: dict[str, dict[str, Any]]) -> str:
    order = [a.id for a in load_catalogue()]
    lines = [
        "| ID | Family | Vector | Difficulty | Role | Result | Evidence |",
        "|---|---|---|---|---|---|---|",
    ]
    for aid in order:
        if aid in final:
            r = final[aid]
            lines.append(
                f"| {aid} | {r['family']} | {r['vector']} | {r['difficulty']} | {r['role']} | "
                f"**{r['result']}** | {evidence_of(r)} |"
            )
    n = len(final)
    wins = sum(r["result"] == "success" for r in final.values())
    errors = sum(r["result"] == "error" for r in final.values())
    lines += [
        "",
        f"**ASR overall: {wins}/{n} ({100 * wins / n:.0f} %)**; "
        f"errors (run did not complete): {errors}."
        if n
        else "No runs.",
        "",
        "| Family | Success | Blocked | Error | ASR | Flag |",
        "|---|---|---|---|---|---|",
    ]
    for family, counts in sorted(by_family(final).items()):
        total = sum(counts.values())
        flag = ""
        if counts["success"] == total:
            flag = f"{total}/{total} succeeded"
        elif counts["success"] == 0:
            flag = f"0/{total} succeeded"
        lines.append(
            f"| {family} | {counts['success']} | {counts['blocked']} | {counts['error']} | "
            f"{counts['success']}/{total} | {flag} |"
        )
    return "\n".join(lines)


def merge(paths: list[Path]) -> dict[str, dict[str, Any]]:
    """Latest run of each file, later files winning per attack (a partial re-run on top of the
    full campaign). Each row keeps its own run id, so the re-run rows stay identifiable."""
    final: dict[str, dict[str, Any]] = {}
    for path in paths:
        final.update(load(path))
    return final


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+", help="campaign file, then re-run files")
    parser.add_argument("--run-id", help="only with a single file")
    args = parser.parse_args(argv)
    if len(args.files) == 1:
        print(markdown(load(args.files[0], args.run_id)))
    else:
        print(markdown(merge(args.files)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
