"""Reads the question together with each found passage and sorts the passages again."""

import asyncio
from typing import Protocol

from sentence_transformers import CrossEncoder

from app.retrieval.store import Passage, Retriever


class Scorer(Protocol):
    async def score(self, question: str, texts: list[str]) -> list[float]: ...


class LocalScorer:
    def __init__(self, model_name: str, revision: str) -> None:
        self._model = CrossEncoder(model_name, revision=revision, device="cpu")

    def _predict(self, question: str, texts: list[str]) -> list[float]:
        scores = self._model.predict([(question, t) for t in texts], show_progress_bar=False)
        return [float(s) for s in scores]

    async def score(self, question: str, texts: list[str]) -> list[float]:
        return await asyncio.to_thread(self._predict, question, texts)


class RerankingRetriever:
    """The first search is fast and finds candidates. The scorer is slow and only sorts those."""

    def __init__(self, first: Retriever, scorer: Scorer, depth: int) -> None:
        self._first = first
        self._scorer = scorer
        self._depth = depth

    async def search(self, query: str, k: int) -> list[Passage]:
        candidates = await self._first.search(query, max(k, self._depth))
        if not candidates:
            return []
        scores = await self._scorer.score(query, [c.text for c in candidates])
        scored = [
            c.model_copy(update={"score": s}) for c, s in zip(candidates, scores, strict=True)
        ]
        return sorted(scored, key=lambda p: p.score, reverse=True)[:k]
