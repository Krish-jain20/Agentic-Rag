from collections.abc import AsyncIterator

import pytest
from qdrant_client import AsyncQdrantClient, models

from app.ingestion.chunking import Chunk
from app.retrieval.store import (
    DenseRetriever,
    HybridRetriever,
    Passage,
    in_order,
    index_chunks,
    index_version,
    merge,
)

WORDS = ["refund", "lamp", "scanner"]


class FakeEmbedder:
    """Counts three known words, so similarity is easy to predict."""

    dimension = len(WORDS)

    def _vector(self, text: str) -> list[float]:
        return [float(text.lower().count(w)) + 0.01 for w in WORDS]

    async def embed_passages(self, texts: list[str]) -> list[list[float]]:
        return [self._vector(t) for t in texts]

    async def embed_query(self, text: str) -> list[float]:
        return self._vector(text)


@pytest.fixture
async def client() -> AsyncIterator[AsyncQdrantClient]:
    client = AsyncQdrantClient(":memory:")
    yield client
    await client.close()


def weigh(text: str, average_words: float) -> models.SparseVector:
    """Stands in for BM25, which only a real Qdrant server can count: one number per word."""
    words = sorted({sum(map(ord, w)) for w in text.lower().split()})
    return models.SparseVector(indices=words, values=[1.0] * len(words))


def chunk(file: str, text: str) -> Chunk:
    return Chunk(chunk_id=f"{file}#p1#0", file=file, page=1, text=text, tokens=5)


CHUNKS = [chunk("a.pdf", "refund refund"), chunk("b.pdf", "lamp"), chunk("c.pdf", "scanner")]


async def test_search_returns_best_passage_with_its_source(client: AsyncQdrantClient) -> None:
    await index_chunks(client, "test", FakeEmbedder(), CHUNKS, weigh)
    passages = await DenseRetriever(client, "test", FakeEmbedder()).search("lamp?", k=2)
    assert len(passages) == 2
    assert (passages[0].file, passages[0].page, passages[0].text) == ("b.pdf", 1, "lamp")
    assert passages[0].score > passages[1].score


async def test_indexing_twice_replaces_instead_of_adding(client: AsyncQdrantClient) -> None:
    await index_chunks(client, "test", FakeEmbedder(), CHUNKS, weigh)
    await index_chunks(client, "test", FakeEmbedder(), CHUNKS[:1], weigh)
    assert (await client.count("test")).count == 1


async def test_the_version_changes_with_the_content(client: AsyncQdrantClient) -> None:
    async def version_of(chunks: list[Chunk]) -> str | None:
        await index_chunks(client, "test", FakeEmbedder(), chunks, weigh)
        return await index_version(client, "test")

    first = await version_of(CHUNKS)
    assert first
    assert await version_of(CHUNKS) == first
    assert await version_of(CHUNKS[:1]) != first


async def test_exact_code_is_found_although_its_meaning_is_unknown(
    client: AsyncQdrantClient,
) -> None:
    # By meaning, two passages about refunds stand before the one with the code
    chunks = [*CHUNKS, chunk("d.pdf", "refund lamp"), chunk("e.pdf", "scanner PGW-4031")]
    await index_chunks(client, "test", FakeEmbedder(), chunks, weigh)
    question = "refunds PGW-4031"
    dense = await DenseRetriever(client, "test", FakeEmbedder()).search(question, k=2)
    hybrid = await HybridRetriever(client, "test", FakeEmbedder(), 3, 60, weigh).search(
        question, k=2
    )
    assert [p.file for p in dense] == ["a.pdf", "d.pdf"]
    assert {p.file for p in hybrid} == {"a.pdf", "e.pdf"}


async def test_merged_score_is_the_sum_of_both_rank_scores(client: AsyncQdrantClient) -> None:
    await index_chunks(client, "test", FakeEmbedder(), CHUNKS, weigh)
    best = (
        await HybridRetriever(client, "test", FakeEmbedder(), 3, 60, weigh).search("lamp", k=1)
    )[0]
    assert best.file == "b.pdf"
    # Qdrant counts ranks from 0 or 1, so both are allowed; the passage is first in both lists
    assert best.score == pytest.approx(2 / 60) or best.score == pytest.approx(2 / 61)


def test_merge_counts_ranks_and_breaks_ties_by_name() -> None:
    a, b, c = (Passage(chunk_id=n, file=n, page=1, text="", score=9) for n in "abc")
    merged = merge([[c, b], [a, b]], rrf_k=60)
    # b stands in both lists. a and c have the same points, in both orders of the lists
    assert [p.chunk_id for p in merged] == ["b", "a", "c"]
    assert [p.chunk_id for p in merge([[a, b], [c, b]], rrf_k=60)] == ["b", "a", "c"]
    assert merged[0].score == pytest.approx(2 / 62)


def test_tiny_differences_count_as_equal() -> None:
    def order(**scores: float) -> str:
        found = [Passage(chunk_id=n, file=n, page=1, text="", score=s) for n, s in scores.items()]
        return "".join(p.chunk_id for p in in_order(found))

    assert order(b=2.000001, a=2.0, c=2.1) == "cab"
    assert order(b=2.0, a=2.000001, c=2.1) == "cab"
    assert order(b=2.001, a=2.0, c=2.1) == "cba"
