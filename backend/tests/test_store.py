from collections.abc import AsyncIterator

import pytest
from qdrant_client import AsyncQdrantClient

from app.ingestion.chunking import Chunk
from app.retrieval.store import DenseRetriever, index_chunks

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


def chunk(file: str, text: str) -> Chunk:
    return Chunk(chunk_id=f"{file}#p1#0", file=file, page=1, text=text, tokens=5)


CHUNKS = [chunk("a.pdf", "refund refund"), chunk("b.pdf", "lamp"), chunk("c.pdf", "scanner")]


async def test_search_returns_best_passage_with_its_source(client: AsyncQdrantClient) -> None:
    await index_chunks(client, "test", FakeEmbedder(), CHUNKS)
    passages = await DenseRetriever(client, "test", FakeEmbedder()).search("lamp?", k=2)
    assert len(passages) == 2
    assert (passages[0].file, passages[0].page, passages[0].text) == ("b.pdf", 1, "lamp")
    assert passages[0].score > passages[1].score


async def test_indexing_twice_replaces_instead_of_adding(client: AsyncQdrantClient) -> None:
    await index_chunks(client, "test", FakeEmbedder(), CHUNKS)
    await index_chunks(client, "test", FakeEmbedder(), CHUNKS[:1])
    assert (await client.count("test")).count == 1
