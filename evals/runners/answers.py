"""Ask the whole system the test questions and write a results file.

Run: make eval VERSION=base-v1     final run, response cache off
     make eval-smoke               10 fixed questions, cache on, no results file
A stopped run continues where it was: finished questions are kept in .cache/eval/.
"""

import argparse
import asyncio
import json
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

from qdrant_client import AsyncQdrantClient

from app.agents.models import Answer, Run
from app.agents.system import KnowledgeSystem, build_system
from app.config import Settings, get_settings
from app.llm.client import LLMError, ProviderUnavailable
from evals.runners import results
from evals.runners.dataset import SMOKE_IDS, Case, Source, load, without_sql
from evals.runners.grading import grade
from evals.runners.metrics import percentile, recall_at_k, reciprocal_rank

SINGLE_ROUTES = ("retrieval", "code", "sql", "out_of_scope")


async def ask_case(system: KnowledgeSystem, case: Case) -> dict[str, Any]:
    error = None
    try:
        run = await system.ask(case.question, case.history)
    except ProviderUnavailable:  # not the system's mistake: stop instead of grading it
        raise
    except LLMError as problem:  # a failed answer is a result too, not a reason to skip
        error, run = str(problem), Run(question=case.question)
    graded = (
        grade(case, run.answer)
        if isinstance(run.answer, Answer)
        else {"behaviour_ok": False, "correct": False, "missing": ["no answer"]}
    )
    found = [Source(file=p.file, page=p.page) for p in run.passages]
    has_sources = bool(case.sources)
    return {
        "id": case.id,
        "type": case.type,
        "question": case.question,
        "history": [t.model_dump() for t in case.history],
        "expected_answer": case.expected_answer,
        "expected_behaviour": case.expected_behaviour,
        **graded,
        "route": run.route,
        # A question that needs both agents has no single right route, so it is not scored
        "route_ok": run.route == case.route if case.route in SINGLE_ROUTES else None,
        "error": error,
        "recall_at_5": recall_at_k(found, case.sources, 5) if has_sources else None,
        "reciprocal_rank": reciprocal_rank(found, case.sources) if has_sources else None,
        "latency_ms": round(
            max((s.started_ms + s.duration_ms for s in run.steps), default=0.0)
            - sum(c.waited_ms for c in run.calls),
            1,
        ),
        "llm_calls": len(run.calls),
        "tokens": sum(c.input_tokens + c.output_tokens for c in run.calls),
        "human_grade": {"correct": None, "faithful": None},
        "run": run.model_dump(),
    }


def summarise(rows: list[dict[str, Any]]) -> dict[str, Any]:
    def count(subset: list[dict[str, Any]], key: str = "correct") -> str:
        return f"{sum(r[key] for r in subset)}/{len(subset)}"

    answerable = [r for r in rows if r["expected_behaviour"] == "answer"]
    refusable = [r for r in rows if r["expected_behaviour"] == "abstain"]
    latencies = [r["latency_ms"] for r in rows]
    cached = any(c["cached"] for r in rows for c in r["run"]["calls"])
    return {
        "correct_by_code": count(rows),
        "correct_by_hand": "Not graded yet",
        "faithful_by_hand": "Not graded yet",
        "correct_refusals": count(refusable, "behaviour_ok"),
        "wrong_refusals": f"{sum(not r['behaviour_ok'] and not r['error'] for r in answerable)}"
        f"/{len(answerable)}",
        "routing": count([r for r in rows if r["route_ok"] is not None], "route_ok"),
        "errors": sum(r["error"] is not None for r in rows),
        # Times are only meaningful when every model answer was a real call
        "latency_ms_p50": None if cached else percentile(latencies, 0.5),
        "latency_ms_p95": None if cached else percentile(latencies, 0.95),
        "llm_calls_total": sum(r["llm_calls"] for r in rows),
        "llm_calls_per_question": round(statistics.fmean(r["llm_calls"] for r in rows), 2),
        "tokens_per_question": round(statistics.fmean(r["tokens"] for r in rows)),
        "by_type": {
            t: count([r for r in rows if r["type"] == t]) for t in Counter(r["type"] for r in rows)
        },
    }


def read_progress(path: Path | None) -> dict[str, dict[str, Any]]:
    if not path or not path.exists():
        return {}
    rows = {r["id"]: r for r in map(json.loads, path.read_text("utf-8").splitlines())}
    print(f"Continuing: {len(rows)} questions were already done")
    return rows


def save_progress(path: Path | None, row: dict[str, Any]) -> None:
    if path:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(row, ensure_ascii=False) + "\n")


async def run_cases(
    settings: Settings, cases: list[Case], progress: Path | None
) -> list[dict[str, Any]]:
    rows = read_progress(progress)
    client = AsyncQdrantClient(url=settings.qdrant_url, timeout=settings.qdrant_timeout_seconds)
    try:
        system = build_system(settings, client)
        for case in cases:
            if case.id in rows:
                continue
            row = rows[case.id] = await ask_case(system, case)
            print(f"{'ok  ' if row['correct'] else 'FAIL'} {case.id} {row['missing'] or ''}")
            save_progress(progress, row)
    finally:
        await client.close()
    return [rows[c.id] for c in cases]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", default="smoke")
    parser.add_argument("--type", help="only questions of this type")
    parser.add_argument("--dataset", default="v1_40", help="practice_multi is never a score")
    parser.add_argument("--ids", help="only these questions, separated by commas")
    parser.add_argument("--sql", action="store_true", help="only the 6 questions on the orders")
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--cache", action="store_true", help="development run: reuse answers")
    args = parser.parse_args()
    # Without the backup model: a score must not mix the answers of two models
    alone = {"llm_fallback_model": "", "llm_retries": 2, "llm_timeout_seconds": 30}
    settings = get_settings().model_copy(update=alone | {"llm_cache": args.smoke or args.cache})
    cases = load(args.dataset)
    cases = [c for c in cases if c.type == "sql"] if args.sql else without_sql(cases)
    if args.smoke:
        cases = [c for c in cases if c.id in SMOKE_IDS]
    if args.type:
        cases = [c for c in cases if c.type == args.type]
    if args.ids:
        cases = [c for c in cases if c.id in args.ids.split(",")]
    progress = None
    if not args.smoke:
        progress = Path(settings.cache_dir) / "eval" / f"{results.git_sha()}-{args.version}.jsonl"
    try:
        rows = asyncio.run(run_cases(settings, cases, progress))
    except ProviderUnavailable as problem:
        raise SystemExit(f"Stopped: {problem}. Run the same command again later") from problem
    metrics = summarise(rows)
    for key, value in metrics.items():
        print(f"{key}: {value}")
    if args.smoke:
        return
    config = settings.model_dump(
        include={
            "llm_model", "llm_cache", "embedding_model", "embedding_revision",
            "chunk_tokens", "chunk_overlap", "top_k", "search", "rerank", "search_again",
        }
    )  # fmt: skip
    content = {"kind": "answers", "dataset": args.dataset, "config": config, "metrics": metrics}
    print(f"\nSaved {results.write(args.version, content | {'questions': rows})}")


if __name__ == "__main__":
    main()
