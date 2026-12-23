"""Score the search alone: no LLM and no key needed.

Run: make eval-retrieval VERSION=base SEARCH=dense RERANK=false
Follow-up questions are searched as they are, until the query rewriter arrives in B5.
"""

import argparse
import asyncio
import statistics
import time
from typing import Any

from qdrant_client import AsyncQdrantClient

from app.config import Settings, get_settings
from app.retrieval.build import build_retriever
from app.retrieval.store import Retriever
from evals.runners import results
from evals.runners.dataset import SMOKE_IDS, Case, Source, load, without_sql
from evals.runners.metrics import percentile, precision_at_k, recall_at_k, reciprocal_rank

K = 5
DEPTH = 10  # results looked at for the reciprocal rank


async def score_case(retriever: Retriever, case: Case) -> dict[str, Any]:
    start = time.perf_counter()
    passages = await retriever.search(case.question, k=DEPTH)
    seconds = time.perf_counter() - start
    found = [Source(file=p.file, page=p.page) for p in passages]
    return {
        "id": case.id,
        "type": case.type,
        "question": case.question,
        "expected": [s.model_dump() for s in case.sources],
        "found": [p.model_dump(exclude={"text"}) for p in passages],
        "recall_at_5": recall_at_k(found, case.sources, K),
        "precision_at_5": precision_at_k(found, case.sources, K),
        "reciprocal_rank": reciprocal_rank(found, case.sources),
        "latency_ms": round(seconds * 1000, 1),
    }


def summarise(rows: list[dict[str, Any]]) -> dict[str, Any]:
    def mean(key: str, subset: list[dict[str, Any]]) -> float:
        return round(statistics.fmean(r[key] for r in subset), 4)

    latencies = [r["latency_ms"] for r in rows]
    return {
        "questions": len(rows),
        "recall_at_5": mean("recall_at_5", rows),
        "all_pages_found": sum(r["recall_at_5"] == 1 for r in rows),
        "mrr": mean("reciprocal_rank", rows),
        "precision_at_5": mean("precision_at_5", rows),
        "latency_ms_p50": percentile(latencies, 0.5),
        "latency_ms_p95": percentile(latencies, 0.95),
        "by_type": {
            t: {
                "questions": len(group),
                "recall_at_5": mean("recall_at_5", group),
                "mrr": mean("reciprocal_rank", group),
            }
            for t in dict.fromkeys(r["type"] for r in rows)
            if (group := [r for r in rows if r["type"] == t])
        },
    }


async def run(settings: Settings, cases: list[Case]) -> dict[str, Any]:
    client = AsyncQdrantClient(url=settings.qdrant_url, timeout=settings.qdrant_timeout_seconds)
    try:
        retriever = build_retriever(settings, client)
        await retriever.search("warm up", k=1)  # the first call loads the model
        rows = [await score_case(retriever, case) for case in cases]
    finally:
        await client.close()
    return {"metrics": summarise(rows), "questions": rows}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--smoke", action="store_true", help="10 fixed questions, no results file")
    args = parser.parse_args()
    settings = get_settings()
    # Questions without a source page cannot be scored for retrieval
    cases = [c for c in without_sql(load()) if c.sources]
    if args.smoke:
        cases = [c for c in cases if c.id in SMOKE_IDS]
    content = asyncio.run(run(settings, cases))
    for key, value in content["metrics"].items():
        print(f"{key}: {value}")
    if args.smoke:
        return
    config = settings.model_dump(
        include={"embedding_model", "embedding_revision", "chunk_tokens", "chunk_overlap"}
        | {"search", "rerank"}
        | ({"search_depth", "rrf_k"} if settings.search == "hybrid" else set())
        | ({"rerank_model", "rerank_revision", "rerank_depth"} if settings.rerank else set())
    )
    path = results.write(
        f"{args.version}-retrieval",
        {"kind": "retrieval", "dataset": "v1_40", "config": config} | content,
    )
    print(f"\nSaved {path}")


if __name__ == "__main__":
    main()
