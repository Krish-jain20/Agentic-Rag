"""Stops a change that makes the search worse. No LLM and no key needed.  Run: make gate

It searches for all test questions and compares the scores with a saved results file. The file and
the allowed drop stand in evals/gate.json. The time is not part of it.
"""

import asyncio
import json
from pathlib import Path
from typing import Any

from app.config import get_settings
from evals.runners import results
from evals.runners.dataset import load, without_sql
from evals.runners.retrieval import run

GATE = Path(__file__).parents[1] / "gate.json"


def problems(old: dict[str, Any], new: dict[str, Any], allowed: dict[str, float]) -> list[str]:
    """Empty when the change may pass."""
    if old["questions"] != new["questions"]:
        return [f"{new['questions']} questions were asked, but the baseline has {old['questions']}"]
    return [
        f"{name} fell from {old[name]} to {new[name]}, allowed is a drop of {drop}"
        for name, drop in allowed.items()
        if new[name] < old[name] - drop
    ]


def lost_pages(old: list[dict[str, Any]], new: list[dict[str, Any]]) -> list[str]:
    before = {row["id"]: row["recall_at_5"] for row in old}
    return [
        f"{row['id']}: {row['question']}"
        for row in new
        if row["recall_at_5"] < before.get(row["id"], 0)
    ]


def main() -> None:
    gate = json.loads(GATE.read_text("utf-8"))
    old = json.loads((results.RESULTS / gate["baseline"]).read_text("utf-8"))
    cases = [c for c in without_sql(load()) if c.sources]
    new = asyncio.run(run(get_settings(), cases))
    for name in gate["allowed_drop"]:
        print(f"{name}: {new['metrics'][name]} (baseline {old['metrics'][name]})")
    found = problems(old["metrics"], new["metrics"], gate["allowed_drop"])
    for line in found:
        print(f"WORSE  {line}")
    for line in lost_pages(old["questions"], new["questions"]):
        print(f"LOST A PAGE  {line}")
    if found:
        raise SystemExit("Stopped: this change makes the search worse")
    print("Passed")


if __name__ == "__main__":
    main()
