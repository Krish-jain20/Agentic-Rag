"""How did the search get to its five passages? Ranks of every list, for saved runs.

Run: make eval-ranks VERSION=pipeline

The saved runs hold only the final passages. This repeats their searches, which needs no model
call, and checks that the final passages are the same as in the saved run.
"""

import argparse
import asyncio
import json
from typing import Any, Protocol

from qdrant_client import AsyncQdrantClient

from app.config import get_settings
from app.retrieval.embedder import LocalEmbedder
from app.retrieval.reranker import LocalScorer, Scorer
from app.retrieval.store import HybridRetriever, Passage, merge
from evals.runners import results

# Saved run and question: a plain one, an exact product code, two versions of a policy, no answer
RUNS = [
    ("2026-12-23-995485e-u5-after.json", "fact-01"),
    ("2026-12-23-995485e-u5-after.json", "code-01"),
    ("2026-12-23-995485e-u5-after.json", "version-02"),
    ("2026-12-23-bc9b35e-u3-again.json", "none-02"),
]


class TwoLists(Protocol):
    async def lists(self, query: str, k: int) -> list[list[Passage]]: ...


def places(passages: list[Passage]) -> list[dict[str, Any]]:
    return [{"chunk_id": p.chunk_id, "score": round(p.score, 6)} for p in passages]


async def follow(
    query: str,
    recorded: list[str],
    first: TwoLists,
    scorer: Scorer,
    *,
    rrf_k: int,
    depth: int,
    keep: int,
) -> dict[str, Any]:
    dense, words = await first.lists(query, depth)
    merged = merge([dense, words], rrf_k)[:depth]
    scores = await scorer.score(query, [p.text for p in merged])
    scored = [p.model_copy(update={"score": s}) for p, s in zip(merged, scores, strict=True)]
    reranked = sorted(scored, key=lambda p: p.score, reverse=True)
    return {
        "query": query,
        "dense": places(dense),
        "words": places(words),
        "merged": places(merged),
        "reranked": places(reranked),
        "kept": keep,
        "same_as_recorded": [p.chunk_id for p in reranked[:keep]] == recorded,
        "passages": {
            p.chunk_id: p.model_dump(include={"file", "page", "text"}) for p in [*dense, *words]
        },
    }


async def run() -> list[dict[str, Any]]:
    settings = get_settings()
    client = AsyncQdrantClient(url=settings.qdrant_url, timeout=settings.qdrant_timeout_seconds)
    embedder = LocalEmbedder(settings.embedding_model, settings.embedding_revision)
    first = HybridRetriever(
        client, settings.collection, embedder, settings.search_depth, settings.rrf_k
    )
    scorer = LocalScorer(settings.rerank_model, settings.rerank_revision)
    rows = []
    try:
        for name, case_id in RUNS:
            saved = json.loads((results.RESULTS / name).read_text())
            row = next(q for q in saved["questions"] if q["id"] == case_id)
            searches = [
                await follow(
                    step["detail"]["query"],
                    [p["chunk_id"] for p in step["detail"]["passages"]],
                    first,
                    scorer,
                    rrf_k=settings.rrf_k,
                    depth=settings.rerank_depth,
                    keep=settings.top_k,
                )
                for step in row["run"]["steps"]
                if step["name"] == "search"
            ]
            print(case_id, [s["same_as_recorded"] for s in searches])
            rows.append({"id": case_id, "answers_from": name, "searches": searches})
    finally:
        await client.close()
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    rows = asyncio.run(run())
    config = get_settings().model_dump(
        include={"embedding_model", "rerank_model", "search_depth", "rrf_k"}
        | {"rerank_depth", "top_k"}
    )
    content = {"kind": "ranks", "dataset": "v1_40", "config": config, "questions": rows}
    print(f"Saved {results.write(args.version, content)}")


if __name__ == "__main__":
    main()
