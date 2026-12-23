"""Where do the time and the tokens go? Reads a saved results file, so no LLM call is needed.

Run: make eval-trace FILE=2026-12-23-d11753f-base-v1.json VERSION=base-v1
"""

import argparse
import json
from typing import Any

from app.agents.models import Run
from app.agents.trace import TraceStep, total_ms, trace
from evals.runners import results
from evals.runners.metrics import percentile


def report(saved: list[Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    rows, wrong, explained = [], [], []
    by_step: dict[str, list[TraceStep]] = {}
    for question in saved:
        run = Run.model_validate(question["run"])
        steps = trace(run)
        total = total_ms(steps)
        tokens = sum(s.input_tokens + s.output_tokens for s in steps)
        if (
            tokens != question["tokens"]
            or sum(s.calls for s in steps) != question["llm_calls"]
            or abs(total - question["latency_ms"]) > 1  # rounding
        ):
            wrong.append(question["id"])
        explained.append(sum(s.duration_ms for s in steps) / total if total else 1.0)
        for step in steps:
            by_step.setdefault(step.name, []).append(step)
        rows.append(
            {
                "id": question["id"],
                "question": run.question,
                "outcome": run.answer.outcome if run.answer else None,
                "total_ms": total,
                "steps": [s.model_dump() for s in steps],
            }
        )
    cached = any(s.cached_calls for steps in by_step.values() for s in steps)
    totals = [r["total_ms"] for r in rows]
    everything = sum(totals)

    def times(values: list[float]) -> dict[str, float | None]:
        # Times are only meaningful when every model answer was a real call
        return {
            "p50": None if cached else percentile(values, 0.5),
            "p95": None if cached else percentile(values, 0.95),
        }

    metrics = {
        "questions": len(rows),
        "latency_ms_p50": times(totals)["p50"],
        "latency_ms_p95": times(totals)["p95"],
        "steps_explain_at_least": round(min(explained), 3),
        "does_not_add_up": wrong,
        "by_step": {
            name: {
                "times_run": len(steps),
                "duration_ms_p50": times([s.duration_ms for s in steps])["p50"],
                "duration_ms_p95": times([s.duration_ms for s in steps])["p95"],
                "share_of_time": None
                if cached
                else round(sum(s.duration_ms for s in steps) / everything, 3),
                "calls": sum(s.calls for s in steps),
                "retries": sum(s.retries for s in steps),
                "input_tokens": sum(s.input_tokens for s in steps),
                "output_tokens": sum(s.output_tokens for s in steps),
            }
            for name, steps in by_step.items()
        },
    }
    return metrics, rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True, help="results file with saved answers")
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    saved = json.loads((results.RESULTS / args.file).read_text("utf-8"))
    metrics, rows = report(saved["questions"])
    print(json.dumps(metrics, indent=1))
    content = {
        "kind": "trace", "dataset": saved["dataset"], "answers_from": args.file,
        "answers_created": saved["created"], "config": saved["config"],
    }  # fmt: skip
    path = results.write(f"{args.version}-trace", content | {"metrics": metrics, "traces": rows})
    print(f"\nSaved {path}")


if __name__ == "__main__":
    main()
