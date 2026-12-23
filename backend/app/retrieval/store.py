"""The search index: by meaning (dense) and by exact words (BM25), merged by rank.

Callers only ever see `search(query, k)`.
"""

import hashlib
import statistics
import uuid
from collections.abc import Callable
from typing import Protocol

from pydantic import BaseModel
from qdrant_client import AsyncQdrantClient, models

from app.ingestion.chunking import Chunk
from app.retrieval.embedder import Embedder


class Passage(BaseModel):
    chunk_id: str
    file: str
    page: int
    text: str
    score: float


class Retriever(Protocol):
    async def search(self, query: str, k: int) -> list[Passage]: ...


# Turns text into weighted words. The second value is the average passage length in words
WordWeights = Callable[[str, float], models.Document | models.SparseVector]


def bm25(text: str, average_words: float) -> models.Document:
    """Qdrant itself counts the words, so no second model is needed here."""
    return models.Document(
        text=text, model="qdrant/bm25", options={"language": "english", "avg_len": average_words}
    )


async def index_chunks(
    client: AsyncQdrantClient,
    collection: str,
    embedder: Embedder,
    chunks: list[Chunk],
    weigh: WordWeights = bm25,
) -> None:
    """Rebuild the collection from zero, so removed documents never stay behind."""
    vectors = await embedder.embed_passages([c.text for c in chunks])
    average_words = statistics.fmean(len(c.text.split()) for c in chunks)
    if await client.collection_exists(collection):
        await client.delete_collection(collection)
    await client.create_collection(
        collection,
        vectors_config={
            "dense": models.VectorParams(size=embedder.dimension, distance=models.Distance.COSINE)
        },
        # IDF: a word that stands in few passages counts more
        sparse_vectors_config={"words": models.SparseVectorParams(modifier=models.Modifier.IDF)},
    )
    await client.upsert(
        collection,
        wait=True,
        points=[
            models.PointStruct(
                id=str(uuid.uuid5(uuid.NAMESPACE_URL, chunk.chunk_id)),
                vector={"dense": vector, "words": weigh(chunk.text, average_words)},
                payload=chunk.model_dump(),
            )
            for chunk, vector in zip(chunks, vectors, strict=True)
        ],
    )
    # Written last: an index without this name is not finished
    content = "\n".join(c.model_dump_json() for c in chunks)
    version = hashlib.sha256(content.encode()).hexdigest()[:16]
    await client.update_collection(collection, metadata={"version": version})


async def index_version(client: AsyncQdrantClient, collection: str) -> str | None:
    """Changes when the content of the index changes. None: unknown or not finished."""
    info = await client.get_collection(collection)
    return (info.config.metadata or {}).get("version")


def to_passages(points: list[models.ScoredPoint]) -> list[Passage]:
    return [Passage.model_validate({**(p.payload or {}), "score": p.score}) for p in points]


class DenseRetriever:
    def __init__(self, client: AsyncQdrantClient, collection: str, embedder: Embedder) -> None:
        self._client = client
        self._collection = collection
        self._embedder = embedder

    async def search(self, query: str, k: int) -> list[Passage]:
        result = await self._client.query_points(
            self._collection,
            query=await self._embedder.embed_query(query),
            using="dense",
            limit=k,
            with_payload=True,
        )
        return to_passages(result.points)


class HybridRetriever:
    """Asks both searches. A passage gets 1 / (rrf_k + rank) from each list that holds it."""

    def __init__(
        self,
        client: AsyncQdrantClient,
        collection: str,
        embedder: Embedder,
        depth: int,
        rrf_k: int,
        weigh: WordWeights = bm25,
    ) -> None:
        self._client = client
        self._collection = collection
        self._embedder = embedder
        self._depth = depth
        self._rrf_k = rrf_k
        self._weigh = weigh

    async def search(self, query: str, k: int) -> list[Passage]:
        return merge(await self.lists(query, k), self._rrf_k)[:k]

    async def lists(self, query: str, k: int) -> list[list[Passage]]:
        """What each of the two searches found: by meaning, then by exact words."""
        depth = max(k, self._depth)
        # More than needed, so that a tie at the end of a list is broken by us and not by chance
        limit = 2 * depth
        dense, words = await self._client.query_batch_points(
            self._collection,
            requests=[
                models.QueryRequest(
                    query=await self._embedder.embed_query(query),
                    using="dense", limit=limit, with_payload=True,
                ),
                # The passage length plays no part in a question, so its value has no effect
                models.QueryRequest(
                    query=self._weigh(query, 1), using="words", limit=limit, with_payload=True
                ),
            ],
        )  # fmt: skip
        return [in_order(to_passages(r.points))[:depth] for r in (dense, words)]


SAME_SCORE = 1e-5  # the same words give scores that differ by 0.000001 after a new ingest


def in_order(passages: list[Passage]) -> list[Passage]:
    """Best first. Equal scores are sorted by name, so the same question always gives the same list.

    Qdrant returns equal scores in any order, and that changed test results by chance.
    """
    ranks: dict[str, int] = {}
    rank, last = 0, float("inf")
    for p in sorted(passages, key=lambda p: -p.score):
        if last - p.score > SAME_SCORE:
            rank += 1
        ranks[p.chunk_id], last = rank, p.score
    return sorted(passages, key=lambda p: (ranks[p.chunk_id], p.chunk_id))


def merge(lists: list[list[Passage]], rrf_k: int) -> list[Passage]:
    """Reciprocal rank fusion: only the ranks count, because the scores cannot be compared."""
    passages = {p.chunk_id: p for ranked in lists for p in ranked}
    points = dict.fromkeys(passages, 0.0)
    for ranked in lists:
        for rank, p in enumerate(ranked, start=1):
            points[p.chunk_id] += 1 / (rrf_k + rank)
    return in_order([p.model_copy(update={"score": points[p.chunk_id]}) for p in passages.values()])
