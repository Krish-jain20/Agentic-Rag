"""The search index. U1 adds sparse vectors here; callers only ever see `search(query, k)`."""

import uuid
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


async def index_chunks(
    client: AsyncQdrantClient, collection: str, embedder: Embedder, chunks: list[Chunk]
) -> None:
    """Rebuild the collection from zero, so removed documents never stay behind."""
    vectors = await embedder.embed_passages([c.text for c in chunks])
    if await client.collection_exists(collection):
        await client.delete_collection(collection)
    await client.create_collection(
        collection,
        vectors_config={
            "dense": models.VectorParams(size=embedder.dimension, distance=models.Distance.COSINE)
        },
    )
    await client.upsert(
        collection,
        wait=True,
        points=[
            models.PointStruct(
                id=str(uuid.uuid5(uuid.NAMESPACE_URL, chunk.chunk_id)),
                vector={"dense": vector},
                payload=chunk.model_dump(),
            )
            for chunk, vector in zip(chunks, vectors, strict=True)
        ],
    )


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
        return [
            Passage.model_validate({**(point.payload or {}), "score": point.score})
            for point in result.points
        ]
